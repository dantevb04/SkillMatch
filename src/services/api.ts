const DEFAULT_API_BASE_URL = import.meta.env.DEV
  ? "http://127.0.0.1:8000/api"
  : "https://skillmatch-backend.vercel.app/api";

const API_BASE_URL = (import.meta.env.PUBLIC_API_BASE_URL || DEFAULT_API_BASE_URL).replace(
  /\/+$/,
  "",
);

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface UserSession {
  id: string;
  email: string;
  role: "candidate" | "recruiter";
}

export interface NotificationItem {
  id: string;
  event_type: "application_received" | "application_status" | "application_withdrawn";
  title: string;
  message: string;
  link: string;
  is_read: boolean;
  created_at: string;
}

export interface AIChatMessage {
  role: "user" | "assistant";
  content: string;
}

function isTokenExpired(token: string): boolean {
  try {
    const parts = token.split(".");
    if (parts.length !== 3) return true;
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
    const payload = JSON.parse(atob(padded));
    if (typeof payload.exp !== "number") return false;
    return Date.now() >= payload.exp * 1000;
  } catch {
    return true;
  }
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  const access = localStorage.getItem("skillmatch-access-token");
  if (!access) return null;

  if (isTokenExpired(access)) {
    const refresh = localStorage.getItem("skillmatch-refresh-token");
    if (!refresh || isTokenExpired(refresh)) {
      clearAuthSession();
      return null;
    }
  }
  return access;
}

export function getUserSession(): UserSession | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem("skillmatch-user");
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function saveAuthSession(tokens: AuthTokens, user: UserSession, profile?: any) {
  localStorage.setItem("skillmatch-access-token", tokens.access);
  localStorage.setItem("skillmatch-refresh-token", tokens.refresh);
  localStorage.setItem("skillmatch-user", JSON.stringify(user));
  if (profile) {
    localStorage.setItem(
      "skillmatch-onboarding",
      JSON.stringify({
        fullName: profile.full_name,
        position: profile.position,
        academicDegree: profile.academic_degree,
        academicDegreeLabel: profile.academic_degree_label,
        location: profile.location,
        experience: profile.experience,
        jobInterest: profile.job_interest,
        remote: profile.remote,
        skills: profile.skills || [],
        preferredJobs: profile.preferred_jobs || [],
        preferredLocations: profile.preferred_locations || [],
        workPreferences: profile.work_preferences || [],
        completed: true,
      })
    );
  }
}

export function clearAuthSession() {
  if (typeof window === "undefined") return;
  localStorage.removeItem("skillmatch-access-token");
  localStorage.removeItem("skillmatch-refresh-token");
  localStorage.removeItem("skillmatch-user");
  localStorage.removeItem("skillmatch-onboarding");
}

export function extractApiError(err: any, fallback: string): string {
  if (!err) return fallback;
  if (typeof err === "string") return err;
  if (err instanceof Error && err.message) return err.message;
  if (typeof err.error === "string") return err.error;
  if (typeof err.detail === "string") return err.detail;
  if (typeof err.message === "string") return err.message;

  if (typeof err === "object") {
    for (const key of Object.keys(err)) {
      const value = err[key];
      if (Array.isArray(value) && value.length > 0 && typeof value[0] === "string") {
        return value[0];
      }
      if (typeof value === "string") {
        return value;
      }
    }
  }
  return fallback;
}

async function parseJsonSafe(response: Response): Promise<any> {
  try {
    return await response.json();
  } catch {
    return {};
  }
}

function getAuthHeaders(): Record<string, string> {
  const token = getAccessToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (token && !isTokenExpired(token)) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  return headers;
}

let inFlightRefresh: Promise<string | null> | null = null;
let cachedCatalogs: any = null;
let inFlightCatalogs: Promise<any> | null = null;

async function refreshAccessTokenAPI(): Promise<string | null> {
  if (typeof window === "undefined") return null;
  if (inFlightRefresh) return inFlightRefresh;

  const refresh = localStorage.getItem("skillmatch-refresh-token");
  if (!refresh || isTokenExpired(refresh)) {
    clearAuthSession();
    return null;
  }

  inFlightRefresh = (async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/refresh/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh }),
      });
      if (!response.ok) {
        clearAuthSession();
        return null;
      }
      const data = await parseJsonSafe(response);
      if (!data?.access) {
        clearAuthSession();
        return null;
      }
      localStorage.setItem("skillmatch-access-token", data.access);
      if (data.refresh) {
        localStorage.setItem("skillmatch-refresh-token", data.refresh);
      }
      return data.access;
    } catch {
      return null;
    } finally {
      inFlightRefresh = null;
    }
  })();

  return inFlightRefresh;
}

