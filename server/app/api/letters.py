from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.vacancy import Vacancy
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.letter import Letter, LetterTemplate
from app.services.llm_client import generate_letter

router = APIRouter(prefix="/api/letters", tags=["Генерация писем"])


# --- СХЕМА ДЛЯ СОЗДАНИЯ ШАБЛОНА ---
class TemplateCreate(BaseModel):
    type: str  # "invite" или "reject"
    content: str


@router.post("/templates/")
def create_template(template: TemplateCreate, db: Session = Depends(get_db)):
    """Создать новый шаблон письма (отказ или приглашение)."""
    if template.type not in ["invite", "reject"]:
        raise HTTPException(status_code=400, detail="Тип должен быть 'invite' или 'reject'")
        
    new_template = LetterTemplate(type=template.type, content=template.content)
    db.add(new_template)
    db.commit()
    db.refresh(new_template)
    return {"message": "Шаблон создан", "template_id": new_template.id}


@router.get("/templates/")
def get_templates(db: Session = Depends(get_db)):
    """Получить список всех шаблонов."""
    return db.query(LetterTemplate).all()


@router.post("/generate/{application_id}")
def create_letter(
    application_id: int, 
    letter_type: str = "invite", 
    db: Session = Depends(get_db)
):
    # 1. Находим отклик
    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Отклик не найден")

    vacancy = application.vacancy
    candidate = application.candidate

    # 2. Ищем шаблон для этого типа письма (берем последний созданный)
    template = (
        db.query(LetterTemplate)
        .filter(LetterTemplate.type == letter_type)
        .order_by(LetterTemplate.id.desc())
        .first()
    )
    template_text = template.content if template else None

    # 3. Формируем текст для LLM
    vacancy_text = f"Название: {vacancy.title}\nТребования: {vacancy.requirements}"
    candidate_name = candidate.name or "Кандидат"
    hr_comment = application.hr_comment or "Нет дополнительных комментариев"
    
    # 4. Генерируем письмо (передаем шаблон и комментарий)
    letter_text = generate_letter(
        vacancy_text=vacancy_text, 
        candidate_name=candidate_name, 
        resume_text=candidate.resume_text,
        letter_type=letter_type,
        template=template_text,
        hr_comment=hr_comment
    )

    # Если LLM вернула ошибку
    if letter_text.startswith("Ошибка:"):
        raise HTTPException(status_code=400, detail=letter_text)

    # 5. Сохраняем в базу
    new_letter = Letter(
        application_id=application_id,
        type=letter_type,
        content=letter_text
    )
    db.add(new_letter)
    
    # 6. Меняем статус отклика
    if letter_type == "invite":
        application.status = "invited"
    elif letter_type == "reject":
        application.status = "rejected"
    
    db.commit()
    db.refresh(new_letter)

    return {
        "letter_id": new_letter.id,
        "type": new_letter.type,
        "content": new_letter.content,
        "new_status": application.status
    }