from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Dict, Optional
from datetime import datetime
from ..database.models import Evaluation, User, UserEvaluation
from sqlalchemy.orm import joinedload


class EvaluationService:    
    def create_evaluation(
        self,
        db: Session,
        nom: str,
        date: datetime,
        duree: int,
        user_ids: Optional[List[int]] = None
    ) -> Dict:
        
        new_eval = Evaluation(
            nom=nom,
            date=date,
            duree=duree,
            etat='planifie'
        )
        
        try:
            db.add(new_eval)
            db.flush()  
            if user_ids:
                for user_id in user_ids:
                    user = db.query(User).filter(User.id_user == user_id).first()
                    if user:
                        new_eval.users.append(user)
            
            db.commit()
            db.refresh(new_eval)
            
            return {
                'success': True,
                'message': 'Évaluation créée avec succès',
                'evaluation': {
                    'id': new_eval.id_evaluation,
                    'nom': new_eval.nom,
                    'date': new_eval.date.isoformat(),
                    'duree': new_eval.duree,
                    'etat': new_eval.etat,
                    'students_count': len(new_eval.users),
                    'created_at': new_eval.created_at.isoformat()
                }
            }
            
        except Exception as e:
            db.rollback()
            return {
                'success': False,
                'message': f'Erreur lors de la création : {str(e)}'
            }
    
    def get_all_evaluations(self, db: Session) -> List[Dict]:
     
        evaluations = db.query(Evaluation)\
            .options(joinedload(Evaluation.users), joinedload(Evaluation.sessions))\
            .order_by(Evaluation.date.desc())\
            .all()

        response = [{
            'id': eval.id_evaluation,
            'nom': eval.nom,
            'date': eval.date.isoformat() if eval.date else None,
            'duree': eval.duree,
            'etat': eval.etat,
            'students_count': len(eval.users) if eval.users else 0,
            'sessions_count': len(eval.sessions) if eval.sessions else 0,
            'created_at': eval.created_at.isoformat() if eval.created_at else None
        } for eval in evaluations]

        return response
    def get_evaluation_by_id(self, db: Session, evaluation_id: int) -> Optional[Dict]:
    
        evaluation = db.query(Evaluation).filter(
            Evaluation.id_evaluation == evaluation_id
        ).first()
        
        if not evaluation:
            return None
        
        return {
            'id': evaluation.id_evaluation,
            'nom': evaluation.nom,
            'date': evaluation.date.isoformat(),
            'duree': evaluation.duree,
            'etat': evaluation.etat,
            'created_at': evaluation.created_at.isoformat(),
            'students': [{
                'id': user.id_user,
                'nom': user.nom,
                'matricule': user.matricule
            } for user in evaluation.users],
            'sessions': [{
                'id': session.id_session,
                'user_id': session.id_user,
                'debut': session.debut_session.isoformat(),
                'fin': session.fin_session.isoformat() if session.fin_session else None,
                'etat': session.etat_session
            } for session in evaluation.sessions]
        }
    
    def update_evaluation(
        self,
        db: Session,
        evaluation_id: int,
        nom: Optional[str] = None,
        date: Optional[datetime] = None,
        duree: Optional[int] = None,
        etat: Optional[str] = None
    ) -> Dict:
      
        evaluation = db.query(Evaluation).filter(
            Evaluation.id_evaluation == evaluation_id
        ).first()
        
        if not evaluation:
            return {
                'success': False,
                'message': 'Évaluation non trouvée'
            }
        
        if nom:
            evaluation.nom = nom
        if date:
            evaluation.date = date
        if duree:
            evaluation.duree = duree
        if etat in ['planifie', 'annule']:
            evaluation.etat = etat
        
        try:
            db.commit()
            db.refresh(evaluation)
            
            return {
                'success': True,
                'message': 'Évaluation mise à jour',
                'evaluation': {
                    'id': evaluation.id_evaluation,
                    'nom': evaluation.nom,
                    'date': evaluation.date.isoformat(),
                    'duree': evaluation.duree,
                    'etat': evaluation.etat
                }
            }
            
        except Exception as e:
            db.rollback()
            return {
                'success': False,
                'message': f'Erreur lors de la mise à jour : {str(e)}'
            }
    
    def delete_evaluation(self, db: Session, evaluation_id: int) -> Dict:
    
        evaluation = db.query(Evaluation).filter(
            Evaluation.id_evaluation == evaluation_id
        ).first()
        
        if not evaluation:
            return {
                'success': False,
                'message': 'Évaluation non trouvée'
            }
        
        db.delete(evaluation)
        db.commit()
        
        return {
            'success': True,
            'message': f'Évaluation "{evaluation.nom}" supprimée'
        }
    
    def register_students(
        self,
        db: Session,
        evaluation_id: int,
        user_ids: List[int]
    ) -> Dict:
       
        evaluation = db.query(Evaluation).filter(
            Evaluation.id_evaluation == evaluation_id
        ).first()
        
        if not evaluation:
            return {
                'success': False,
                'message': 'Évaluation non trouvée'
            }
        
        registered_count = 0
        errors = []
        
        for user_id in user_ids:
            user = db.query(User).filter(User.id_user == user_id).first()
            
            if not user:
                errors.append(f'Utilisateur {user_id} non trouvé')
                continue
            
            if user in evaluation.users:
                errors.append(f'{user.nom} déjà inscrit')
                continue
            
            evaluation.users.append(user)
            registered_count += 1
        
        db.commit()
        
        return {
            'success': True,
            'message': f'{registered_count} étudiant(s) inscrit(s)',
            'registered_count': registered_count,
            'errors': errors if errors else None
        }
    
    def unregister_student(
        self,
        db: Session,
        evaluation_id: int,
        user_id: int
    ) -> Dict:
       
        evaluation = db.query(Evaluation).filter(
            Evaluation.id_evaluation == evaluation_id
        ).first()
        
        if not evaluation:
            return {
                'success': False,
                'message': 'Évaluation non trouvée'
            }
        
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        if user not in evaluation.users:
            return {
                'success': False,
                'message': 'Étudiant non inscrit à cette évaluation'
            }
        
        evaluation.users.remove(user)
        db.commit()
        
        return {
            'success': True,
            'message': f'{user.nom} désinscrit de l\'évaluation'
        }
    
    def get_user_evaluations(self, db: Session, user_id: int) -> List[Dict]:
    
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return []
        
        return [{
            'id': eval.id_evaluation,
            'nom': eval.nom,
            'date': eval.date.isoformat(),
            'duree': eval.duree,
            'etat': eval.etat
        } for eval in user.evaluations]