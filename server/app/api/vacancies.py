from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.vacancy import Vacancy
from app.schemas.vacancy import VacancyCreate, VacancyResponse
from app.services.llm_client import analyze_vacancy
import json
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/vacancies", tags=["Вакансии"])

@router.post("/", response_model=VacancyResponse)
def create_vacancy(
    vacancy: VacancyCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Формируем текст для анализа
    full_text = f"Название: {vacancy.title}\nОписание: {vacancy.description}\nТребования: {vacancy.requirements}"
    
    # 2. Отправляем в DeepSeek для получения фильтров
    ai_filters_dict = analyze_vacancy(full_text)
    ai_filters_json = json.dumps(ai_filters_dict, ensure_ascii=False) # Переводим в строку для БД

    # 3. Создаем объект модели
    db_vacancy = Vacancy(
        title=vacancy.title,
        description=vacancy.description,
        requirements=vacancy.requirements,
        status="open",
        ai_filters=ai_filters_json, # <--- Записываем результат AI
        user_id=current_user.id # <--- ПРИВЯЗЫВАЕМ К ЮЗЕРУ
    )
    
    db.add(db_vacancy)
    db.commit()
    db.refresh(db_vacancy)
    
    return db_vacancy

@router.get("/", response_model=List[VacancyResponse])
def get_vacancies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Получить список всех вакансий.
    """
    vacancies = db.query(Vacancy).offset(skip).limit(limit).all()
    return vacancies