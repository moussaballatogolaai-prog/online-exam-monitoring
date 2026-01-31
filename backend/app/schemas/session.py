

from pydantic import BaseModel, Field
from typing import Optional, List


class SessionStart(BaseModel):
    evaluation_id: int = Field(..., gt=0)


class SessionEventLog(BaseModel):
    event_type: str = Field(..., min_length=3, max_length=50)
    message: str = Field(..., min_length=1, max_length=500)


class SessionResponse(BaseModel):
    id: int
    user_id: int
    evaluation_id: int
    debut: str
    fin: Optional[str] = None
    etat: str
    score: Optional[float] = None


class SessionDetailResponse(BaseModel):
    id: int
    user: dict
    evaluation: dict
    debut: str
    fin: Optional[str] = None
    etat: str
    logs: List[dict]
    score: Optional[dict] = None


class SessionListResponse(BaseModel):
    sessions: List[SessionResponse]
    total: int


class SessionInvalidateRequest(BaseModel):
    reason: str = Field(..., min_length=10, max_length=500)


class SessionScoreResponse(BaseModel):
    
    score: float
    fraud_count: int
    major_infractions: List[str]
    minor_infractions: List[str]
    recommendation: str


class SessionAnalyticsResponse(BaseModel):
    session_id: int
    duree_minutes: int
    total_events: int
    fraud_events: int
    event_breakdown: dict
    score: Optional[float] = None