

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class EvaluationCreate(BaseModel):
    nom: str = Field(..., min_length=3, max_length=200)
    date: datetime
    duree: int = Field(..., gt=0, description="Durée en minutes")
    user_ids: Optional[List[int]] = Field(default=None, description="IDs des étudiants à inscrire")


class EvaluationUpdate(BaseModel):
    nom: Optional[str] = Field(None, min_length=3, max_length=200)
    date: Optional[datetime] = None
    duree: Optional[int] = Field(None, gt=0)
    etat: Optional[str] = Field(None, pattern="^(planifie|annule)$")


class EvaluationResponse(BaseModel):
    id: int
    nom: str
    date: str
    duree: int
    etat: str
    students_count: int
    sessions_count: Optional[int] = 0
    created_at: str


class EvaluationDetailResponse(BaseModel):
    id: int
    nom: str
    date: str
    duree: int
    etat: str
    created_at: str
    students: List[dict]
    sessions: List[dict]


class RegisterStudentsRequest(BaseModel):
    user_ids: List[int] = Field(..., min_items=1)


class EvaluationListResponse(BaseModel):
    evaluations: List[EvaluationResponse]
    total: int