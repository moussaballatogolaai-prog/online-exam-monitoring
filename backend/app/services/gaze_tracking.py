import cv2
import numpy as np
import torch
import torch.nn as nn
import torchvision
from torchvision import transforms
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time
from collections import deque
import os
import mediapipe as mp
import gdown


class AlertType(Enum):
    LOOKING_AWAY = "regard_detourne"
    NO_FACE = "visage_absent"
    MULTIPLE_FACES = "plusieurs_visages"
    LOOKING_DOWN = "regarde_en_bas"
    LOOKING_SIDE = "regarde_sur_le_cote"
    LOOKING_UP = "regarde_en_haut"
    EYES_CLOSED = "yeux_fermes"
    LOW_ATTENTION = "attention_faible"


@dataclass
class IrisData:
    left_iris_center: Optional[Tuple[int, int]]
    right_iris_center: Optional[Tuple[int, int]]
    left_eye_ratio: float  # EAR
    right_eye_ratio: float
    iris_yaw: float
    iris_pitch: float


@dataclass
class GazeData:
    gaze_pitch: float
    gaze_yaw: float
    iris_data: Optional[IrisData]
    face_detected: bool
    alerts: List[AlertType]
    attention_score: float
    timestamp: float


class MediaPipeFaceTracker:
    
    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]
    LEFT_IRIS = [468, 469, 470, 471, 472]
    RIGHT_IRIS = [473, 474, 475, 476, 477]
    
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=2,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)
        
        faces = []
        iris_list = []
        
        if results.multi_face_landmarks:
            h, w = frame.shape[:2]
            
            for face_lm in results.multi_face_landmarks:
                landmarks = [(int(lm.x * w), int(lm.y * h)) for lm in face_lm.landmark]
                faces.append(landmarks)
                
                iris = self._extract_iris(landmarks, w, h)
                iris_list.append(iris)
        
        return faces, iris_list
    
    def _extract_iris(self, landmarks, w, h):
     
        left_iris = landmarks[468] if len(landmarks) > 468 else None
        right_iris = landmarks[473] if len(landmarks) > 473 else None
        
        left_ear = self._calc_ear(landmarks, self.LEFT_EYE)
        right_ear = self._calc_ear(landmarks, self.RIGHT_EYE)
        
        iris_yaw, iris_pitch = self._calc_iris_direction(landmarks, left_iris, right_iris, w, h)
        
        return IrisData(
            left_iris_center=left_iris,
            right_iris_center=right_iris,
            left_eye_ratio=left_ear,
            right_eye_ratio=right_ear,
            iris_yaw=iris_yaw,
            iris_pitch=iris_pitch
        )
    
    def _calc_ear(self, landmarks, indices):
        if len(landmarks) < max(indices):
            return 0.3
        
        pts = [landmarks[i] for i in indices]
        
        v1 = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
        v2 = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
        h = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
        
        return (v1 + v2) / (2.0 * h) if h > 0 else 0.3
    
    def _calc_iris_direction(self, landmarks, left_iris, right_iris, w, h):
        if not left_iris or not right_iris:
            return 0.0, 0.0
        
        left_eye_center = np.mean([landmarks[33], landmarks[133]], axis=0)
        right_eye_center = np.mean([landmarks[362], landmarks[263]], axis=0)
        
        left_dev = np.array(left_iris) - left_eye_center
        right_dev = np.array(right_iris) - right_eye_center
        avg_dev = (left_dev + right_dev) / 2
        
        yaw = avg_dev[0] / (w * 0.02) * 25
        pitch = -avg_dev[1] / (h * 0.02) * 20
        
        return float(yaw), float(pitch)



