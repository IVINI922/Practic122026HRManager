from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    vacancy_id = Column(Integer, ForeignKey("vacancies.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    score = Column(Float, nullable=True) # Оценка от 0 до 100
    status = Column(String(50), default="new") # new, invited, rejected
    ai_summary = Column(Text, nullable=True) # Обоснование релевантности от LLM

    hr_comment = Column(Text, nullable=True) # <--- НОВОЕ ПОЛЕ ДЛЯ КОММЕНТАРИЕВ

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи для удобного доступа
    vacancy = relationship("Vacancy")
    candidate = relationship("Candidate")