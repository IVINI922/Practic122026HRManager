from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ApplicationResponse(BaseModel):
    id: int
    vacancy_id: int
    candidate_id: int
    candidate_name: Optional[str] = None
    score: Optional[float] = None
    status: str
    ai_summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True