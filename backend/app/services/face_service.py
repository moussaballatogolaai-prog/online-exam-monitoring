
import cv2
import numpy as np
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from ..database.models import User
from ..core.config import settings

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'services'))

try:
    from app.services.face_detection import FaceDetectionService
    from app.services.face_recognition import FaceRecognitionService as BaseFaceRecognitionService
except ImportError:
    print("⚠️  Import des services de détection/reconnaissance depuis les fichiers fournis")


class FaceService:
  
    
    def __init__(self):
        print("🔄 Initialisation du service facial...")
        
        self.detector = FaceDetectionService(
            detection_threshold=settings.FACE_DETECTION_THRESHOLD
        )
        
        self.arcface_model = self.detector.model
        
        self.similarity_threshold = settings.FACE_SIMILARITY_THRESHOLD
        
        print("✅ Service facial initialisé")
    
    def detect_faces(self, image: np.ndarray) -> List[Dict]:
       
        return self.detector.detect_faces(image)
    
    def get_face_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:
        
        faces = self.arcface_model.get(image)
        
        if len(faces) == 0:
            return None
        
        largest_face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
        
        return largest_face.normed_embedding
    
    def enroll_user_face(self, db: Session, user_id: int, images: List[np.ndarray]) -> Dict:
      
        print(f"\n📝 Enrollment facial pour user_id={user_id}")
        print(f"🖼️  Nombre d'images: {len(images)}")
        
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            return {
                "success": False,
                "message": "Utilisateur non trouvé"
            }
        
        embeddings = []
        valid_images = 0
        
        for idx, image in enumerate(images):
            embedding = self.get_face_embedding(image)
            
            if embedding is not None:
                embeddings.append(embedding)
                valid_images += 1
                print(f"  ✓ Image {idx + 1}: Embedding extrait")
            else:
                print(f"  ✗ Image {idx + 1}: Aucun visage détecté")
        
        if len(embeddings) < 3:
            return {
                "success": False,
                "message": f"Pas assez d'images valides ({valid_images}/3 minimum)",
                "valid_images": valid_images
            }
        
        mean_embedding = np.mean(embeddings, axis=0)
        
        mean_embedding = mean_embedding / np.linalg.norm(mean_embedding)
        
        user.face_embedding = mean_embedding.tolist()
        user.face_enrolled = True
        
        db.commit()
        db.refresh(user)
        
        print(f"✅ Enrollment réussi pour {user.nom}")
        print(f"   Images valides: {len(embeddings)}")
        
        return {
            "success": True,
            "message": "Enrollment facial réussi",
            "user_id": user_id,
            "num_samples": len(embeddings)
        }
    
    def verify_user_face(self, db: Session, user_id: int, image: np.ndarray) -> Dict:
      
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            return {
                "verified": False,
                "message": "Utilisateur non trouvé"
            }
        
        if not user.face_enrolled or user.face_embedding is None:
            return {
                "verified": False,
                "message": "Utilisateur non enregistré pour la reconnaissance faciale"
            }
        
        embedding = self.get_face_embedding(image)
        
        if embedding is None:
            return {
                "verified": False,
                "message": "Aucun visage détecté dans l'image"
            }
        
     
        
        user_embedding = np.array(user.face_embedding)
        similarity = np.dot(embedding, user_embedding) 
        
        verified = similarity >= self.similarity_threshold
        
        return {
            "verified": verified,
            "user_id": user_id,
            "name": user.nom,
            "matricule": user.matricule,
            "confidence": float(similarity),
            "message": "Identité confirmée" if verified else "Identité non confirmée"
        }
    
    def identify_user(self, db: Session, image: np.ndarray) -> Optional[Dict]:

        embedding = self.get_face_embedding(image)
        
        if embedding is None:
            return None
        
        users_with_faces = db.query(User).filter(
            User.face_enrolled == True,
            User.face_embedding.isnot(None)
        ).all()
        
        if len(users_with_faces) == 0:
            return None
        
        best_match = None
        best_similarity = 0.0
        
        for user in users_with_faces:
            user_embedding = np.array(user.face_embedding)
            similarity = np.dot(embedding, user_embedding)
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = user
        
        if best_similarity >= self.similarity_threshold:
            return {
                "user_id": best_match.id_user,
                "name": best_match.nom,
                "matricule": best_match.matricule,
                "confidence": float(best_similarity),
                "verified": True
            }
        else:
            return {
                "verified": False,
                "confidence": float(best_similarity),
                "message": "Personne inconnue"
            }
    
    def delete_user_face(self, db: Session, user_id: int) -> bool:
        
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            return False
        
        user.face_embedding = None
        user.face_enrolled = False
        db.commit()
        
        print(f"🗑️  Embedding facial supprimé pour {user.nom}")
        return True