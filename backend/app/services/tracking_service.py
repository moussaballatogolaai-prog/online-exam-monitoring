import cv2
import numpy as np
import mediapipe as mp
from typing import Dict, List, Optional, Tuple
from ..core.config import settings


class TrackingService:
   
    
    def __init__(self):
        print("🔄 Initialisation du service de tracking...")
        
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=2,  
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.gaze_threshold = settings.GAZE_DEVIATION_THRESHOLD
        self.head_pose_threshold = settings.HEAD_POSE_THRESHOLD
        
        print("✅ Service de tracking initialisé")
    
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        
        if frame is None or frame.size == 0:
            return {
                'num_faces': 0,
                'fraud_indicators': ['no_frame'],
                'fraud_detected': True,
                'confidence': 1.0
            }
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(frame_rgb)
        
        if not results.multi_face_landmarks:
            return {
                'num_faces': 0,
                'fraud_indicators': ['no_face_detected'],
                'fraud_detected': True,
                'confidence': 1.0
            }
        
        num_faces = len(results.multi_face_landmarks)
        
        if num_faces > 1:
            return {
                'num_faces': num_faces,
                'fraud_indicators': ['multiple_faces'],
                'fraud_detected': True,
                'confidence': 1.0
            }
        
        face_landmarks = results.multi_face_landmarks[0]
        h, w = frame.shape[:2]
        
        gaze_direction = self._calculate_gaze_direction(face_landmarks, w, h)
        
        head_pose = self._calculate_head_pose(face_landmarks, w, h)
        
        fraud_indicators = []
        
        if abs(gaze_direction[0]) > self.gaze_threshold or abs(gaze_direction[1]) > self.gaze_threshold:
            fraud_indicators.append('gaze_off_screen')
        
        if abs(head_pose['yaw']) > self.head_pose_threshold:
            fraud_indicators.append('head_turned_away')
        
        if abs(head_pose['pitch']) > self.head_pose_threshold:
            fraud_indicators.append('head_tilted_extreme')
        
        fraud_confidence = len(fraud_indicators) / 3.0  
        
        return {
            'num_faces': num_faces,
            'gaze_direction': gaze_direction,
            'head_pose': head_pose,
            'fraud_indicators': fraud_indicators,
            'fraud_detected': len(fraud_indicators) > 0,
            'confidence': round(fraud_confidence, 3)
        }
    
    def _calculate_gaze_direction(self, face_landmarks, w: int, h: int) -> List[float]:
    
        LEFT_IRIS = [474, 475, 476, 477]
        RIGHT_IRIS = [469, 470, 471, 472]
        
        left_iris_points = [face_landmarks.landmark[i] for i in LEFT_IRIS]
        right_iris_points = [face_landmarks.landmark[i] for i in RIGHT_IRIS]
        
        left_iris_center = np.mean([[p.x, p.y] for p in left_iris_points], axis=0)
        right_iris_center = np.mean([[p.x, p.y] for p in right_iris_points], axis=0)
        
        gaze_center = (left_iris_center + right_iris_center) / 2
        
        gaze_x = (gaze_center[0] - 0.5) * 2  # -1 à 1
        gaze_y = (gaze_center[1] - 0.5) * 2  # -1 à 1
        
        return [round(gaze_x, 3), round(gaze_y, 3)]
    
    def _calculate_head_pose(self, face_landmarks, w: int, h: int) -> Dict[str, float]:
      
        model_points = np.array([
            (0.0, 0.0, 0.0),            
            (0.0, -330.0, -65.0),       
            (-225.0, 170.0, -135.0),    
            (225.0, 170.0, -135.0),     
            (-150.0, -150.0, -125.0),   
            (150.0, -150.0, -125.0)     
        ], dtype=np.float64)
        
        landmark_indices = [1, 152, 33, 263, 61, 291]
        
        image_points = np.array([
            (face_landmarks.landmark[i].x * w, face_landmarks.landmark[i].y * h)
            for i in landmark_indices
        ], dtype=np.float64)
        
        focal_length = w
        center = (w / 2, h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float64)
        
        dist_coeffs = np.zeros((4, 1))
        
        success, rotation_vector, translation_vector = cv2.solvePnP(
            model_points,
            image_points,
            camera_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE
        )
        
        if not success:
            return {'yaw': 0.0, 'pitch': 0.0, 'roll': 0.0}
        
        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        
        yaw = np.degrees(np.arctan2(rotation_matrix[1, 0], rotation_matrix[0, 0]))
        pitch = np.degrees(np.arctan2(-rotation_matrix[2, 0], 
                          np.sqrt(rotation_matrix[2, 1]**2 + rotation_matrix[2, 2]**2)))
        roll = np.degrees(np.arctan2(rotation_matrix[2, 1], rotation_matrix[2, 2]))
        
        return {
            'yaw': round(yaw, 2),
            'pitch': round(pitch, 2),
            'roll': round(roll, 2)
        }
    
    def draw_tracking_info(self, frame: np.ndarray, tracking_data: Dict) -> np.ndarray:
    
        output = frame.copy()
        h, w = output.shape[:2]
        
        cv2.putText(output, f"Faces: {tracking_data['num_faces']}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if tracking_data['num_faces'] == 1:
            gaze = tracking_data.get('gaze_direction', [0, 0])
            cv2.putText(output, f"Gaze: ({gaze[0]:.2f}, {gaze[1]:.2f})", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            head_pose = tracking_data.get('head_pose', {})
            cv2.putText(output, f"Yaw: {head_pose.get('yaw', 0):.1f}°", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            cv2.putText(output, f"Pitch: {head_pose.get('pitch', 0):.1f}°", (10, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        if tracking_data['fraud_detected']:
            fraud_text = "FRAUDE: " + ", ".join(tracking_data['fraud_indicators'])
            cv2.putText(output, fraud_text, (10, h - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        else:
            cv2.putText(output, "STATUS: OK", (10, h - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return output
    
    def cleanup(self):
        if self.face_mesh:
            self.face_mesh.close()