from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import cv2
import numpy as np
from ..database.db import get_db
from ..database.models import User
from ..services.user_service import UserService
from ..services.evaluation_service import EvaluationService
from ..services.session_service import SessionService
from ..schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse
)
from ..schemas.evaluation import (
    EvaluationCreate,
    EvaluationUpdate,
    EvaluationResponse,
    EvaluationDetailResponse,
    EvaluationListResponse,
    RegisterStudentsRequest
)
from ..schemas.session import (
    SessionListResponse,
    SessionDetailResponse,
    SessionInvalidateRequest
)
from ..core.dependencies import get_current_admin
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from ..database.models import User, Evaluation, Session as SessionModel, Log, Score

router = APIRouter(prefix="/api/admin", tags=["Admin"])
user_service = UserService()
evaluation_service = EvaluationService()
session_service = SessionService()


# ========== VÉRIFICATION DES UTILISATEURS (NOUVEAU) ==========

@router.post("/users/{user_id}/verify")
async def verify_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    ✅ NOUVEAU : Vérifie un utilisateur
    
    Permet à un admin de valider un compte utilisateur.
    Après vérification, l'utilisateur peut se connecter.
    """
    result = user_service.verify_user(db, user_id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.post("/users/{user_id}/unverify")
async def unverify_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    ✅ NOUVEAU : Révoque la vérification d'un utilisateur
    
    Permet à un admin de révoquer l'accès d'un utilisateur.
    L'utilisateur ne pourra plus se connecter.
    """
    result = user_service.unverify_user(db, user_id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.get("/users/unverified")
async def get_unverified_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    ✅ NOUVEAU : Liste tous les utilisateurs non vérifiés
    
    Permet aux admins de voir rapidement les comptes en attente de validation
    """
    unverified_users = db.query(User).filter(User.is_verified == False).all()
    
    users_data = [{
        'id': user.id_user,
        'nom': user.nom,
        'matricule': user.matricule,
        'role': user.role,
        'face_enrolled': user.face_enrolled,
        'is_verified': user.is_verified,
        'created_at': user.created_at.isoformat()
    } for user in unverified_users]
    
    return {
        'success': True,
        'users': users_data,
        'total': len(users_data)
    }


@router.get("/dashboard")
async def get_admin_dashboard(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    📊 DASHBOARD ADMIN COMPLET
    
    Retourne toutes les métriques de supervision
    """
    
    # ========== STATISTIQUES GLOBALES ==========
    
    total_users = db.query(User).count()
    total_students = db.query(User).filter(User.role == 'STUDENT').count()
    total_admins = db.query(User).filter(User.role == 'ADMIN').count()
    users_with_face = db.query(User).filter(User.face_enrolled == True).count()
    verified_users = db.query(User).filter(User.is_verified == True).count()  # ✅ AJOUT
    unverified_users = db.query(User).filter(User.is_verified == False).count()  # ✅ AJOUT
    
    total_evaluations = db.query(Evaluation).count()
    evaluations_planifiees = db.query(Evaluation).filter(Evaluation.etat == 'planifie').count()
    evaluations_annulees = db.query(Evaluation).filter(Evaluation.etat == 'annule').count()
    
    total_sessions = db.query(SessionModel).count()
    sessions_actives = db.query(SessionModel).filter(SessionModel.etat_session == 'active').count()
    sessions_terminees = db.query(SessionModel).filter(SessionModel.etat_session == 'terminee').count()
    sessions_interrompues = db.query(SessionModel).filter(SessionModel.etat_session == 'interrompue').count()
    
    global_stats = {
        'users': {
            'total': total_users,
            'students': total_students,
            'admins': total_admins,
            'with_face_enrolled': users_with_face,
            'enrollment_rate': round((users_with_face / total_users * 100) if total_users > 0 else 0, 2),
            'verified': verified_users,  # ✅ AJOUT
            'unverified': unverified_users,  # ✅ AJOUT
            'verification_rate': round((verified_users / total_users * 100) if total_users > 0 else 0, 2)  # ✅ AJOUT
        },
        'evaluations': {
            'total': total_evaluations,
            'planifiees': evaluations_planifiees,
            'annulees': evaluations_annulees
        },
        'sessions': {
            'total': total_sessions,
            'actives': sessions_actives,
            'terminees': sessions_terminees,
            'interrompues': sessions_interrompues
        }
    }
    
    # ========== SESSIONS ACTIVES EN CE MOMENT ==========
    
    from sqlalchemy.orm import joinedload
    
    active_sessions = db.query(SessionModel).options(
        joinedload(SessionModel.user),
        joinedload(SessionModel.evaluation)
    ).filter(
        SessionModel.etat_session == 'active'
    ).all()
    
    active_sessions_data = []
    for s in active_sessions:
        if not s.user or not s.evaluation:
            continue
        
        nb_alertes = db.query(Log).filter(
            Log.id_session == s.id_session,
            Log.type.in_(['fraud_indicator', 'face_mismatch', 'gaze_off_screen', 
                         'no_face_detected', 'multiple_faces'])
        ).count()
        
        active_sessions_data.append({
            'id': s.id_session,
            'user': {
                'id': s.user.id_user,
                'nom': s.user.nom,
                'matricule': s.user.matricule
            },
            'evaluation': {
                'id': s.evaluation.id_evaluation,
                'nom': s.evaluation.nom
            },
            'debut': s.debut_session.isoformat(),
            'duree_minutes': int((datetime.utcnow() - s.debut_session).total_seconds() / 60),
            'nb_alertes': nb_alertes
        })
    
    # ========== ÉVALUATIONS À VENIR (7 PROCHAINS JOURS) ==========
    
    now = datetime.utcnow()
    next_week = now + timedelta(days=7)
    
    upcoming_evaluations = db.query(Evaluation).filter(
        Evaluation.date >= now,
        Evaluation.date <= next_week,
        Evaluation.etat == 'planifie'
    ).order_by(Evaluation.date).all()
    
    upcoming_evals_data = [{
        'id': e.id_evaluation,
        'nom': e.nom,
        'date': e.date.isoformat(),
        'duree': e.duree,
        'students_registered': len(e.users) if e.users else 0,
        'jours_restants': (e.date - now).days
    } for e in upcoming_evaluations]
    
    # ========== SESSIONS TERMINÉES AUJOURD'HUI ==========
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    sessions_today = db.query(SessionModel).filter(
        SessionModel.etat_session == 'terminee',
        SessionModel.fin_session >= today_start
    ).count()
    
    # ========== TOP 10 SESSIONS SUSPECTES (SCORE < 50) ==========
    
    suspicious_sessions = db.query(SessionModel).options(
        joinedload(SessionModel.user),
        joinedload(SessionModel.evaluation),
        joinedload(SessionModel.score)
    ).join(Score).filter(
        Score.score_final < 50
    ).order_by(Score.score_final).limit(10).all()
    
    suspicious_sessions_data = []
    for s in suspicious_sessions:
        if not s.user or not s.evaluation or not s.score:
            continue
        
        suspicious_sessions_data.append({
            'id': s.id_session,
            'user': {
                'id': s.user.id_user,
                'nom': s.user.nom,
                'matricule': s.user.matricule
            },
            'evaluation': {
                'id': s.evaluation.id_evaluation,
                'nom': s.evaluation.nom
            },
            'score': round(s.score.score_final, 2),
            'nb_fraudes': s.score.nb_fraudes_detectees,
            'date': s.debut_session.isoformat()
        })
    
    # ========== DISTRIBUTION DES TYPES D'ALERTES (GLOBAL) ==========
    
    alertes_stats = {
        'regard': db.query(func.sum(Score.nb_alertes_regard)).scalar() or 0,
        'yeux_fermes': db.query(func.sum(Score.nb_alertes_yeux_fermes)).scalar() or 0,
        'multiple_faces': db.query(func.sum(Score.nb_alertes_multiple_faces)).scalar() or 0,
        'absence_visage': db.query(func.sum(Score.nb_alertes_absence)).scalar() or 0,
        'total_fraudes': db.query(func.sum(Score.nb_fraudes_detectees)).scalar() or 0
    }
    
    # ========== PERFORMANCE PAR ÉVALUATION ==========
    
    evaluations_with_stats = db.query(Evaluation).all()
    
    evaluation_performance = []
    for eval in evaluations_with_stats:
        sessions = eval.sessions
        completed_sessions = [s for s in sessions if s.etat_session == 'terminee']
        
        if completed_sessions:
            avg_score = db.query(func.avg(Score.score_final)).join(SessionModel).filter(
                SessionModel.id_evaluation == eval.id_evaluation,
                SessionModel.etat_session == 'terminee'
            ).scalar() or 0
            
            total_fraudes = db.query(func.sum(Score.nb_fraudes_detectees)).join(SessionModel).filter(
                SessionModel.id_evaluation == eval.id_evaluation
            ).scalar() or 0
            
            taux_fraude = round((total_fraudes / len(completed_sessions)) if completed_sessions else 0, 2)
        else:
            avg_score = 0
            taux_fraude = 0
        
        evaluation_performance.append({
            'id': eval.id_evaluation,
            'nom': eval.nom,
            'date': eval.date.isoformat(),
            'students_inscrits': len(eval.users) if eval.users else 0,
            'sessions_terminees': len(completed_sessions),
            'score_moyen': round(avg_score, 2),
            'taux_fraude_moyen': taux_fraude
        })
    
    # ========== TOP 5 ÉTUDIANTS LES PLUS FIABLES ==========
    
    top_students = db.query(
        User.id_user,
        User.nom,
        User.matricule,
        func.avg(Score.score_final).label('avg_score'),
        func.count(SessionModel.id_session).label('nb_sessions')
    ).join(SessionModel, User.id_user == SessionModel.id_user).join(
        Score, SessionModel.id_session == Score.id_session
    ).filter(
        User.role == 'STUDENT',
        SessionModel.etat_session == 'terminee'
    ).group_by(User.id_user).having(
        func.count(SessionModel.id_session) >= 1
    ).order_by(desc('avg_score')).limit(5).all()
    
    top_students_data = [{
        'id': s.id_user,
        'nom': s.nom,
        'matricule': s.matricule,
        'score_moyen': round(s.avg_score, 2),
        'nb_sessions': s.nb_sessions
    } for s in top_students]
    
    # ========== TOP 5 ÉTUDIANTS AVEC LE PLUS D'ALERTES ==========
    
    worst_students = db.query(
        User.id_user,
        User.nom,
        User.matricule,
        func.sum(Score.nb_fraudes_detectees).label('total_fraudes'),
        func.avg(Score.score_final).label('avg_score')
    ).join(SessionModel, User.id_user == SessionModel.id_user).join(
        Score, SessionModel.id_session == Score.id_session
    ).filter(
        User.role == 'STUDENT'
    ).group_by(User.id_user).order_by(
        desc('total_fraudes')
    ).limit(5).all()
    
    worst_students_data = [{
        'id': s.id_user,
        'nom': s.nom,
        'matricule': s.matricule,
        'total_fraudes': s.total_fraudes,
        'score_moyen': round(s.avg_score, 2) if s.avg_score else 0
    } for s in worst_students]
    
    # ========== STATISTIQUES DE CONCENTRATION GLOBALES ==========
    
    total_frames = db.query(func.sum(Score.total_frames_analyzed)).scalar() or 0
    frames_concentre = db.query(func.sum(Score.frames_concentre)).scalar() or 0
    frames_distrait = db.query(func.sum(Score.frames_distrait)).scalar() or 0
    
    concentration_stats = {
        'total_frames_analyzed': total_frames,
        'frames_concentre': frames_concentre,
        'frames_distrait': frames_distrait,
        'taux_concentration_global': round((frames_concentre / total_frames * 100) if total_frames > 0 else 0, 2)
    }
    
    # ========== RETOUR COMPLET ==========
    
    return {
        'success': True,
        'timestamp': datetime.utcnow().isoformat(),
        'global_stats': global_stats,
        'active_sessions': {
            'count': sessions_actives,
            'sessions': active_sessions_data
        },
        'upcoming_evaluations': {
            'count': len(upcoming_evals_data),
            'evaluations': upcoming_evals_data
        },
        'today_stats': {
            'sessions_terminees': sessions_today
        },
        'fraud_detection': {
            'suspicious_sessions': suspicious_sessions_data,
            'alertes_distribution': alertes_stats,
            'concentration_stats': concentration_stats
        },
        'evaluation_performance': evaluation_performance,
        'leaderboard': {
            'top_students': top_students_data,
            'worst_performers': worst_students_data
        }
    }



@router.post("/users", response_model=UserResponse)
async def create_user(
    nom: str = Form(..., description="Nom complet"),
    matricule: str = Form(..., description="Matricule unique"),
    password: str = Form(..., description="Mot de passe (min 6 caractères)"),
    role: str = Form(default="STUDENT", description="STUDENT ou ADMIN"),
    images: List[UploadFile] = File(None, description="Images pour enrollment facial (optionnel, 3+ recommandé)"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
 
    if role not in ["STUDENT", "ADMIN"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le rôle doit être STUDENT ou ADMIN"
        )
    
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
    
    result = user_service.create_user(
        db,
        nom=nom,
        matricule=matricule,
        password=password,
        role=role, face_images=face_images
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return UserResponse(**result['user'])


@router.get("/users", response_model=UserListResponse)
async def get_all_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    users = user_service.get_all_users(db)
    
    return UserListResponse(
        users=users,
        total=len(users)
    )


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = user_service.get_user_by_id(db, user_id)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    
    return UserResponse(**user)


@router.put("/users/{user_id}")
async def update_user(
    user_id: int,
    nom: Optional[str] = Form(None, description="Nouveau nom"),
    matricule: Optional[str] = Form(None, description="Nouveau matricule"),
    password: Optional[str] = Form(None, description="Nouveau mot de passe"),
    role: Optional[str] = Form(None, description="Nouveau rôle (STUDENT ou ADMIN)"),
    images: List[UploadFile] = File(None, description="Nouvelles images pour re-enrollment (optionnel)"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
 
    if role and role not in ["STUDENT", "ADMIN"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le rôle doit être STUDENT ou ADMIN"
        )
    
    if password and len(password) < 6:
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
    
    result = user_service.update_user(
        db,
        user_id,
        nom=nom,
        matricule=matricule,
        password=password,
        role=role,
        face_images=face_images
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    result = user_service.delete_user(db, user_id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result['message']
        )
    
    return result


@router.post("/evaluations", response_model=EvaluationResponse)
async def create_evaluation(
    evaluation_data: EvaluationCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    result = evaluation_service.create_evaluation(
        db,
        nom=evaluation_data.nom,
        date=evaluation_data.date,
        duree=evaluation_data.duree,
        user_ids=evaluation_data.user_ids
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return EvaluationResponse(**result['evaluation'])


@router.get("/evaluations", response_model=EvaluationListResponse)
async def get_all_evaluations(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    evaluations = evaluation_service.get_all_evaluations(db)
    
    return EvaluationListResponse(
        evaluations=evaluations,
        total=len(evaluations)
    )


@router.get("/evaluations/{evaluation_id}", response_model=EvaluationDetailResponse)
async def get_evaluation(
    evaluation_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    evaluation = evaluation_service.get_evaluation_by_id(db, evaluation_id)
    
    if evaluation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Évaluation non trouvée"
        )
    
    return EvaluationDetailResponse(**evaluation)


@router.put("/evaluations/{evaluation_id}")
async def update_evaluation(
    evaluation_id: int,
    evaluation_data: EvaluationUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    result = evaluation_service.update_evaluation(
        db,
        evaluation_id,
        nom=evaluation_data.nom,
        date=evaluation_data.date,
        duree=evaluation_data.duree,
        etat=evaluation_data.etat
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.delete("/evaluations/{evaluation_id}")
async def delete_evaluation(
    evaluation_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    result = evaluation_service.delete_evaluation(db, evaluation_id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result['message']
        )
    
    return result


@router.post("/evaluations/{evaluation_id}/students")
async def register_students(
    evaluation_id: int,
    students: RegisterStudentsRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    result = evaluation_service.register_students(
        db,
        evaluation_id,
        students.user_ids
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.delete("/evaluations/{evaluation_id}/students/{user_id}")
async def unregister_student(
    evaluation_id: int,
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    result = evaluation_service.unregister_student(db, evaluation_id, user_id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.get("/sessions")
async def get_all_sessions(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    sessions = session_service.get_all_sessions(db)
    
    return {
        'success': True,
        'sessions': sessions,
        'total': len(sessions)
    }


@router.get("/sessions/{session_id}", response_model=SessionDetailResponse)
async def get_session(
    session_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    session = session_service.get_session_details(db, session_id)
    
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session non trouvée"
        )
    
    return SessionDetailResponse(**session)


@router.post("/sessions/{session_id}/invalidate")
async def invalidate_session(
    session_id: int,
    invalidation_data: SessionInvalidateRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
   
    result = session_service.invalidate_session(
        db,
        session_id,
        invalidation_data.reason
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result