async function authorizedFetch(url: string, init: RequestInit = {}): Promise<Response> {
  const token = getAccessToken();
  let activeToken = token;

  if (activeToken && isTokenExpired(activeToken)) {
    activeToken = await refreshAccessTokenAPI();
  }

  const buildHeaders = (bearer: string | null): Record<string, string> => {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(init.headers as Record<string, string> | undefined),
    };
    if (bearer) {
      headers["Authorization"] = `Bearer ${bearer}`;
    } else {
      delete headers["Authorization"];
    }
    return headers;
  };

  let response = await fetch(url, { ...init, headers: buildHeaders(activeToken) });

  if (response.status === 401 && activeToken) {
    const renewed = await refreshAccessTokenAPI();
    if (renewed) {
      response = await fetch(url, { ...init, headers: buildHeaders(renewed) });
    } else {
      clearAuthSession();
    }
  }

  return response;
}

// ==========================================
// CATÁLOGOS OFICIALES
// ==========================================

export async function fetchCatalogsAPI() {
  if (cachedCatalogs) return cachedCatalogs;
  if (inFlightCatalogs) return inFlightCatalogs;

  inFlightCatalogs = (async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/catalogs/`, {
        method: "GET",
        headers: { "Content-Type": "application/json" },
      });
      if (!response.ok) {
        throw new Error("No se pudieron cargar los catálogos del servidor");
      }
      const data = await parseJsonSafe(response);
      cachedCatalogs = data;
      return data;
    } finally {
      inFlightCatalogs = null;
    }
  })();

  return inFlightCatalogs;
}

// ==========================================
// ENDPOINTS DE AUTENTICACIÓN
// ==========================================

export async function registerUserAPI(payload: any) {
  const response = await fetch(`${API_BASE_URL}/auth/register/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw data;
  }
  saveAuthSession(data.tokens, data.user, data.profile);
  return data;
}

export async function loginUserAPI(email: string, password: string) {
  const response = await fetch(`${API_BASE_URL}/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "Error al iniciar sesión"));
  }
  saveAuthSession(data.tokens, data.user, data.profile);
  return data;
}

// ==========================================
// ENDPOINTS DE PERFIL PROFESIONAL
// ==========================================

export async function fetchProfileAPI() {
  const response = await authorizedFetch(`${API_BASE_URL}/profile/`, {
    method: "GET",
  });
  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("Tu sesión ha expirado. Inicia sesión nuevamente.");
    }
    throw new Error("No se pudo obtener el perfil desde el servidor");
  }
  return await parseJsonSafe(response);
}

export async function updateProfileAPI(payload: any) {
  const response = await authorizedFetch(`${API_BASE_URL}/profile/`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw data;
  }
  const currentUser = getUserSession();
  const token = getAccessToken();
  const refresh = localStorage.getItem("skillmatch-refresh-token") || "";
  if (currentUser && token) {
    saveAuthSession({ access: token, refresh }, currentUser, data);
  }
  return data;
}

// ==========================================
// ENDPOINTS DE EMPLEOS, GUARDADOS Y POSTULACIONES
// ==========================================

export async function fetchJobsAPI(params?: {
  category?: string;
  q?: string;
  location?: string;
  modality?: string;
  job_type?: string;
  sort?: string;
}) {
  const url = new URL(`${API_BASE_URL}/jobs/`);
  if (params?.category) url.searchParams.append("category", params.category);
  if (params?.q) url.searchParams.append("q", params.q);
  if (params?.location) url.searchParams.append("location", params.location);
  if (params?.modality) url.searchParams.append("modality", params.modality);
  if (params?.job_type) url.searchParams.append("job_type", params.job_type);
  if (params?.sort) url.searchParams.append("sort", params.sort);

  let response = await authorizedFetch(url.toString(), {
    method: "GET",
  });

  if (response.status === 401) {
    clearAuthSession();
    response = await fetch(url.toString(), {
      method: "GET",
      headers: getAuthHeaders(),
    });
  }

  if (!response.ok) {
    throw new Error("Error al cargar las ofertas de empleo");
  }
  return await parseJsonSafe(response);
}

export async function fetchJobDetailAPI(jobId: string) {
  let response = await authorizedFetch(`${API_BASE_URL}/jobs/${jobId}/`, {
    method: "GET",
  });
  if (response.status === 401) {
    clearAuthSession();
    response = await fetch(`${API_BASE_URL}/jobs/${jobId}/`, {
      method: "GET",
      headers: getAuthHeaders(),
    });
  }
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo cargar la oferta laboral"));
  }
  return data;
}

export async function applyToJobAPI(jobId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/jobs/${jobId}/apply/`, {
    method: "POST",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    const error = new Error(extractApiError(data, "No se pudo completar la postulación")) as Error & {
      status?: number;
      alreadyApplied?: boolean;
      application?: any;
    };
    error.status = response.status;
    error.alreadyApplied = Boolean(data?.already_applied);
    error.application = data?.application;
    throw error;
  }
  return data;
}

export async function createJobAPI(jobData: any) {
  const response = await authorizedFetch(`${API_BASE_URL}/jobs/`, {
    method: "POST",
    body: JSON.stringify(jobData),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "Error al publicar la vacante"));
  }
  return data;
}

