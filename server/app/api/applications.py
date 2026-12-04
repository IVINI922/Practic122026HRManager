from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.vacancy import Vacancy
from app.models.candidate import Candidate
from app.models.application import Application
from app.services.llm_client import evaluate_candidate
from app.schemas.application import ApplicationResponse
from typing import List
from app.schemas.quick_apply import QuickApplyRequest
from app.services.llm_client import analyze_vacancy, evaluate_candidate
import json
from app.models.user import User
from app.api.deps import get_current_user
from pydantic import BaseModel

router = APIRouter(prefix="/api/applications", tags=["Отклики и Скоринг"])

@router.post("/evaluate/{vacancy_id}/{candidate_id}")
def evaluate(vacancy_id: int, candidate_id: int, db: Session = Depends(get_db)):
    # 1. Ищем вакансию и кандидата в базе
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not vacancy or not candidate:
        raise HTTPException(status_code=404, detail="Вакансия или кандидат не найдены")

    # 2. Формируем текст для нейросети
    vacancy_text = f"Название: {vacancy.title}\nОписание: {vacancy.description}\nТребования: {vacancy.requirements}"
    
    # 3. Отправляем в DeepSeek
    ai_result = evaluate_candidate(vacancy_text, candidate.resume_text)
    
    # 4. Сохраняем результат в таблицу applications
    application = Application(
        vacancy_id=vacancy_id,
        candidate_id=candidate_id,
        score=ai_result.get("score", 0),
        ai_summary=ai_result.get("summary", "Нет обоснования"),
        status="new"
    )
    
    db.add(application)
    db.commit()
    db.refresh(application)
    
    return {
        "message": "Оценка проведена успешно",
        "application_id": application.id,
        "score": application.score,
        "summary": application.ai_summary
    }

@router.get("/vacancy/{vacancy_id}", response_model=List[ApplicationResponse])
def get_applications_by_vacancy(vacancy_id: int, db: Session = Depends(get_db)):
    """
    Получить всех кандидатов, откликнувшихся на конкретную вакансию, с их оценками.
    """
    # Делаем JOIN с таблицей кандидатов, чтобы сразу достать имя
    applications = (
        db.query(Application, Candidate.name)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .filter(Application.vacancy_id == vacancy_id)
        .order_by(Application.score.desc()) # Сортируем по убыванию балла
        .all()
    )
    
    # Формируем красивый ответ
    result = []
    for app, candidate_name in applications:
        app_dict = ApplicationResponse.model_validate(app)
        app_dict.candidate_name = candidate_name # Добавляем имя
        result.append(app_dict)
        
    return result

@router.post("/quick-apply")
def quick_apply(
    data: QuickApplyRequest, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # <--- ЗАЩИТА
):
    """
    Быстрый отклик из расширения: создает вакансию, кандидата, связывает их и запускает скоринг.
    """
    # 1. Создаем вакансию (сразу с AI-фильтрами)
    full_vacancy_text = f"Название: {data.vacancy_title}\nОписание: {data.vacancy_description}\nТребования: {data.vacancy_requirements}"
    ai_filters_dict = analyze_vacancy(full_vacancy_text)
    
    db_vacancy = Vacancy(
        title=data.vacancy_title,
        description=data.vacancy_description,
        requirements=data.vacancy_requirements,
        ai_filters=json.dumps(ai_filters_dict, ensure_ascii=False),
        status="open",
        user_id=current_user.id
    )
    db.add(db_vacancy)
    db.commit()
    db.refresh(db_vacancy)

    # 2. Создаем кандидата
    db_candidate = Candidate(
        name=data.candidate_name,
        email=data.candidate_email,
        phone=data.candidate_phone,
        resume_text=data.resume_text,
        user_id=current_user.id
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)

    # 3. Запускаем скоринг
    ai_result = evaluate_candidate(full_vacancy_text, db_candidate.resume_text)

    # 4. Создаем отклик
    application = Application(
        vacancy_id=db_vacancy.id,
        candidate_id=db_candidate.id,
        score=ai_result.get("score", 0),
        ai_summary=ai_result.get("summary", "Нет обоснования"),
        status="new"
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    return {
        "message": "Быстрый отклик обработан",
        "vacancy_id": db_vacancy.id,
        "candidate_id": db_candidate.id,
        "application_id": application.id,
        "score": application.score,
        "summary": application.ai_summary
    }

class CommentUpdate(BaseModel):
    comment: str

@router.patch("/{application_id}/comment")
def update_application_comment(
    application_id: int, 
    data: CommentUpdate, 
    db: Session = Depends(get_db)
):
    """Добавить или обновить комментарий HR к отклику."""
    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Отклик не найден")
    
    application.hr_comment = data.comment
    db.commit()
    return {"message": "Комментарий сохранен", "hr_comment": application.hr_comment}