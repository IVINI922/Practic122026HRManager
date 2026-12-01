from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.vacancy import Vacancy
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.letter import Letter
from app.services.llm_client import generate_letter

router = APIRouter(prefix="/api/letters", tags=["Генерация писем"])

@router.post("/generate/{application_id}")
def create_letter(application_id: int, letter_type: str = "cover", db: Session = Depends(get_db)):
    # 1. Находим отклик (связку кандидата и вакансии)
    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Отклик не найден")

    vacancy = application.vacancy
    candidate = application.candidate

    # 2. Формируем текст для LLM
    vacancy_text = f"Название: {vacancy.title}\nТребования: {vacancy.requirements}"
    candidate_name = candidate.name or "Кандидат"
    
    # 3. Генерируем письмо
    letter_text = generate_letter(
        vacancy_text=vacancy_text, 
        candidate_name=candidate_name, 
        resume_text=candidate.resume_text,
        letter_type=letter_type
    )

    # 4. Сохраняем в базу
    new_letter = Letter(
        application_id=application_id,
        type=letter_type,
        content=letter_text
    )
    db.add(new_letter)
    db.commit()
    db.refresh(new_letter)

    return {
        "letter_id": new_letter.id,
        "type": new_letter.type,
        "content": new_letter.content
    }