class L2CS(nn.Module):
    def __init__(self):
        super(L2CS, self).__init__()
        self.inplanes = 64
        
        self.conv1 = nn.Conv2d(3, 64, 7, 2, 3, bias=False)
        self.bn1 = nn.BatchNorm2d(64)
        self.relu = nn.ReLU(inplace=True)
        self.maxpool = nn.MaxPool2d(3, 2, 1)
        
        block = torchvision.models.resnet.Bottleneck
        self.layer1 = self._make_layer(block, 64, 3)
        self.layer2 = self._make_layer(block, 128, 4, 2)
        self.layer3 = self._make_layer(block, 256, 6, 2)
        self.layer4 = self._make_layer(block, 512, 3, 2)
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        
        self.fc_yaw = nn.Linear(2048, 90)
        self.fc_pitch = nn.Linear(2048, 90)
    
    def _make_layer(self, block, planes, blocks, stride=1):
        downsample = None
        if stride != 1 or self.inplanes != planes * 4:
            downsample = nn.Sequential(
                nn.Conv2d(self.inplanes, planes * 4, 1, stride, bias=False),
                nn.BatchNorm2d(planes * 4)
            )
        
        layers = [block(self.inplanes, planes, stride, downsample)]
        self.inplanes = planes * 4
        for _ in range(1, blocks):
            layers.append(block(self.inplanes, planes))
        
        return nn.Sequential(*layers)
    
    def forward(self, x):
        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu(x)
        x = self.maxpool(x)
        
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        
        x = self.avgpool(x)
        x = torch.flatten(x, 1)
        
        return self.fc_yaw(x), self.fc_pitch(x)



