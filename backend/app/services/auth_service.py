from sqlalchemy.orm import Session
from typing import Dict, Optional
import numpy as np
from ..database.models import User
from ..core.security import (
    verify_password, 
    create_access_token, 
    create_refresh_token,
    create_partial_token
)
from .face_service import FaceService


class AuthService:
  
    
    def __init__(self):
        self.face_service = FaceService()
    
    def login_step1(self, db: Session, matricule: str, password: str) -> Dict:
        
        user = db.query(User).filter(User.matricule == matricule).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Matricule ou mot de passe incorrect'
            }
        
        if not verify_password(password, user.password_hash):
            return {
                'success': False,
                'message': 'Matricule ou mot de passe incorrect'
            }
        
        if not user.is_verified:
            return {
                'success': False,
                'message': 'Vous n\'êtes pas encore vérifié par un administrateur'
            }
        
        if not user.face_enrolled:
            return {
                'success': False,
                'message': 'Reconnaissance faciale non configurée. Contactez un administrateur.'
            }
        
        partial_token = create_partial_token(user.id_user, user.matricule)
        
        return {
            'success': True,
            'partial_token': partial_token,
            'user_id': user.id_user,
            'name': user.nom,
            'matricule': user.matricule,
            'face_enrolled': True,
            'message': 'Étape 1 validée. Vérification faciale requise.'
        }
    
    def login_step2(self, db: Session, user_id: int, image: np.ndarray) -> Dict:
        verification = self.face_service.verify_user_face(db, user_id, image)
        
        if not verification['verified']:
            return {
                'success': False,
                'message': verification.get('message', 'Vérification faciale échouée'),
                'confidence': verification.get('confidence', 0.0)
            }
        
        user = db.query(User).filter(User.id_user == user_id).first()
        
        token_data = {
            'user_id': user.id_user,
            'matricule': user.matricule,
            'role': user.role
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token({'user_id': user.id_user})
        
        return {
            'success': True,
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'bearer',
            'user': {
                'id': user.id_user,
                'name': user.nom,
                'matricule': user.matricule,
                'role': user.role
            },
            'confidence': verification.get('confidence', 1.0),
            'message': 'Authentification réussie'
        }
    
    def logout(self, db: Session, user_id: int) -> Dict:
        
        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return {
                'success': False,
                'message': 'Utilisateur non trouvé'
            }
        
        return {
            'success': True,
            'message': f'{user.nom} déconnecté avec succès'
        }
    
    def get_current_user_info(self, db: Session, user_id: int) -> Optional[Dict]:

        user = db.query(User).filter(User.id_user == user_id).first()
        
        if not user:
            return None
        
        return {
            'id': user.id_user,
            'name': user.nom,
            'matricule': user.matricule,
            'role': user.role,
            'face_enrolled': user.face_enrolled,
            'is_verified': user.is_verified,
            'created_at': user.created_at.isoformat()
        }
    
    def refresh_access_token(self, db: Session, refresh_token: str) -> Dict:

        from ..core.security import decode_token
        from jose import JWTError
        
        try:
            payload = decode_token(refresh_token)
            user_id = payload.get('user_id')
            
            if user_id is None:
                return {
                    'success': False,
                    'message': 'Token invalide'
                }
            
            user = db.query(User).filter(User.id_user == user_id).first()
            
            if not user:
                return {
                    'success': False,
                    'message': 'Utilisateur non trouvé'
                }
            
            if not user.is_verified:
                return {
                    'success': False,
                    'message': 'Votre compte n\'est plus vérifié. Contactez un administrateur.'
                }
            
            token_data = {
                'user_id': user.id_user,
                'matricule': user.matricule,
                'role': user.role
            }
            
            new_access_token = create_access_token(token_data)
            new_refresh_token = create_refresh_token({'user_id': user.id_user})
            
            return {
                'success': True,
                'access_token': new_access_token,
                'refresh_token': new_refresh_token,
                'token_type': 'bearer',
                'user': {
                    'id': user.id_user,
                    'name': user.nom,
                    'matricule': user.matricule,
                    'role': user.role
                },
                'message': 'Token rafraîchi avec succès'
            }
            
        except JWTError:
            return {
                'success': False,
                'message': 'Token expiré ou invalide'
            }