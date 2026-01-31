
from sqlalchemy.orm import Session
from typing import Dict, List
from ..database.models import Session as SessionModel, Log, Score
from ..core.config import settings


class ScoringService:
       
    def __init__(self):
        self.max_allowed_frauds = settings.MAX_ALLOWED_FRAUDS
        
        self.fraud_weights = {
            'no_face_detected': 10,
            'multiple_faces': 15,
            'gaze_off_screen': 5,
            'head_turned_away': 7,
            'head_tilted_extreme': 5,
            'face_mismatch': 20,
            'tab_switch': 10,
            'window_blur': 8,
            'fullscreen_exit': 12,
            'copy_paste': 15,
            'unauthorized_device': 20
        }
    
    def calculate_session_score(self, db: Session, session_id: int) -> Dict:
 
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {
                'success': False,
                'message': 'Session non trouvée'
            }
        
        fraud_logs = db.query(Log).filter(
            Log.id_session == session_id,
            Log.type.in_(['fraud_indicator', 'face_mismatch', 'tab_switch', 
                         'window_blur', 'fullscreen_exit', 'copy_paste'])
        ).all()
        
        total_penalty = 0
        major_infractions = []
        minor_infractions = []
        
        for log in fraud_logs:
            fraud_type = self._extract_fraud_type(log)
            penalty = self.fraud_weights.get(fraud_type, 5)
            
            total_penalty += penalty
            
            if penalty >= 10:
                major_infractions.append(fraud_type)
            else:
                minor_infractions.append(fraud_type)
        
        base_score = 100
        final_score = max(0, base_score - total_penalty)
        
        if final_score >= 90:
            recommendation = "Session clean - Aucune fraude détectée"
        elif final_score >= 70:
            recommendation = "Session suspecte - Anomalies mineures"
        elif final_score >= 50:
            recommendation = "Session douteuse - Vérification recommandée"
        else:
            recommendation = "Session invalide - Fraude détectée"
        
        if session.score:
            session.score.value = final_score
        else:
            score = Score(id_session=session_id, value=final_score)
            db.add(score)
        
        db.commit()
        
        return {
            'score': round(final_score, 2),
            'fraud_count': len(fraud_logs),
            'major_infractions': list(set(major_infractions)),
            'minor_infractions': list(set(minor_infractions)),
            'recommendation': recommendation
        }
    
    def _extract_fraud_type(self, log: Log) -> str:
    
        message = log.message.lower()
        
        if 'no_face' in message or 'aucun visage' in message:
            return 'no_face_detected'
        elif 'multiple_faces' in message or 'plusieurs personnes' in message:
            return 'multiple_faces'
        elif 'gaze_off_screen' in message or 'regard hors écran' in message:
            return 'gaze_off_screen'
        elif 'head_turned' in message or 'tête tournée' in message:
            return 'head_turned_away'
        elif 'head_tilted' in message or 'tête inclinée' in message:
            return 'head_tilted_extreme'
        elif 'face_mismatch' in message or 'vérification faciale échouée' in message:
            return 'face_mismatch'
        elif 'tab_switch' in message or 'changement d\'onglet' in message:
            return 'tab_switch'
        elif 'window_blur' in message or 'perte de focus' in message:
            return 'window_blur'
        elif 'fullscreen_exit' in message or 'sortie plein écran' in message:
            return 'fullscreen_exit'
        elif 'copy_paste' in message or 'copier-coller' in message:
            return 'copy_paste'
        else:
            return 'unknown'
    
    def get_session_analytics(self, db: Session, session_id: int) -> Dict:
    
        session = db.query(SessionModel).filter(
            SessionModel.id_session == session_id
        ).first()
        
        if not session:
            return {
                'success': False,
                'message': 'Session non trouvée'
            }
        
        all_logs = session.logs
        
        log_counts = {}
        for log in all_logs:
            fraud_type = self._extract_fraud_type(log)
            log_counts[fraud_type] = log_counts.get(fraud_type, 0) + 1
        
        duree_secondes = 0
        if session.fin_session:
            duree_secondes = (session.fin_session - session.debut_session).seconds
        
        return {
            'session_id': session_id,
            'duree_minutes': duree_secondes // 60,
            'total_events': len(all_logs),
            'fraud_events': len([l for l in all_logs if l.type in ['fraud_indicator', 'face_mismatch']]),
            'event_breakdown': log_counts,
            'score': session.score.value if session.score else None
        }
    
    def get_leaderboard(self, db: Session, evaluation_id: int = None) -> List[Dict]:
       
        query = db.query(SessionModel).join(Score)
        
        if evaluation_id:
            query = query.filter(SessionModel.id_evaluation == evaluation_id)
        
        sessions = query.order_by(Score.value.desc()).all()
        
        leaderboard = []
        for session in sessions:
            leaderboard.append({
                'rank': len(leaderboard) + 1,
                'user': {
                    'id': session.user.id_user,
                    'nom': session.user.nom,
                    'matricule': session.user.matricule
                },
                'evaluation': {
                    'id': session.evaluation.id_evaluation,
                    'nom': session.evaluation.nom
                },
                'score': session.score.value,
                'date': session.debut_session.isoformat()
            })
        
        return leaderboard