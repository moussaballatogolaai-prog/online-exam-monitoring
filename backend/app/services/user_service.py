
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Dict, Optional
import numpy as np
from ..database.models import User, Session as SessionModel, Evaluation
from ..core.security import hash_password, verify_password
from .face_service import FaceService


class UserService:
    
    def __init__(self):
        self.face_service = FaceService()
    
    
    def register_user(
        self,
        db: Session,
        nom: str,
        matricule: str,
        password: str,
        face_images: Optional[List[np.ndarray]] = None
    ) -> Dict:
    
        existing = db.query(User).filter(User.matricule == matricule).first()
        if existing:
            return {
                'success': False,
                'message': f'Le matricule {matricule} existe déjà'
            }
        
        password_hash = hash_password(password)
        
        new_user = User(
            nom=nom,
            matricule=matricule,
            password_hash=password_hash,
            role='STUDENT',  
            face_enrolled=False,
            is_verified=False 
        )
        
        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            face_enrollment_status = None
            if face_images and len(face_images) >= 3:
                face_enrollment = self.face_service.enroll_user_face(
                    db, new_user.id_user, face_images
                )
                face_enrollment_status = face_enrollment
            
            return {
                'success': True,
                'message': 'Inscription réussie. Votre compte doit être vérifié par un administrateur avant de pouvoir vous connecter.',
                'user': {
                    'id': new_user.id_user,
                    'nom': new_user.nom,
                    'matricule': new_user.matricule,
                    'role': new_user.role,
                    'face_enrolled': new_user.face_enrolled,
                    'is_verified': new_user.is_verified,
                    'created_at': new_user.created_at.isoformat()
                },
                'face_enrollment': face_enrollment_status
            }
            
        except IntegrityError:
            db.rollback()
            return {
                'success': False,
                'message': 'Erreur lors de l\'inscription (contrainte d\'unicité)'
            }
    
    
    def create_user(
        self, 
        db: Session, 
        nom: str, 
        matricule: str, 
        password: str,
        role: str = "STUDENT",
        face_images: Optional[List[np.ndarray]] = None
    ) -> Dict:
        
        existing = db.query(User).filter(User.matricule == matricule).first()
        if existing:
            return {
                'success': False,
                'message': f'Le matricule {matricule} existe déjà'
            }
        
        password_hash = hash_password(password)
        
        new_user = User(
            nom=nom,
            matricule=matricule,
            password_hash=password_hash,
            role=role,
            face_enrolled=False,
            is_verified=True  
        )
        
        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            face_enrollment_status = None
            if face_images and len(face_images) >= 3:
                face_enrollment = self.face_service.enroll_user_face(
                    db, new_user.id_user, face_images
                )
                face_enrollment_status = face_enrollment
            
            return {
                'success': True,
                'message': 'Utilisateur créé avec succès',
                'user': {
                    'id': new_user.id_user,
                    'nom': new_user.nom,
                    'matricule': new_user.matricule,
                    'role': new_user.role,
                    'face_enrolled': new_user.face_enrolled,
                    'is_verified': new_user.is_verified,
                    'created_at': new_user.created_at.isoformat()
                },
                'face_enrollment': face_enrollment_status
            }
            
        except IntegrityError:
            db.rollback()
            return {
                'success': False,
                'message': 'Erreur lors de la création (contrainte d\'unicité)'
            }
    
    def get_all_users(self, db: Session) -> List[Dict]:
        
        users = db.query(User).all()
        
        return [{
            'id': user.id_user,
            'nom': user.nom,
            'matricule': user.matricule,
            'role': user.role,
            'face_enrolled': user.face_enrolled,
            'is_verified': user.is_verified,  
            'created_at': user.created_at.isoformat()
        } for user in users]
    
    def get_user_by_id(self, db: Session, user_id: int) -> Optional[Dict]:
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return None
        
        return {
            'id': user.id_user,
            'nom': user.nom,
            'matricule': user.matricule,
            'role': user.role,
            'face_enrolled': user.face_enrolled,
            'is_verified': user.is_verified,  # ✅ AJOUT
            'created_at': user.created_at.isoformat()
        }
    
    def verify_user(self, db: Session, user_id: int) -> Dict:
     
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        if user.is_verified:
            return {
                'success': False,
                'message': f'{user.nom} est déjà vérifié'
            }
        
        user.is_verified = True
        db.commit()
        db.refresh(user)
        
        return {
            'success': True,
            'message': f'Utilisateur {user.nom} vérifié avec succès',
            'user': {
                'id': user.id_user,
                'nom': user.nom,
                'matricule': user.matricule,
                'role': user.role,
                'is_verified': user.is_verified
            }
        }
    
    def unverify_user(self, db: Session, user_id: int) -> Dict:
   
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        if not user.is_verified:
            return {
                'success': False,
                'message': f'{user.nom} n\'est pas vérifié'
            }
        
        user.is_verified = False
        db.commit()
        db.refresh(user)
        
        return {
            'success': True,
            'message': f'Vérification de {user.nom} révoquée',
            'user': {
                'id': user.id_user,
                'nom': user.nom,
                'matricule': user.matricule,
                'role': user.role,
                'is_verified': user.is_verified
            }
        }
    
    def update_user(
        self, 
        db: Session, 
        user_id: int,
        nom: Optional[str] = None,
        matricule: Optional[str] = None,
        password: Optional[str] = None,
        role: Optional[str] = None,
        face_images: Optional[List[np.ndarray]] = None
    ) -> Dict:
      
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        if nom:
            user.nom = nom
        
        if matricule:
            existing = db.query(User).filter(
                User.matricule == matricule,
                User.id_user != user_id
            ).first()
            if existing:
                return {
                    'success': False,
                    'message': f'Le matricule {matricule} est déjà utilisé'
                }
            user.matricule = matricule
        
        if password:
            user.password_hash = hash_password(password)
        
        if role in ['STUDENT', 'ADMIN']:
            user.role = role
        
        try:
            face_enrollment_status = None
            if face_images and len(face_images) >= 3:
                face_enrollment = self.face_service.enroll_user_face(
                    db, user_id, face_images
                )
                face_enrollment_status = face_enrollment
            
            db.commit()
            db.refresh(user)
            
            return {
                'success': True,
                'message': 'Utilisateur mis à jour',
                'user': {
                    'id': user.id_user,
                    'nom': user.nom,
                    'matricule': user.matricule,
                    'role': user.role,
                    'face_enrolled': user.face_enrolled,
                    'is_verified': user.is_verified  # ✅ AJOUT
                },
                'face_enrollment': face_enrollment_status
            }
            
        except IntegrityError:
            db.rollback()
            return {
                'success': False,
                'message': 'Erreur lors de la mise à jour'
            }
    
    def delete_user(self, db: Session, user_id: int) -> Dict:
      
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        db.delete(user)
        db.commit()
        
        return {
            'success': True,
            'message': f'Utilisateur {user.nom} supprimé'
        }
    
    
    def get_user_profile(self, db: Session, user_id: int) -> Optional[Dict]:
       
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return None
        
        total_sessions = db.query(SessionModel).filter(
            SessionModel.id_user == user_id
        ).count()
        
        completed_sessions = db.query(SessionModel).filter(
            SessionModel.id_user == user_id,
            SessionModel.etat_session == 'terminee'
        ).count()
        
        evaluations_count = len(user.evaluations)
        
        return {
            'id': user.id_user,
            'nom': user.nom,
            'matricule': user.matricule,
            'role': user.role,
            'face_enrolled': user.face_enrolled,
            'is_verified': user.is_verified,  
            'created_at': user.created_at.isoformat(),
            'statistics': {
                'total_sessions': total_sessions,
                'completed_sessions': completed_sessions,
                'evaluations_registered': evaluations_count
            }
        }
    
    def update_user_profile(
        self, 
        db: Session, 
        user_id: int,
        nom: Optional[str] = None
    ) -> Dict:
      
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        if nom:
            user.nom = nom
        
        db.commit()
        db.refresh(user)
        
        return {
            'success': True,
            'message': 'Profil mis à jour',
            'user': {
                'id': user.id_user,
                'nom': user.nom,
                'matricule': user.matricule,
                'role': user.role
            }
        }
    
    def change_password(
        self, 
        db: Session, 
        user_id: int,
        old_password: str,
        new_password: str
    ) -> Dict:
      
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        if not verify_password(old_password, user.password_hash):
            return {
                'success': False,
                'message': 'Ancien mot de passe incorrect'
            }
        
        user.password_hash = hash_password(new_password)
        db.commit()
        
        return {
            'success': True,
            'message': 'Mot de passe changé avec succès'
        }