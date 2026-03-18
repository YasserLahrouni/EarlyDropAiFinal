// API client connected to FastAPI backend
const API_BASE = "http://127.0.0.1:8000/api";

function getToken(): string | null {
  return localStorage.getItem("earlydrop_token");
}

export function setToken(token: string) {
  localStorage.setItem("earlydrop_token", token);
}

export function clearToken() {
  localStorage.removeItem("earlydrop_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Erreur réseau" }));
    throw new Error(error.detail || `Erreur ${res.status}`);
  }
  return res.json();
}

export const api = {
  // Auth
  login: (email: string, password: string) =>
    request("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (data: any) =>
    request("/auth/register", { method: "POST", body: JSON.stringify(data) }),
  getMe: () => request("/auth/me"),

  // Étudiants
  getEtudiants: () => request("/etudiants/"),
  getEtudiant: (id: number) => request(`/etudiants/${id}`),
  createEtudiant: (data: any) =>
    request("/etudiants/", { method: "POST", body: JSON.stringify(data) }),
  updateEtudiant: (id: number, data: any) =>
    request(`/etudiants/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteEtudiant: (id: number) =>
    request(`/etudiants/${id}`, { method: "DELETE" }),

  // Prédictions
  predict: (data: any) =>
    request("/predictions", { method: "POST", body: JSON.stringify(data) }),
  getLatestPrediction: (etudiantId: number) =>
    request(`/predictions/etudiant/${etudiantId}/latest`),
  getPredictionHistory: (etudiantId: number, skip = 0, limit = 10) =>
    request(`/predictions/etudiant/${etudiantId}/historique?skip=${skip}&limit=${limit}`),
};
