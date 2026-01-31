export interface Evaluation {
  id: number;
  nom: string;
  date: string;
  duree: number;
  etat: "planifie" | "annule";
  students_count: number;
  sessions_count: number;
  created_at: string;
}

export interface EvaluationDetail extends Evaluation {
  students: Array<{
    id: number;
    nom: string;
    matricule: string;
  }>;
  sessions: Array<{
    id: number;
    user_id: number;
    debut: string;
    fin?: string;
    etat: string;
    score?: number;
  }>;
}

export interface EvaluationCreate {
  nom: string;
  date: string;
  duree: number;
  user_ids?: number[];
}

export interface EvaluationUpdate {
  nom?: string;
  date?: string;
  duree?: number;
  etat?: "planifie" | "annule";
}
