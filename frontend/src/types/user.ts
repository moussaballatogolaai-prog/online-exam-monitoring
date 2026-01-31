export interface UserProfile {
  id: number;
  nom: string;
  matricule: string;
  role: "STUDENT" | "ADMIN";
  face_enrolled: boolean;
  created_at: string;
  statistics?: {
    sessions_count: number;
    avg_score: number;
    total_frauds: number;
  };
}

export interface UserCreate {
  nom: string;
  matricule: string;
  password: string;
  role: "STUDENT" | "ADMIN";
}

export interface UserUpdate {
  nom?: string;
  matricule?: string;
  password?: string;
  role?: "STUDENT" | "ADMIN";
}
