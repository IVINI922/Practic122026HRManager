from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Базовая схема (общие поля)
class VacancyBase(BaseModel):
    title: str
    description: str
    requirements: str

# Схема для создания вакансии (то, что присылает пользователь)
class VacancyCreate(VacancyBase):
    pass

# Схема для ответа (то, что сервер возвращает пользователю)
class VacancyResponse(VacancyBase):
    id: int
    user_id: Optional[int] = None
    ai_filters: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True # Позволяет Pydantic читать данные из SQLAlchemy моделей