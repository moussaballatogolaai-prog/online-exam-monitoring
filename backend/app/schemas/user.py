from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    matricule: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    role: str = Field(default="STUDENT", pattern="^(STUDENT|ADMIN)$")


class UserUpdate(BaseModel):
    nom: Optional[str] = Field(None, min_length=2, max_length=100)
    matricule: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6)
    role: Optional[str] = Field(None, pattern="^(STUDENT|ADMIN)$")


class UserProfileUpdate(BaseModel):
    nom: Optional[str] = Field(None, min_length=2, max_length=100)


class PasswordChange(BaseModel):
    old_password: str = Field(..., min_length=6)
    new_password: str = Field(..., min_length=6)


class UserResponse(BaseModel):
    id: int
    nom: str
    matricule: str
    role: str
    face_enrolled: bool
    is_verified: bool  # ✅ AJOUT
    created_at: str


class UserProfileResponse(BaseModel):
    id: int
    nom: str
    matricule: str
    role: str
    face_enrolled: bool
    is_verified: bool
    created_at: str
    statistics: dict


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int


class DashboardResponse(BaseModel):
    user: UserResponse
    upcoming_evaluations: List[dict]
    recent_sessions: List[dict]
    statistics: dict