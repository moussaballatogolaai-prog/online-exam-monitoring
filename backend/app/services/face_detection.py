import cv2
import numpy as np
from insightface.app import FaceAnalysis
from typing import List, Dict, Optional, Tuple
import time


class FaceDetectionService:
   
    
    def __init__(self, detection_threshold: float = 0.5):

        self.detection_threshold = detection_threshold
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
       
        print("🔄 Chargement du modèle RetinaFace...")
        try:
            import os
            
            current_dir = os.path.dirname(os.path.abspath(__file__))
            model_root = os.path.join(current_dir, '..', 'models')
            
            os.makedirs(model_root, exist_ok=True)
            
            print(f"📁 Dossier des modèles: {os.path.abspath(model_root)}")
            
            self.model = FaceAnalysis(
                name='buffalo_l',  
                root=model_root,   
                providers=['CPUExecutionProvider']  
            )
            
            self.model.prepare(
                ctx_id=-1,  
                det_thresh=self.detection_threshold,
                det_size=(640, 640)  
            )
            
            print("✅ Modèle chargé avec succès!")
            
        except Exception as e:
            print(f"❌ Erreur lors du chargement du modèle: {e}")
            raise
    
    def detect_faces(self, image: np.ndarray) -> List[Dict]:
  
        if image is None or image.size == 0:
            return []
        
        start_time = time.time()
        
        faces = self.model.get(image)
        
        detection_time = time.time() - start_time
        
        results = []
        for idx, face in enumerate(faces):
            bbox = face.bbox.astype(int)  
            x, y, x2, y2 = bbox
            width = x2 - x
            height = y2 - y
            
            landmarks = face.kps.astype(int).tolist()  
            
            confidence = float(face.det_score)
            
            results.append({
                'face_id': idx,
                'bbox': [int(x), int(y), int(width), int(height)],
                'confidence': round(confidence, 3),
                'landmarks': landmarks,
                'detection_time': round(detection_time, 3)
            })
        
        return results
    
    def detect_faces_from_path(self, image_path: str) -> List[Dict]:
      
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Impossible de charger l'image: {image_path}")
        return self.detect_faces(image)
    
    def draw_detections(self, image: np.ndarray, detections: List[Dict]) -> np.ndarray:
        
       
        output_image = image.copy()
        
        for detection in detections:
            bbox = detection['bbox']
            x, y, w, h = bbox
            confidence = detection['confidence']
            landmarks = detection['landmarks']
            
            cv2.rectangle(
                output_image,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),  # Vert
                2
            )
            
            label = f"Face {detection['face_id']}: {confidence:.2f}"
            cv2.putText(
                output_image,
                label,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )
            
            for landmark in landmarks:
                cv2.circle(output_image, tuple(landmark), 3, (0, 0, 255), -1)
        
        return output_image
    
    def get_largest_face(self, detections: List[Dict]) -> Optional[Dict]:
    
        if not detections:
            return None
        
        largest = max(detections, key=lambda d: d['bbox'][2] * d['bbox'][3])
        return largest
