

import cv2
import numpy as np
from typing import Dict, Optional
from enum import Enum


try:
    from .gaze_tracking import GazeTrackingService, GazeData, AlertType
except ImportError:
    print("⚠️ Importer gaze_tracking.py dans app/services/")
    class AlertType(Enum):
        LOOKING_AWAY = "regard_detourne"
        NO_FACE = "visage_absent"
        MULTIPLE_FACES = "plusieurs_visages"
        LOOKING_DOWN = "regarde_en_bas"
        LOOKING_SIDE = "regarde_sur_le_cote"
        LOOKING_UP = "regarde_en_haut"
        EYES_CLOSED = "yeux_fermes"
        LOW_ATTENTION = "attention_faible"
    
    class GazeData:
        def __init__(self):
            self.gaze_pitch = 0.0
            self.gaze_yaw = 0.0
            self.attention_score = 1.0
            self.alerts = []
            self.face_detected = True
    
    class GazeTrackingService:
        def process_frame(self, frame):
            return GazeData(), [], []


_gaze_service = None


def get_gaze_service() -> GazeTrackingService:
    global _gaze_service
    if _gaze_service is None:
        print("🔄 Initialisation GazeTrackingService...")
        _gaze_service = GazeTrackingService()
        print("✅ GazeTrackingService prêt")
    return _gaze_service


def map_alert_to_log_type(alert: AlertType) -> str:
    mapping = {
        AlertType.LOOKING_AWAY: 'gaze_off_screen',
        AlertType.NO_FACE: 'no_face_detected',
        AlertType.MULTIPLE_FACES: 'multiple_faces',
        AlertType.LOOKING_DOWN: 'looking_down',
        AlertType.LOOKING_SIDE: 'looking_side',
        AlertType.LOOKING_UP: 'looking_up',
        AlertType.EYES_CLOSED: 'eyes_closed',
        AlertType.LOW_ATTENTION: 'attention_faible'
    }
    return mapping.get(alert, alert.value)


def format_alert_message(alert: AlertType, gaze_data: GazeData) -> str:
    if alert == AlertType.LOOKING_SIDE:
        return f"Regarde sur le côté (yaw={gaze_data.gaze_yaw:.1f}°)"
    elif alert == AlertType.LOOKING_DOWN:
        return f"Regarde en bas (pitch={gaze_data.gaze_pitch:.1f}°)"
    elif alert == AlertType.LOOKING_UP:
        return f"Regarde en haut (pitch={gaze_data.gaze_pitch:.1f}°)"
    elif alert == AlertType.EYES_CLOSED:
        return "Yeux fermés détectés"
    elif alert == AlertType.LOW_ATTENTION:
        return f"Attention faible ({gaze_data.attention_score:.0%})"
    elif alert == AlertType.MULTIPLE_FACES:
        return "Plusieurs personnes détectées"
    elif alert == AlertType.NO_FACE:
        return "Visage absent"
    else:
        return alert.value