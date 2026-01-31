
from sqlalchemy.orm import joinedload
from sqlalchemy.orm import Session as DBSession
from typing import Dict, List, Optional
from datetime import datetime
import numpy as np
from ..database.models import Session as SessionModel, User, Evaluation, Log, Score
from .tracking_service import TrackingService
from .face_service import FaceService
from .gaze_tracking_service import get_gaze_service, map_alert_to_log_type, format_alert_message


class SessionService:
    
    def __init__(self):
        self.tracking_service = TrackingService()
        self.face_service = FaceService()
        self.gaze_service = get_gaze_service()
    
    def start_session(
        self,
        db: DBSession,
        user_id: int,
        evaluation_id: int
    ) -> Dict:
     
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            return {'success': False, 'message': 'Utilisateur non trouvé'}
        
        evaluation = db.query(Evaluation).filter(
            Evaluation.id_evaluation == evaluation_id
        ).first()
        if not evaluation:
            return {'success': False, 'message': 'Évaluation non trouvée'}
        
        if user not in evaluation.users:
            return {'success': False, 'message': 'Vous n\'êtes pas inscrit à cette évaluation'}
        
        existing_session = db.query(SessionModel).filter(
            SessionModel.id_user == user_id,
            SessionModel.id_evaluation == evaluation_id,
            SessionModel.etat_session == 'active'
        ).first()
        
        if existing_session:
            return {
                'success': False,
                'message': 'Vous avez déjà une session active',
                'session_id': existing_session.id_session
            }
        
        new_session = SessionModel(
            id_user=user_id,
            id_evaluation=evaluation_id,
            debut_session=datetime.utcnow(),
            etat_session='active'
        )
        
        db.add(new_session)
        db.flush()
        
        score = Score(id_session=new_session.id_session)
        db.add(score)
        
        start_log = Log(
            id_session=new_session.id_session,
            date=datetime.utcnow(),
            type='session_start',
            message=f'Session démarrée par {user.nom}'
        )
        db.add(start_log)
        db.commit()
        db.refresh(new_session)
        
        return {
            'success': True,
            'message': 'Session démarrée avec succès',
            'session': {
                'id': new_session.id_session,
                'user_id': user_id,
                'evaluation_id': evaluation_id,
                'debut': new_session.debut_session.isoformat(),
                'etat': new_session.etat_session
            }
        }
    
    def analyze_and_log_frame(
        self,
        db: DBSession,
        session_id: int,
        frame: np.ndarray,
        frame_number: int = 0
    ) -> Dict:
     
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {'success': False, 'message': 'Session non trouvée'}
        
        if session.etat_session != 'active':
            return {'success': False, 'message': 'Session non active'}
        
        score = session.score
        if not score:
            score = Score(id_session=session_id)
            db.add(score)
            db.flush()
        
        # 2. Analyser avec 
        gaze_data, faces, iris_list = self.gaze_service.process_frame(frame)
        
        if gaze_data is None:
            return {'success': False, 'message': 'Erreur analyse frame'}
        
        score.total_frames_analyzed += 1
        
        if gaze_data.attention_score >= 0.75:
            score.frames_concentre += 1
        else:
            score.frames_distrait += 1
        
        score.score_attention = score.frames_concentre / score.total_frames_analyzed
        
        for alert in gaze_data.alerts:
            log_type = map_alert_to_log_type(alert)
            message = format_alert_message(alert, gaze_data)
            
            log = Log(
                id_session=session_id,
                date=datetime.utcnow(),
                type=log_type,
                message=message
            )
            db.add(log)
            
            score.nb_fraudes_detectees += 1
            
            if 'gaze' in log_type or 'looking' in log_type:
                score.nb_alertes_regard += 1
            elif log_type == 'eyes_closed':
                score.nb_alertes_yeux_fermes += 1
            elif log_type == 'multiple_faces':
                score.nb_alertes_multiple_faces += 1
            elif log_type == 'no_face_detected':
                score.nb_alertes_absence += 1
        
   
        face_verification_result = None
        VERIFICATION_INTERVAL = 150  
        
        if frame_number > 0 and frame_number % VERIFICATION_INTERVAL == 0:
            print(f"🔍 Vérification faciale (frame {frame_number})")
            
            verification = self.face_service.verify_user_face(db, session.id_user, frame)
            
            face_verification_result = {
                'verified': verification['verified'],
                'confidence': verification.get('confidence', 0.0)
            }
            
            if not verification['verified']:
                log = Log(
                    id_session=session_id,
                    date=datetime.utcnow(),
                    type='face_mismatch',
                    message=f"❌ Vérification faciale échouée (confidence: {verification.get('confidence', 0):.2%}) - Personne différente détectée"
                )
                db.add(log)
                score.nb_fraudes_detectees += 1
           
        
        db.commit()
        
        return {
            'success': True,
            'attention_score': float(gaze_data.attention_score),
            'alerts': [alert.value for alert in gaze_data.alerts],
            'gaze_pitch': float(gaze_data.gaze_pitch),
            'gaze_yaw': float(gaze_data.gaze_yaw),
            'face_verification': face_verification_result,  
            'session_stats': {
                'total_frames': score.total_frames_analyzed,
                'frames_concentre': score.frames_concentre,
                'frames_distrait': score.frames_distrait,
                'score_attention': float(score.score_attention),
                'nb_fraudes': score.nb_fraudes_detectees
            }
        }
    
    def process_frame(
        self,
        db: DBSession,
        session_id: int,
        frame: np.ndarray,
        perform_face_check: bool = False
    ) -> Dict:
     
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {
                'success': False,
                'message': 'Session non trouvée'
            }
        
        if session.etat_session != 'active':
            return {
                'success': False,
                'message': 'La session n\'est plus active'
            }
        
        tracking_result = self.tracking_service.analyze_frame(frame)
        
        face_result = None
        if perform_face_check:
            face_result = self.face_service.verify_user_face(
                db, session.id_user, frame
            )
        
        if tracking_result['fraud_detected']:
            for indicator in tracking_result['fraud_indicators']:
                log_entry = Log(
                    id_session=session_id,
                    date=datetime.utcnow(),
                    type='fraud_indicator',
                    message=f'Détection: {indicator}'
                )
                db.add(log_entry)
        
        if face_result and not face_result['verified']:
            log_entry = Log(
                id_session=session_id,
                date=datetime.utcnow(),
                type='face_mismatch',
                message=f'Vérification faciale échouée (confidence: {face_result["confidence"]:.2f})'
            )
            db.add(log_entry)
        
        db.commit()
        
        return {
            'success': True,
            'tracking': tracking_result,
            'face_verification': face_result
        }
    
    def add_event_log(
        self,
        db: DBSession,
        session_id: int,
        event_type: str,
        message: str
    ) -> Dict:
      
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {
                'success': False,
                'message': 'Session non trouvée'
            }
        
        log_entry = Log(
            id_session=session_id,
            date=datetime.utcnow(),
            type=event_type,
            message=message
        )
        
        db.add(log_entry)
        db.commit()
        
        return {
            'success': True,
            'message': 'Événement enregistré'
        }
    
    def end_session(self, db: DBSession, session_id: int) -> Dict:
     
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {
                'success': False,
                'message': 'Session non trouvée'
            }
        
        if session.etat_session != 'active':
            return {
                'success': False,
                'message': 'La session n\'est déjà plus active'
            }
        
        session.fin_session = datetime.utcnow()
        session.etat_session = 'terminee'
        
        from .scoring_service import ScoringService
        scoring_service = ScoringService()
        score_result = scoring_service.calculate_session_score(db, session_id)
        
        end_log = Log(
            id_session=session_id,
            date=datetime.utcnow(),
            type='session_end',
            message=f'Session terminée - Score: {score_result["score"]:.2f}'
        )
        db.add(end_log)
        
        db.commit()
        db.refresh(session)
        
        return {
            'success': True,
            'message': 'Session terminée',
            'session': {
                'id': session.id_session,
                'debut': session.debut_session.isoformat(),
                'fin': session.fin_session.isoformat(),
                'etat': session.etat_session,
                'duree_minutes': (session.fin_session - session.debut_session).seconds // 60
            },
            'score': score_result
        }
    
    def get_session_details(self, db: DBSession, session_id: int) -> Optional[Dict]:
    
        session = db.query(SessionModel).options(
            joinedload(SessionModel.user),
            joinedload(SessionModel.evaluation),
            joinedload(SessionModel.score),
            joinedload(SessionModel.logs)
        ).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return None
        
        logs = [{
            'id': log.id_log,
            'date': log.date.isoformat(),
            'type': log.type,
            'message': log.message
        } for log in session.logs]
        
        score_data = None
        if session.score:
            score_data = {
                'score_final': session.score.score_final,
                'score_attention': session.score.score_attention,
                'total_frames': session.score.total_frames_analyzed,
                'frames_concentre': session.score.frames_concentre,
                'nb_fraudes': session.score.nb_fraudes_detectees
            }
        
        return {
            'id': session.id_session,
            'user': {
                'id': session.user.id_user,
                'nom': session.user.nom,
                'matricule': session.user.matricule
            },
            'evaluation': {
                'id': session.evaluation.id_evaluation,
                'nom': session.evaluation.nom,
                'date': session.evaluation.date.isoformat()
            },
            'debut': session.debut_session.isoformat(),
            'fin': session.fin_session.isoformat() if session.fin_session else None,
            'etat': session.etat_session,
            'logs': logs,
            'score': score_data
        }
    
    def get_user_sessions(self, db: DBSession, user_id: int) -> List[Dict]:
        
        sessions = db.query(SessionModel).options(
            joinedload(SessionModel.evaluation),
            joinedload(SessionModel.score)
        ).filter(
            SessionModel.id_user == user_id
        ).order_by(SessionModel.debut_session.desc()).all()
        
        return [{
            'id': session.id_session,
            'evaluation': {
                'id': session.evaluation.id_evaluation,
                'nom': session.evaluation.nom
            },
            'debut': session.debut_session.isoformat(),
            'fin': session.fin_session.isoformat() if session.fin_session else None,
            'etat': session.etat_session,
            'score_attention': session.score.score_attention if session.score else None,
            'score_final': session.score.score_final if session.score else None
        } for session in sessions]
    
    def get_all_sessions(self, db: DBSession) -> List[Dict]:
        
        sessions = db.query(SessionModel).options(
            joinedload(SessionModel.user),
            joinedload(SessionModel.evaluation),
            joinedload(SessionModel.score)
        ).order_by(
            SessionModel.debut_session.desc()
        ).all()
        
        return [{
            'id': session.id_session,
            'user': {
                'id': session.user.id_user,
                'nom': session.user.nom,
                'matricule': session.user.matricule
            },
            'evaluation': {
                'id': session.evaluation.id_evaluation,
                'nom': session.evaluation.nom
            },
            'debut': session.debut_session.isoformat(),
            'fin': session.fin_session.isoformat() if session.fin_session else None,
            'etat': session.etat_session,
            'score': session.score.score_final if session.score else None
        } for session in sessions]
    
    def invalidate_session(self, db: DBSession, session_id: int, reason: str) -> Dict:
    
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {
                'success': False,
                'message': 'Session non trouvée'
            }
        
        session.etat_session = 'interrompue'
        
        log_entry = Log(
            id_session=session_id,
            date=datetime.utcnow(),
            type='admin_invalidation',
            message=f'Session invalidée par admin. Raison: {reason}'
        )
        db.add(log_entry)
        
        if session.score:
            session.score.score_final = 0.0
        else:
            score = Score(id_session=session_id, score_final=0.0)
            db.add(score)
        
        db.commit()
        
        return {
            'success': True,
            'message': 'Session invalidée',
            'session_id': session_id
        }