class GazeTrackingService:
    
    def __init__(self):
        print("🔄 Initialisation service OPTIMISÉ...")
        
        self.device = torch.device('cpu')
        
        print("📥 MediaPipe Face Mesh...")
        self.mp_tracker = MediaPipeFaceTracker()
        print("   ✅ OK")
        
        print("📥 L2CS-Net...")
        self.gaze_model = self._load_l2cs()
        
        self.transform = transforms.Compose([
            transforms.ToPILImage(),
            transforms.Resize((224, 224)),  # Au lieu de 448
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
        
        self.thresholds = {
            'gaze_yaw': 20,          
            'gaze_pitch_down': 20,   
            'gaze_pitch_up': 20,     
            'iris_deviation': 12,    
            'ear_closed': 0.17,
            'attention_alert': 0.75,
            'sustained_away_frames': 10  
        }
        
        # 
        self.gaze_history = deque(maxlen=3)
        self.iris_history = deque(maxlen=2)
        self.alert_history = deque(maxlen=30)
        
        self.away_counter = 0
        self.looking_side_counter = 0
        self.looking_down_counter = 0
        self.looking_up_counter = 0
        
        self.idx_tensor = torch.FloatTensor(range(90)).to(self.device)
        
        self.total_frames = 0
        self.alert_count = {a: 0 for a in AlertType}
        
        print("✅ Service prêt ! Objectif: 15-25 FPS")
    
    def _load_l2cs(self):
        model = L2CS()
        model.to(self.device)
        model.eval()
        
        models_dir = 'models/gaze_tracking'
        os.makedirs(models_dir, exist_ok=True)
        weights_path = os.path.join(models_dir, 'L2CSNet.pkl')
        
        if not os.path.exists(weights_path):
            print("   ⬇️  Téléchargement poids...")
            try:
                url = "https://drive.google.com/uc?id=1L4FMEK_ZNNx3lRPwt3U-PKmY46RZmFIp"
                gdown.download(url, weights_path, quiet=False)
            except:
                print("   ⚠️  Téléchargement échoué (mode prototype)")
        
        if os.path.exists(weights_path):
            try:
                state = torch.load(weights_path, map_location=self.device)
                model.load_state_dict(state, strict=False)
                print("   ✅ Poids chargés")
            except:
                print("   ⚠️  Erreur chargement poids")
        
        return model
    
    def _get_face_bbox(self, landmarks):
        xs = [p[0] for p in landmarks]
        ys = [p[1] for p in landmarks]
        
        x1, x2 = min(xs), max(xs)
        y1, y2 = min(ys), max(ys)
        
        w, h = x2 - x1, y2 - y1
        pad_x, pad_y = int(w * 0.1), int(h * 0.1)
        
        return x1 - pad_x, y1 - pad_y, w + 2*pad_x, h + 2*pad_y
    
    def _estimate_gaze(self, face_img):
        with torch.no_grad():
            rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
            tensor = self.transform(rgb).unsqueeze(0).to(self.device)
            
            yaw_logits, pitch_logits = self.gaze_model(tensor)
            
            yaw_prob = torch.softmax(yaw_logits, 1)
            pitch_prob = torch.softmax(pitch_logits, 1)
            
            yaw = torch.sum(yaw_prob * self.idx_tensor, 1).item() * 4 - 180
            pitch = torch.sum(pitch_prob * self.idx_tensor, 1).item() * 4 - 180
            
            return pitch, yaw
    
    def _detect_alerts(self, data, num_faces):
        alerts = []
        
        if not data.face_detected:
            alerts.append(AlertType.NO_FACE)
            return alerts
        
        if num_faces > 1:
            alerts.append(AlertType.MULTIPLE_FACES)
        
        if abs(data.gaze_yaw) > self.thresholds['gaze_yaw']:
            alerts.append(AlertType.LOOKING_SIDE)
        
        if data.gaze_pitch > self.thresholds['gaze_pitch_down']:
            alerts.append(AlertType.LOOKING_DOWN)
        
        if data.gaze_pitch < -self.thresholds['gaze_pitch_up']:
            alerts.append(AlertType.LOOKING_UP)
        
        if data.iris_data:
            iris = data.iris_data
            
            if min(iris.left_eye_ratio, iris.right_eye_ratio) < self.thresholds['ear_closed']:
                alerts.append(AlertType.EYES_CLOSED)
        
        if data.attention_score < self.thresholds['attention_alert']:
            alerts.append(AlertType.LOW_ATTENTION)
        
        return alerts
    
    def _calc_attention(self, data):
        score = 1.0
      
        if abs(data.gaze_yaw) > 10:  
            score -= (abs(data.gaze_yaw) - 10) / 180 * 0.5  # Pénalité forte
            self.looking_side_counter += 1
        else:
            self.looking_side_counter = 0
        
        if data.gaze_pitch > 10:
            score -= (data.gaze_pitch - 10) / 180 * 0.4
            self.looking_down_counter += 1
        else:
            self.looking_down_counter = 0
        
        if data.gaze_pitch < -10: 
            score -= (abs(data.gaze_pitch) - 10) / 180 * 0.4
            self.looking_up_counter += 1
        else:
            self.looking_up_counter = 0
        
        if self.looking_side_counter > self.thresholds['sustained_away_frames']:
            score -= 0.3  
        
        if self.looking_down_counter > self.thresholds['sustained_away_frames']:
            score -= 0.25
        
        if self.looking_up_counter > self.thresholds['sustained_away_frames']:
            score -= 0.25
        
   
        if data.iris_data:
            iris = data.iris_data
            
            # Yeux fermés
            avg_ear = (iris.left_eye_ratio + iris.right_eye_ratio) / 2
            if avg_ear < 0.18:
                score -= 0.6 
            elif avg_ear < 0.22:
                score -= 0.25
            
            if abs(iris.iris_yaw) > 8:  
                score -= (abs(iris.iris_yaw) - 8) / 50 * 0.35
            
            if abs(iris.iris_pitch) > 8:  
                score -= (abs(iris.iris_pitch) - 8) / 50 * 0.35
        
        return max(0.0, min(1.0, score))
    
    def process_frame(self, frame):
        if frame is None or frame.size == 0:
            return None, None, None
        
        faces, iris_list = self.mp_tracker.process(frame)
        num_faces = len(faces)
        
        if num_faces == 0:
            data = GazeData(
                gaze_pitch=0, gaze_yaw=0,
                iris_data=None,
                face_detected=False,
                alerts=[AlertType.NO_FACE],
                attention_score=0.0,
                timestamp=time.time()
            )
            self.alert_history.append(data)
            return data, [], []
        
        main_face = faces[0]
        main_iris = iris_list[0]
        
        x, y, w, h = self._get_face_bbox(main_face)
        x, y = max(0, x), max(0, y)
        face_roi = frame[y:y+h, x:x+w]
        
        if face_roi.size == 0:
            return None, faces, iris_list
        
        gaze_pitch, gaze_yaw = self._estimate_gaze(face_roi)
        
        self.gaze_history.append((gaze_pitch, gaze_yaw))
        if len(self.gaze_history) >= 2:
            gaze_pitch = np.mean([g[0] for g in self.gaze_history])
            gaze_yaw = np.mean([g[1] for g in self.gaze_history])
        
        self.iris_history.append((main_iris.iris_yaw, main_iris.iris_pitch))
        if len(self.iris_history) >= 2:
            main_iris.iris_yaw = np.mean([i[0] for i in self.iris_history])
            main_iris.iris_pitch = np.mean([i[1] for i in self.iris_history])
        
        data = GazeData(
            gaze_pitch=gaze_pitch,
            gaze_yaw=gaze_yaw,
            iris_data=main_iris,
            face_detected=True,
            alerts=[],
            attention_score=0.0,
            timestamp=time.time()
        )
        
        data.attention_score = self._calc_attention(data)
        data.alerts = self._detect_alerts(data, num_faces)
        
        
        self.alert_history.append(data)
        self.total_frames += 1
        for alert in data.alerts:
            self.alert_count[alert] += 1
        
        return data, faces, iris_list
    
    def draw(self, frame, data, faces, iris_list):
        out = frame.copy()
        h, w = out.shape[:2]
        
        if data is None:
            cv2.putText(out, "NO DATA", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            return out
        
 
        if faces and iris_list:
            face = faces[0]
            iris = iris_list[0]
            
           
            jaw_indices = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
            for idx in jaw_indices[::3]:  # 1 point sur 3 pour performance
                if idx < len(face):
                    cv2.circle(out, face[idx], 2, (100, 200, 100), -1)
            
            for idx in self.mp_tracker.LEFT_EYE + self.mp_tracker.RIGHT_EYE:
                if idx < len(face):
                    cv2.circle(out, face[idx], 2, (0, 255, 255), -1)
            
            left_eyebrow = [70, 63, 105, 66, 107]
            right_eyebrow = [336, 296, 334, 293, 300]
            for idx in left_eyebrow + right_eyebrow:
                if idx < len(face):
                    cv2.circle(out, face[idx], 2, (150, 150, 255), -1)
            
            nose_indices = [1, 2, 98, 327]
            for idx in nose_indices:
                if idx < len(face):
                    cv2.circle(out, face[idx], 3, (255, 200, 100), -1)
            
            mouth_indices = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
            for idx in mouth_indices[::2]:  # 1 point sur 2
                if idx < len(face):
                    cv2.circle(out, face[idx], 2, (200, 100, 200), -1)
            
            if iris.left_iris_center:
                cv2.circle(out, iris.left_iris_center, 12, (255, 0, 255), 2)
                cv2.circle(out, iris.left_iris_center, 3, (0, 255, 255), -1)
            
            if iris.right_iris_center:
                cv2.circle(out, iris.right_iris_center, 12, (255, 0, 255), 2)
                cv2.circle(out, iris.right_iris_center, 3, (0, 255, 255), -1)
            
            x, y, w_f, h_f = self._get_face_bbox(face)
            cv2.rectangle(out, (x, y), (x+w_f, y+h_f), (0, 255, 0), 2)
    
        if data.attention_score >= self.thresholds['attention_alert']:
            color = (0, 255, 0)
            status = "✓ CONCENTRE"
        else:
            color = (0, 0, 255)
            status = "⚠ ATTENTION FAIBLE"
        
        if AlertType.EYES_CLOSED in data.alerts:
            color = (0, 0, 255)
            status = "⚠ YEUX FERMES"
        
        cv2.rectangle(out, (0, 0), (w, 100), color, -1)
        cv2.putText(out, status, (15, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 3)
        cv2.putText(out, f"Score: {data.attention_score:.0%}", (15, 85), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        y = 130
        
        cv2.putText(out, "REGARD (L2CS)", (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(out, f"Yaw:   {data.gaze_yaw:+.1f}deg", (10, y+30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        cv2.putText(out, f"Pitch: {data.gaze_pitch:+.1f}deg", (10, y+55), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        y_iris = y + 95
        if data.iris_data:
            iris = data.iris_data
            ear_color = (0, 255, 0) if min(iris.left_eye_ratio, iris.right_eye_ratio) > 0.18 else (0, 0, 255)
            
            cv2.putText(out, "IRIS (MediaPipe)", (10, y_iris), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            cv2.putText(out, f"EAR L/R: {iris.left_eye_ratio:.2f} / {iris.right_eye_ratio:.2f}", 
                       (10, y_iris+30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, ear_color, 2)
            cv2.putText(out, f"Yaw:   {iris.iris_yaw:+.1f}deg", (10, y_iris+55), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.putText(out, f"Pitch: {iris.iris_pitch:+.1f}deg", (10, y_iris+80), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        if faces:
            nose = faces[0][1]
            cx, cy = nose
            
            gaze_len = 200
            gx = int(cx + gaze_len * np.sin(np.radians(data.gaze_yaw)))
            gy = int(cy - gaze_len * np.sin(np.radians(data.gaze_pitch)))
            
            cv2.line(out, (cx, cy), (gx, gy), (180, 0, 180), 2, cv2.LINE_AA)
            
            cv2.arrowedLine(out, (cx, cy), (gx, gy), (255, 0, 255), 6, tipLength=0.2)
            
            cv2.circle(out, (gx, gy), 15, (255, 0, 255), 2)
            cv2.circle(out, (gx, gy), 3, (255, 255, 0), -1)
            cv2.putText(out, "FOCUS", (gx+20, gy), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2)
            
            if data.iris_data:
                iris_len = 120
                ix = int(cx + iris_len * np.sin(np.radians(data.iris_data.iris_yaw)))
                iy = int(cy - iris_len * np.sin(np.radians(data.iris_data.iris_pitch)))
                
                cv2.line(out, (cx, cy), (ix, iy), (180, 180, 0), 2, cv2.LINE_AA)
                cv2.arrowedLine(out, (cx, cy), (ix, iy), (255, 255, 0), 4, tipLength=0.25)
                
                cv2.circle(out, (ix, iy), 10, (255, 255, 0), 2)
                cv2.putText(out, "IRIS", (ix+15, iy), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
            cv2.circle(out, (cx, cy), 8, (255, 255, 255), -1)
            cv2.circle(out, (cx, cy), 10, (0, 0, 0), 2)
            cv2.line(out, (cx-15, cy), (cx+15, cy), (0, 0, 0), 2)
            cv2.line(out, (cx, cy-15), (cx, cy+15), (0, 0, 0), 2)
            
            radar_x = w - 150
            radar_y = 140
            radar_size = 70
            
            cv2.circle(out, (radar_x, radar_y), radar_size, (50, 50, 50), -1)
            cv2.circle(out, (radar_x, radar_y), radar_size, (150, 150, 150), 3)
            
            cv2.circle(out, (radar_x, radar_y), radar_size//3, (80, 80, 80), 1)
            cv2.circle(out, (radar_x, radar_y), 2*radar_size//3, (80, 80, 80), 1)
            
            cv2.line(out, (radar_x - radar_size, radar_y), (radar_x + radar_size, radar_y), (100, 100, 100), 2)
            cv2.line(out, (radar_x, radar_y - radar_size), (radar_x, radar_y + radar_size), (100, 100, 100), 2)
            
            radar_gaze_x = radar_x + int(data.gaze_yaw / 90 * radar_size * 0.9)
            radar_gaze_y = radar_y - int(data.gaze_pitch / 90 * radar_size * 0.9)
            
            recent_gazes = list(self.gaze_history)
            for i, (p, y) in enumerate(recent_gazes):
                alpha = (i + 1) / len(recent_gazes)
                rx = radar_x + int(y / 90 * radar_size * 0.9)
                ry = radar_y - int(p / 90 * radar_size * 0.9)
                size = int(3 + alpha * 5)
                cv2.circle(out, (rx, ry), size, (200, 0, 200), -1)
            
            cv2.circle(out, (radar_gaze_x, radar_gaze_y), 12, (255, 0, 255), -1)
            cv2.circle(out, (radar_gaze_x, radar_gaze_y), 14, (255, 255, 255), 2)
            cv2.line(out, (radar_x, radar_y), (radar_gaze_x, radar_gaze_y), (255, 0, 255), 2)
            
            if data.iris_data:
                radar_iris_x = radar_x + int(data.iris_data.iris_yaw / 40 * radar_size * 0.9)
                radar_iris_y = radar_y - int(data.iris_data.iris_pitch / 40 * radar_size * 0.9)
                cv2.circle(out, (radar_iris_x, radar_iris_y), 8, (255, 255, 0), -1)
                cv2.circle(out, (radar_iris_x, radar_iris_y), 10, (255, 255, 255), 2)
            
            cv2.putText(out, "RADAR REGARD", (radar_x - 50, radar_y - radar_size - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.putText(out, "G", (radar_x - radar_size - 20, radar_y + 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
            cv2.putText(out, "D", (radar_x + radar_size + 10, radar_y + 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
            cv2.putText(out, "H", (radar_x - 5, radar_y - radar_size - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
            cv2.putText(out, "B", (radar_x - 5, radar_y + radar_size + 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
            

            heatmap_x = 10
            heatmap_y = int(y_iris + 120)
            heatmap_w = 300
            heatmap_h = 15
            
            cv2.rectangle(out, (heatmap_x, heatmap_y), (heatmap_x + heatmap_w, heatmap_y + heatmap_h), 
                         (50, 50, 50), -1)
            
            fill_w = int(data.attention_score * heatmap_w)
            
            if data.attention_score >= 0.75:
                color = (0, 255, 0)
            elif data.attention_score >= 0.5:
                color = (0, 200, 200)
            else:
                color = (0, 0, 255)
            
            cv2.rectangle(out, (heatmap_x, heatmap_y), (heatmap_x + fill_w, heatmap_y + heatmap_h), 
                         color, -1)
            
            marker_x = heatmap_x + int(0.75 * heatmap_w)
            cv2.line(out, (marker_x, heatmap_y), (marker_x, heatmap_y + heatmap_h), (255, 255, 0), 2)
            
            cv2.putText(out, f"CONCENTRATION: {data.attention_score:.0%}", 
                       (heatmap_x, heatmap_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.putText(out, "0%", (heatmap_x, heatmap_y + heatmap_h + 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (150, 150, 150), 1)
            cv2.putText(out, "75%", (marker_x - 15, heatmap_y + heatmap_h + 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 0), 1)
            cv2.putText(out, "100%", (heatmap_x + heatmap_w - 30, heatmap_y + heatmap_h + 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (150, 150, 150), 1)
        
        if data.alerts:
            ay = h - 100
            cv2.rectangle(out, (0, ay-10), (w, h), (0, 0, 0), -1)
            cv2.putText(out, "⚠ ALERTES:", (10, ay+15), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            for i, alert in enumerate(data.alerts[:4]):
                cv2.putText(out, f"• {alert.value}", (15, ay+45+i*18), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        return out
    
    def get_stats(self):
        if self.total_frames == 0:
            return {'total_frames': 0, 'avg_attention': 0.0}
        
        scores = [d.attention_score for d in self.alert_history if d.face_detected]
        avg = np.mean(scores) if scores else 0.0
        
        return {
            'total_frames': self.total_frames,
            'avg_attention': float(avg),
            'alerts': {a.value: c for a, c in self.alert_count.items() if c > 0}
        }
    
    def reset(self):
        self.total_frames = 0
        self.alert_count = {a: 0 for a in AlertType}
        self.alert_history.clear()
        self.gaze_history.clear()
        self.iris_history.clear()
        self.away_counter = 0
        self.looking_side_counter = 0
        self.looking_down_counter = 0
        self.looking_up_counter = 0

