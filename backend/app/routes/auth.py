
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import cv2
import numpy as np
from ..database.db import get_db
from ..database.models import User
from ..services.auth_service import AuthService
from ..services.user_service import UserService
from ..schemas.auth import (
    LoginRequest, 
    LoginStep1Response,
    FaceVerifyResponse,
    LogoutResponse,
    CurrentUserResponse,
    RegisterRequest,  
    RegisterResponse  
)
from ..core.dependencies import get_current_user, get_partial_auth_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
auth_service = AuthService()
user_service = UserService()  


@router.post("/register", response_model=RegisterResponse)
async def register(
    nom: str = Form(..., description="Nom complet"),
    matricule: str = Form(..., description="Matricule unique"),
    password: str = Form(..., description="Mot de passe (min 6 caractères)"),
    images: List[UploadFile] = File(None, description="Images pour enrollment facial (optionnel, 3+ recommandé)"),
    db: Session = Depends(get_db)
):
   
    if len(password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le mot de passe doit contenir au moins 6 caractères"
        )
    
    face_images = None
    
    if images and len(images) >= 3:
        face_images = []
        for image in images:
            contents = await image.read()
            nparr = np.frombuffer(contents, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is not None:
                face_images.append(img)
    
    result = user_service.register_user(
        db,
        nom=nom,
        matricule=matricule,
        password=password,
        face_images=face_images
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return RegisterResponse(**result)


@router.post("/login", response_model=LoginStep1Response)
async def login_step1(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    
    result = auth_service.login_step1(db, login_data.matricule, login_data.password)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result['message']
        )
    
    return LoginStep1Response(**result)


@router.post("/face-verify", response_model=FaceVerifyResponse)
async def face_verify_step2(
    image: UploadFile = File(..., description="Image du visage pour vérification"),
    current_user: User = Depends(get_partial_auth_user),
    db: Session = Depends(get_db)
):
  
    contents = await image.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image invalide ou corrompue"
        )
    
    result = auth_service.login_step2(db, current_user.id_user, img)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result['message']
        )
    
    return FaceVerifyResponse(**result)


@router.post("/refresh", response_model=FaceVerifyResponse)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
   
    result = auth_service.refresh_access_token(db, refresh_token)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result['message']
        )
    
    return FaceVerifyResponse(**result)


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
   
    result = auth_service.logout(db, current_user.id_user)
    return LogoutResponse(**result)


@router.get("/me", response_model=CurrentUserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user_info = auth_service.get_current_user_info(db, current_user.id_user)
    
    if user_info is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    
    return CurrentUserResponse(**user_info)