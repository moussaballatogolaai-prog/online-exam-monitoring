

from pydantic import BaseModel, Field
from typing import Optional


class RegisterRequest(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    matricule: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class RegisterResponse(BaseModel):
    success: bool
    message: str
    user: Optional[dict] = None
    face_enrollment: Optional[dict] = None


class LoginRequest(BaseModel):
    matricule: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class LoginStep1Response(BaseModel):
    success: bool
    partial_token: Optional[str] = None
    user_id: Optional[int] = None
    name: Optional[str] = None
    matricule: Optional[str] = None
    face_enrolled: Optional[bool] = None
    message: str


class FaceVerifyResponse(BaseModel):
    success: bool
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_type: Optional[str] = "bearer"
    user: Optional[dict] = None
    confidence: Optional[float] = None
    message: str


class LogoutResponse(BaseModel):
    success: bool
    message: str


class CurrentUserResponse(BaseModel):
    id: int
    name: str
    matricule: str
    role: str
    face_enrolled: bool
    is_verified: bool  
    created_at: str