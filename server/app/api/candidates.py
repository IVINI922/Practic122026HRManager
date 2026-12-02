from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.candidate import Candidate
from app.schemas.candidate import CandidateCreate, CandidateResponse
from app.models.user import User # <--- Импортируем User
from app.api.deps import get_current_user # <--- Импортируем зависимость

router = APIRouter(prefix="/api/candidates", tags=["Кандидаты"])

@router.post("/", response_model=CandidateResponse)
def create_candidate(
    candidate: CandidateCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # <--- ЗАЩИТА
):
    db_candidate = Candidate(
        name=candidate.name,
        email=candidate.email,
        phone=candidate.phone,
        resume_text=candidate.resume_text,
        user_id=current_user.id # <--- ПРИВЯЗКА
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)
    return db_candidate

@router.get("/", response_model=List[CandidateResponse])
def get_candidates(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # <--- ЗАЩИТА
):
    # Возвращаем ТОЛЬКО кандидатов текущего пользователя
    return db.query(Candidate).filter(Candidate.user_id == current_user.id).offset(skip).limit(limit).all()