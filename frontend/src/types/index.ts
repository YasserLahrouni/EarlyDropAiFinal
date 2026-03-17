// Matches backend schemas
export type RiskLevel = 0 | 1 | 2;
export type UserRole = "admin" | "enseignant" | "etudiant";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: number;
}

export interface Student {
  id: number;
  user_id?: number;
  numero_etudiant: string;
  nom: string;
  prenom: string;
  filiere: string;
  promotion: string;
  created_at: string;
}


export interface DonneesAcademiques {
  id: number;
  etudiant_id: number;
  nombre_absences: number;
  notes_controles: number;
  notes_examens: number | null;
  retards: number;
  participation_cours: number;
  temps_etude_estime: number;
}

export interface Prediction {
  id: number;
  etudiant_id: number;
  date_prediction: string;
  niveau_risque: RiskLevel;
  probabilite_stable?: number;
  probabilite_warning?: number;
  probabilite_critical?: number;
  facteurs_importants?: Record<string, number>;
}

export interface StudentWithRisk extends Etudiant {
  derniere_prediction?: Prediction;
  donnees_academiques?: DonneesAcademiques;
}

export interface DashboardStats {
  total_etudiants: number;
  stable: number;
  warning: number;
  critical: number;
}

export const RISK_LABELS: Record<RiskLevel, string> = {
  0: "Stable",
  1: "Warning",
  2: "Critical",
};

export const FILIERES = ["Informatique", "Informatique AI", "Informatique Cybersecurity"] as const;
