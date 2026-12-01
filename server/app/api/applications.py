from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.vacancy import Vacancy
from app.models.candidate import Candidate
from app.models.application import Application
from app.services.llm_client import evaluate_candidate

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