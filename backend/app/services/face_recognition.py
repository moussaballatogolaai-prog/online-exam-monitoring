
import cv2
import numpy as np
import json
import os
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from sklearn.metrics.pairwise import cosine_similarity
import uuid

try:
    from .face_detection import FaceDetectionService
except ImportError:
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from app.services.face_detection import FaceDetectionService


class FaceRecognitionService:
  
    
    def __init__(self, 
                 detector: FaceDetectionService = None,
                 database_path: str = None,
                 similarity_threshold: float = 0.6):
        
        self.detector = detector if detector else FaceDetectionService()
        
        self.arcface_model = self.detector.model  
        if database_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_dir = os.path.join(current_dir, '..', 'data')
            os.makedirs(data_dir, exist_ok=True)
            database_path = os.path.join(data_dir, 'face_database.json')
        
        self.database_path = database_path
        self.similarity_threshold = similarity_threshold
        
        self.database = self._load_database()
        
        print(f"✅ Service de reconnaissance initialisé")
        print(f"📁 Base de données: {self.database_path}")
        print(f"👥 Utilisateurs enregistrés: {len(self.database['users'])}")
    
    def _load_database(self) -> Dict:
       
        if os.path.exists(self.database_path):
            try:
                with open(self.database_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Erreur lors du chargement de la DB: {e}")
                return {"users": []}
        else:
            return {"users": []}
    
    def _save_database(self):
        try:
            with open(self.database_path, 'w', encoding='utf-8') as f:
                json.dump(self.database, f, indent=2, ensure_ascii=False)
            print(f"💾 Base de données sauvegardée ({len(self.database['users'])} utilisateurs)")
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
    
    def _crop_face(self, image: np.ndarray, bbox: List[int]) -> np.ndarray:
        
        x, y, w, h = bbox
        
        padding = int(max(w, h) * 0.1)
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(image.shape[1], x + w + padding)
        y2 = min(image.shape[0], y + h + padding)
        
        return image[y1:y2, x1:x2]
    
    def get_face_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:

        faces = self.detector.model.get(image)
        
        if len(faces) == 0:
            return None
        
        largest_face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
        
        embedding = largest_face.normed_embedding  
        return embedding
    
    def enroll_user(self, 
                    name: str, 
                    images: List[np.ndarray],
                    matricule: str = None,
                    min_images: int = 3) -> Dict:
    
        print(f"\n📝 Enrollment de: {name}")
   
        if matricule:
            print(f"🎓 Matricule: {matricule}")
        print(f"🖼️  Nombre d'images fournies: {len(images)}")
        
        existing_user = None
        
        if matricule:
            existing_user = self._get_user_by_matricule(matricule)
            if existing_user:
                return {
                    "success": False,
                    "message": f"Un utilisateur avec le matricule '{matricule}' existe déjà.",
                    "user_id": existing_user['id']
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
        
        if len(embeddings) < min_images:
            return {
                "success": False,
                "message": f"Pas assez d'images valides ({valid_images}/{min_images} minimum)",
                "valid_images": valid_images
            }
        
        mean_embedding = np.mean(embeddings, axis=0)
        
        mean_embedding = mean_embedding / np.linalg.norm(mean_embedding)
        
        user_id = str(uuid.uuid4())
        user_entry = {
            "id": user_id,
            "name": name,
            "matricule": matricule,  
            "embedding": mean_embedding.tolist(), 
            "enrolled_at": datetime.now().isoformat(),
            "num_samples": len(embeddings)
        }
        
        self.database['users'].append(user_entry)
        self._save_database()
        
        print(f"✅ Enrollment réussi!")
        print(f"   ID: {user_id}")
        print(f"   Images valides: {len(embeddings)}")
        
        return {
            "success": True,
            "message": "Utilisateur enregistré avec succès",
            "user_id": user_id,
            "name": name,
            "matricule": matricule,
            "num_samples": len(embeddings)
        }
    
    def identify(self, image: np.ndarray) -> Optional[Dict]:
     
        embedding = self.get_face_embedding(image)
        
        if embedding is None:
            return None
        
        if len(self.database['users']) == 0:
            return None
        
        best_match = None
        best_similarity = 0.0
        
        for user in self.database['users']:
            user_embedding = np.array(user['embedding'])
            
            similarity = cosine_similarity(
                embedding.reshape(1, -1),
                user_embedding.reshape(1, -1)
            )[0][0]
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = user
        
        if best_similarity >= self.similarity_threshold:
            return {
                "user_id": best_match['id'],
                "name": best_match['name'],
                "confidence": float(best_similarity),
                "verified": True
            }
        else:
            return {
                "verified": False,
                "confidence": float(best_similarity),
                "message": "Personne inconnue"
            }
    
    def verify(self, image: np.ndarray, identifier: str, identifier_type: str = "email") -> Dict:
        
        if identifier_type == "email":
            user = self._get_user_by_email(identifier)
        elif identifier_type == "matricule":
            user = self._get_user_by_matricule(identifier)
        elif identifier_type == "name":
            user = self._get_user_by_name(identifier)
        else:
            return {
                "verified": False,
                "message": f"Type d'identifiant invalide: {identifier_type}"
            }
        
        if user is None:
            return {
                "verified": False,
                "message": f"Utilisateur avec {identifier_type} '{identifier}' non trouvé dans la base de données"
            }
        
        embedding = self.get_face_embedding(image)
        
        if embedding is None:
            return {
                "verified": False,
                "message": "Aucun visage détecté dans l'image"
            }
        
        user_embedding = np.array(user['embedding'])
        similarity = cosine_similarity(
            embedding.reshape(1, -1),
            user_embedding.reshape(1, -1)
        )[0][0]
        
        verified = similarity >= self.similarity_threshold
        
        return {
            "verified": verified,
            "name": user['name'],
            "user_id": user['id'],
            "email": user.get('email'),
            "matricule": user.get('matricule'),
            "confidence": float(similarity),
            "message": "Identité confirmée" if verified else "Identité non confirmée"
        }
    
    def _get_user_by_name(self, name: str) -> Optional[Dict]:
        for user in self.database['users']:
            if user['name'].lower() == name.lower():
                return user
        return None
 
    
    def _get_user_by_matricule(self, matricule: str) -> Optional[Dict]:
        if not matricule:
            return None
        for user in self.database['users']:
            if user.get('matricule') and user['matricule'].lower() == matricule.lower():
                return user
        return None
    
    def list_users(self) -> List[Dict]:
        return [{
            "id": user['id'],
            "name": user['name'],
            "email": user.get('email', 'N/A'),
            "matricule": user.get('matricule', 'N/A'),
            "enrolled_at": user['enrolled_at'],
            "num_samples": user['num_samples']
        } for user in self.database['users']]
    
    def delete_user(self, identifier: str, identifier_type: str = "matricule") -> bool:
    
        initial_count = len(self.database['users'])
        
        if identifier_type == "matricule":
            self.database['users'] = [u for u in self.database['users'] 
                                      if not u.get('matricule') or u['matricule'].lower() != identifier.lower()]
        else:  # name
            self.database['users'] = [u for u in self.database['users'] 
                                      if u['name'].lower() != identifier.lower()]
        
        if len(self.database['users']) < initial_count:
            self._save_database()
            print(f"🗑️  Utilisateur '{identifier}' supprimé")
            return True
        return False

