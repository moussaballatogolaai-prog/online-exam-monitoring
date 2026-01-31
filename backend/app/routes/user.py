

from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import List
import cv2
import numpy as np
from datetime import datetime, timedelta
from ..database.db import get_db
from ..database.models import User, Evaluation, Session as SessionModel, Score, Log
from ..services.user_service import UserService
from ..services.session_service import SessionService
from ..services.evaluation_service import EvaluationService
from ..schemas.user import (
    UserProfileResponse,
    UserProfileUpdate,
    PasswordChange,
    DashboardResponse
)
from ..schemas.session import (
    SessionStart,
    SessionEventLog,
    SessionResponse,
    SessionDetailResponse,
    SessionListResponse
)
from ..schemas.evaluation import EvaluationResponse, EvaluationListResponse
from ..core.dependencies import get_current_user, get_current_student

router = APIRouter(prefix="/api/user", tags=["User"])
user_service = UserService()
session_service = SessionService()
evaluation_service = EvaluationService()


@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    
    # ========== INFORMATIONS UTILISATEUR ==========
    user_info = {
        'id': current_user.id_user,
        'nom': current_user.nom,
        'matricule': current_user.matricule,
        'role': current_user.role,
        'face_enrolled': current_user.face_enrolled,
        'created_at': current_user.created_at.isoformat()
    }
    
    # ========== STATISTIQUES GLOBALES ==========
    total_sessions = db.query(SessionModel).filter(
        SessionModel.id_user == current_user.id_user
    ).count()
    
    sessions_terminees = db.query(SessionModel).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'terminee'
    ).count()
    
    sessions_actives = db.query(SessionModel).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'active'
    ).count()
    
    sessions_interrompues = db.query(SessionModel).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'interrompue'
    ).count()
    
    # Score moyen de toutes les sessions terminées
    avg_score = db.query(func.avg(Score.score_final)).join(SessionModel).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'terminee'
    ).scalar() or 0
    
    # Meilleur et pire score
    best_score = db.query(func.max(Score.score_final)).join(SessionModel).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'terminee'
    ).scalar() or 0
    
    worst_score = db.query(func.min(Score.score_final)).join(SessionModel).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'terminee'
    ).scalar() or 0
    
    # Total des fraudes détectées
    total_fraudes = db.query(func.sum(Score.nb_fraudes_detectees)).join(SessionModel).filter(
        SessionModel.id_user == current_user.id_user
    ).scalar() or 0
    
    # Taux de concentration moyen
    total_frames = db.query(func.sum(Score.total_frames_analyzed)).join(SessionModel).filter(
        SessionModel.id_user == current_user.id_user
    ).scalar() or 0
    
    frames_concentre = db.query(func.sum(Score.frames_concentre)).join(SessionModel).filter(
        SessionModel.id_user == current_user.id_user
    ).scalar() or 0
    
    taux_concentration = round((frames_concentre / total_frames * 100) if total_frames > 0 else 0, 2)
    
    statistics = {
        'sessions': {
            'total': total_sessions,
            'terminees': sessions_terminees,
            'actives': sessions_actives,
            'interrompues': sessions_interrompues,
            'taux_completion': round((sessions_terminees / total_sessions * 100) if total_sessions > 0 else 0, 2)
        },
        'scores': {
            'moyenne': round(avg_score, 2),
            'meilleur': round(best_score, 2),
            'pire': round(worst_score, 2)
        },
        'fraudes': {
            'total_detectees': total_fraudes,
            'moyenne_par_session': round((total_fraudes / sessions_terminees) if sessions_terminees > 0 else 0, 2)
        },
        'concentration': {
            'taux_moyen': taux_concentration,
            'total_frames_analyses': total_frames,
            'frames_concentre': frames_concentre
        }
    }
    
    # ========== ÉVALUATIONS À VENIR (7 PROCHAINS JOURS) ==========
    now = datetime.utcnow()
    next_week = now + timedelta(days=7)
    
    upcoming_evaluations = db.query(Evaluation).filter(
        Evaluation.users.any(id_user=current_user.id_user),
        Evaluation.date >= now,
        Evaluation.date <= next_week,
        Evaluation.etat == 'planifie'
    ).order_by(Evaluation.date).limit(5).all()
    
    upcoming_evals_data = [{
        'id': e.id_evaluation,
        'nom': e.nom,
        'date': e.date.isoformat(),
        'duree': e.duree,
        'jours_restants': (e.date - now).days,
        'heures_restantes': int((e.date - now).total_seconds() / 3600),
        'etat': e.etat
    } for e in upcoming_evaluations]
    
    # ========== SESSIONS RÉCENTES (5 DERNIÈRES) ==========
    recent_sessions = db.query(SessionModel).options(
        joinedload(SessionModel.evaluation),
        joinedload(SessionModel.score)
    ).filter(
        SessionModel.id_user == current_user.id_user
    ).order_by(SessionModel.debut_session.desc()).limit(5).all()
    
    recent_sessions_data = []
    for s in recent_sessions:
        # ✅ VÉRIFICATION : evaluation peut être NULL
        eval_data = None
        if s.evaluation:
            eval_data = {
                'id': s.evaluation.id_evaluation,
                'nom': s.evaluation.nom
            }
        
        recent_sessions_data.append({
            'id': s.id_session,
            'evaluation': eval_data,
            'debut': s.debut_session.isoformat(),
            'fin': s.fin_session.isoformat() if s.fin_session else None,
            'etat': s.etat_session,
            'score': round(s.score.score_final, 2) if s.score else None,
            'duree_minutes': int((s.fin_session - s.debut_session).total_seconds() / 60) if s.fin_session else None
        })
    
    # ========== PROGRESSION DANS LE TEMPS (30 DERNIERS JOURS) ==========
    thirty_days_ago = now - timedelta(days=30)
    
    sessions_last_month = db.query(
        func.date(SessionModel.debut_session).label('date'),
        func.avg(Score.score_final).label('avg_score')
    ).join(Score).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.debut_session >= thirty_days_ago,
        SessionModel.etat_session == 'terminee'
    ).group_by(func.date(SessionModel.debut_session)).order_by('date').all()
    
    progression_data = [{
        'date': s.date.isoformat(),
        'score_moyen': round(s.avg_score, 2)
    } for s in sessions_last_month]
    
    # ========== DISTRIBUTION DES ALERTES ==========
    alertes_distribution = {
        'regard': db.query(func.sum(Score.nb_alertes_regard)).join(SessionModel).filter(
            SessionModel.id_user == current_user.id_user
        ).scalar() or 0,
        'yeux_fermes': db.query(func.sum(Score.nb_alertes_yeux_fermes)).join(SessionModel).filter(
            SessionModel.id_user == current_user.id_user
        ).scalar() or 0,
        'multiple_faces': db.query(func.sum(Score.nb_alertes_multiple_faces)).join(SessionModel).filter(
            SessionModel.id_user == current_user.id_user
        ).scalar() or 0,
        'absence_visage': db.query(func.sum(Score.nb_alertes_absence)).join(SessionModel).filter(
            SessionModel.id_user == current_user.id_user
        ).scalar() or 0
    }
    
    # ========== CLASSEMENT PERSONNEL (PARMI TOUS LES ÉTUDIANTS) ==========
    user_rank_query = db.query(
        User.id_user,
        func.avg(Score.score_final).label('avg_score')
    ).join(SessionModel, User.id_user == SessionModel.id_user).join(
        Score, SessionModel.id_session == Score.id_session
    ).filter(
        User.role == 'STUDENT',
        SessionModel.etat_session == 'terminee'
    ).group_by(User.id_user).order_by(desc('avg_score')).all()
    
    user_rank = None
    for idx, u in enumerate(user_rank_query):
        if u.id_user == current_user.id_user:
            user_rank = idx + 1
            break
    
    classement = {
        'position': user_rank,
        'total_etudiants': len(user_rank_query),
        'percentile': round((user_rank / len(user_rank_query) * 100) if user_rank and len(user_rank_query) > 0 else 0, 2)
    }
    
    # ========== SESSION ACTIVE SI EXISTANTE ==========
    active_session = db.query(SessionModel).options(
        joinedload(SessionModel.evaluation),
        joinedload(SessionModel.score)
    ).filter(
        SessionModel.id_user == current_user.id_user,
        SessionModel.etat_session == 'active'
    ).first()
    
    active_session_data = None
    if active_session:
        duree_active = int((datetime.utcnow() - active_session.debut_session).total_seconds() / 60)
        
        # ✅ VÉRIFICATION
        eval_data = None
        if active_session.evaluation:
            eval_data = {
                'id': active_session.evaluation.id_evaluation,
                'nom': active_session.evaluation.nom
            }
        
        active_session_data = {
            'id': active_session.id_session,
            'evaluation': eval_data,
            'debut': active_session.debut_session.isoformat(),
            'duree_minutes': duree_active,
            'score_attention_actuel': round(active_session.score.score_attention, 2) if active_session.score else 0,
            'nb_alertes': active_session.score.nb_fraudes_detectees if active_session.score else 0
        }
    
    # ========== RETOUR COMPLET ==========
    return {
        'success': True,
        'timestamp': datetime.utcnow().isoformat(),
        'user': user_info,
        'statistics': statistics,
        'upcoming_evaluations': {
            'count': len(upcoming_evals_data),
            'evaluations': upcoming_evals_data
        },
        'recent_sessions': {
            'count': len(recent_sessions_data),
            'sessions': recent_sessions_data
        },
        'progression': {
            'data': progression_data,
            'period_days': 30
        },
        'alertes_distribution': alertes_distribution,
        'classement': classement,
        'active_session': active_session_data
    }


