export interface LoginRequest {
  matricule: string;
  password: string;
}

export interface LoginStep1Response {
  success: boolean;
  partial_token?: string;
  user_id?: number;
  name?: string;
  matricule?: string;
  face_enrolled?: boolean;
  message: string;
}

export interface FaceVerifyResponse {
  success: boolean;
  access_token?: string;
  refresh_token?: string;
  token_type?: string;
  user?: User;
  confidence?: number;
  message: string;
}

// ✅ AJOUT : is_verified pour la validation manuelle admin
export interface User {
  id: number;
  name: string;
  matricule: string;
  role: "STUDENT" | "ADMIN";
  face_enrolled: boolean;
  is_verified: boolean; // NOUVEAU : validation admin requise
  created_at: string;
}

export interface CurrentUserResponse {
  id: number;
  name: string;
  matricule: string;
  role: string;
  face_enrolled: boolean;
  is_verified: boolean; // NOUVEAU
  created_at: string;
}
