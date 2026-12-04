from pydantic import BaseModel
from typing import Optional

class QuickApplyRequest(BaseModel):
    vacancy_title: str
    vacancy_description: str
    vacancy_requirements: str
    
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    candidate_phone: Optional[str] = None
    resume_text: str