@router.get("/profile", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Récupère le profil complet de l'utilisateur"""
    profile = user_service.get_user_profile(db, current_user.id_user)
    
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil non trouvé"
        )
    
    return UserProfileResponse(**profile)


@router.put("/profile")
async def update_profile(
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Met à jour le profil de l'utilisateur"""
    result = user_service.update_user_profile(
        db, 
        current_user.id_user,
        nom=profile_data.nom
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.put("/profile/password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Change le mot de passe de l'utilisateur"""
    result = user_service.change_password(
        db,
        current_user.id_user,
        password_data.old_password,
        password_data.new_password
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.get("/evaluations")
async def get_user_evaluations(
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Liste les évaluations auxquelles l'utilisateur est inscrit"""
    evaluations = evaluation_service.get_user_evaluations(db, current_user.id_user)
    
    return {
        'success': True,
        'evaluations': evaluations,
        'total': len(evaluations)
    }


@router.post("/sessions/start")
async def start_session(
    session_data: SessionStart,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Démarre une nouvelle session de surveillance
    """
    result = session_service.start_session(
        db,
        current_user.id_user,
        session_data.evaluation_id
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.post("/sessions/{session_id}/analyze-frame")
async def analyze_frame(
    session_id: int,
    frame: UploadFile = File(..., description="Frame vidéo à analyser"),
    frame_number: int = Form(0, description="Compteur de frames pour vérification faciale"),
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    contents = await frame.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image invalide"
        )
    
    session = db.query(SessionModel).filter(
        SessionModel.id_session == session_id,
        SessionModel.id_user == current_user.id_user
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé : Cette session ne vous appartient pas"
        )
    
    result = session_service.analyze_and_log_frame(
        db, 
        session_id, 
        img,
        frame_number=frame_number
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    if result.get('face_verification') and not result['face_verification']['verified']:
        result['critical_alert'] = True
        result['alert_message'] = "❌ Personne différente détectée ! Vérification faciale échouée."
    
    return result


@router.post("/sessions/{session_id}/events")
async def add_session_event(
    session_id: int,
    event_data: SessionEventLog,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
  
    session = db.query(SessionModel).filter(
        SessionModel.id_session == session_id,
        SessionModel.id_user == current_user.id_user
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    result = session_service.add_event_log(
        db,
        session_id,
        event_data.event_type,
        event_data.message
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.post("/sessions/{session_id}/end")
async def end_session(
    session_id: int,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    
    session = db.query(SessionModel).filter(
        SessionModel.id_session == session_id,
        SessionModel.id_user == current_user.id_user
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    result = session_service.end_session(db, session_id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )
    
    return result


@router.get("/sessions")
async def get_user_sessions(
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Liste toutes les sessions de l'utilisateur"""
    sessions = session_service.get_user_sessions(db, current_user.id_user)

    return {
        'success': True,
        'sessions': sessions,
        'total': len(sessions)
    }


@router.get("/sessions/{session_id}")
async def get_session_detail(
    session_id: int,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Récupère les détails d'une session
    """
    session_detail = session_service.get_session_details(db, session_id)
    
    if session_detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session non trouvée"
        )
    
    if session_detail['user']['id'] != current_user.id_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé"
        )
    
    return session_detail