export async function fetchApplicationsAPI(statusFilter?: string) {
  const url = new URL(`${API_BASE_URL}/applications/`);
  if (statusFilter && statusFilter !== "all") {
    url.searchParams.append("status", statusFilter);
  }
  const response = await authorizedFetch(url.toString(), {
    method: "GET",
  });
  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("Tu sesión ha expirado. Inicia sesión nuevamente.");
    }
    throw new Error("Error al obtener postulaciones");
  }
  return await parseJsonSafe(response);
}

export async function updateApplicationStatusAPI(applicationId: string, status: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/applications/${applicationId}/status/`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo actualizar el estado de la postulación"));
  }
  return data;
}

export async function withdrawApplicationAPI(applicationId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/applications/${applicationId}/withdraw/`, {
    method: "POST",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo anular la postulación"));
  }
  return data;
}

export async function removeApplicationFromHistoryAPI(applicationId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/applications/${applicationId}/history/`, {
    method: "DELETE",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo eliminar la postulación del historial"));
  }
  return data;
}

export async function chatWithSkillMatchAIAPI(payload: {
  message: string;
  action?: "chat" | "recommendations" | "skills" | "resume" | "interview";
  history?: AIChatMessage[];
}) {
  const response = await authorizedFetch(`${API_BASE_URL}/ai/chat/`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    const error = new Error(extractApiError(data, "No se pudo obtener orientación con IA")) as Error & {
      status?: number;
    };
    error.status = response.status;
    throw error;
  }
  return data as { answer: string; provider: string; model: string; job_ids: string[] };
}

export async function saveJobAPI(jobId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/jobs/${jobId}/save/`, {
    method: "POST",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo guardar el empleo"));
  }
  return data;
}

export async function unsaveJobAPI(jobId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/jobs/${jobId}/save/`, {
    method: "DELETE",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo quitar el empleo guardado"));
  }
  return data;
}

export async function fetchSavedJobsAPI() {
  const response = await authorizedFetch(`${API_BASE_URL}/saved-jobs/`, {
    method: "GET",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("Tu sesión ha expirado. Inicia sesión nuevamente.");
    }
    throw new Error(extractApiError(data, "No se pudieron cargar los empleos guardados"));
  }
  return data;
}

export async function fetchNotificationsAPI(): Promise<{
  notifications: NotificationItem[];
  unread_count: number;
}> {
  const response = await authorizedFetch(`${API_BASE_URL}/notifications/`, {
    method: "GET",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudieron cargar las notificaciones"));
  }
  return data;
}

export async function markNotificationReadAPI(notificationId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/notifications/${notificationId}/`, {
    method: "PATCH",
    body: JSON.stringify({ is_read: true }),
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo marcar la notificación como leída"));
  }
  return data;
}

export async function deleteNotificationAPI(notificationId: string) {
  const response = await authorizedFetch(`${API_BASE_URL}/notifications/${notificationId}/`, {
    method: "DELETE",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudo eliminar la notificación"));
  }
  return data;
}

export async function deleteAllNotificationsAPI() {
  const response = await authorizedFetch(`${API_BASE_URL}/notifications/`, {
    method: "DELETE",
  });
  const data = await parseJsonSafe(response);
  if (!response.ok) {
    throw new Error(extractApiError(data, "No se pudieron eliminar las notificaciones"));
  }
  return data;
}
