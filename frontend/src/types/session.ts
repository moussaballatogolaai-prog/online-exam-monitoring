export interface Session {
  id: number;
  user_id: number;
  evaluation_id: number;
  debut: string;
  fin?: string;
  etat: "active" | "terminee" | "interrompue";
  score?: number;
}

export interface SessionDetail {
  id: number;
  user: {
    id: number;
    nom: string;
    matricule: string;
  };
  evaluation: {
    id: number;
    nom: string;
  };
  debut: string;
  fin?: string;
  etat: string;
  logs: Array<{
    id: number;
    type: string;
    message: string;
    date: string;
  }>;
  score?: {
    score_final: number;
    score_attention: number;
    nb_fraudes_detectees: number;
    nb_alertes_regard: number;
    nb_alertes_yeux_fermes: number;
    nb_alertes_multiple_faces: number;
    nb_alertes_absence: number;
  };
}

export interface SessionStart {
  evaluation_id: number;
}

export interface FrameAnalysisResult {
  success: boolean;
  attention_score: number;
  alerts: string[];
  gaze_pitch: number;
  gaze_yaw: number;
  face_verification?: {
    verified: boolean;
    confidence: number;
  };
  critical_alert?: boolean;
  alert_message?: string;
  session_stats: {
    total_frames: number;
    nb_alertes: number;
    score_attention: number;
  };
}
