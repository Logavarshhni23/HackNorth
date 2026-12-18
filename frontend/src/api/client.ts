import type {
  AnalyticsOverview,
  Department,
  PetitionCitizenTrack,
  PetitionDetail,
  PetitionListResponse,
  PetitionStatus,
  Urgency,
  User,
} from '../types';

const TOKEN_KEY = 'civic_triage_token';
const USER_KEY = 'civic_triage_user';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function getStoredUser(): User | null {
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as User;
  } catch {
    return null;
  }
}

export function saveAuth(token: string, user: User): void {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearAuth(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === 'string') {
        message = body.detail;
      } else if (Array.isArray(body.detail) && body.detail[0]?.msg) {
        message = body.detail[0].msg;
      }
    } catch {
      // ignore json parse failure
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export const api = {
  health: () => apiFetch<{ status: string; ml_model_mode: string; database: string }>('/api/health'),

  login: (email: string, password: string) =>
    apiFetch<{ access_token: string; user: User }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  register: (email: string, full_name: string, password: string) =>
    apiFetch<{ access_token: string; user: User }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, full_name, password }),
    }),

  submitPetition: (payload: {
    text: string;
    language_hint?: string | null;
    location: string;
    citizen_name?: string;
    citizen_contact?: string;
  }) =>
    apiFetch<PetitionCitizenTrack>('/api/petitions', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  trackPetition: (petitionId: string) =>
    apiFetch<PetitionCitizenTrack>(`/api/petitions/${encodeURIComponent(petitionId.trim())}`),

  listPetitions: (params: {
    department?: string;
    urgency?: string;
    status?: string;
    needs_review?: boolean | null;
    search?: string;
    page?: number;
    page_size?: number;
  }) => {
    const qs = new URLSearchParams();
    if (params.department && params.department !== 'All') qs.set('department', params.department);
    if (params.urgency && params.urgency !== 'All') qs.set('urgency', params.urgency);
    if (params.status && params.status !== 'All') qs.set('status', params.status);
    if (params.needs_review === true) qs.set('needs_review', 'true');
    if (params.search) qs.set('search', params.search);
    qs.set('page', String(params.page ?? 1));
    qs.set('page_size', String(params.page_size ?? 12));
    return apiFetch<PetitionListResponse>(`/api/petitions?${qs.toString()}`);
  },

  getPetitionDetail: (petitionId: string) =>
    apiFetch<PetitionDetail>(`/api/petitions/${encodeURIComponent(petitionId)}/detail`),

  updateTriage: (
    petitionId: string,
    payload: {
      assigned_department?: Department;
      final_urgency?: Urgency;
      assigned_officer?: string;
      mark_reviewed?: boolean;
      note?: string;
    }
  ) =>
    apiFetch<PetitionDetail>(`/api/petitions/${encodeURIComponent(petitionId)}/triage`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  updateStatus: (petitionId: string, status: PetitionStatus, note?: string) =>
    apiFetch<PetitionDetail>(`/api/petitions/${encodeURIComponent(petitionId)}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status, note }),
    }),

  getAnalytics: () => apiFetch<AnalyticsOverview>('/api/analytics/overview'),
};
