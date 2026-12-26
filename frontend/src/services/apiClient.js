/**
 * Base HTTP client prepared for integration with the Python FastAPI backend (Phase 3+).
 * Zero external AI APIs or fake analysis responses are implemented here.
 */

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, '') || 'http://localhost:8000';

export const API_ENDPOINTS = {
  health: '/api/health',
  auth: {
    register: '/api/auth/register',
    login: '/api/auth/login',
    me: '/api/auth/me',
    account: '/api/account',
  },
  profile: '/api/profile',
  resume: {
    base: '/api/resume',
    upload: '/api/resume/upload',
  },
  job: {
    analyze: '/api/job/analyze',
  },
  analysis: {
    match: '/api/analysis/match',
    gaps: (id) => `/api/analysis/${id}/gaps`,
  },
  roadmap: {
    resources: '/api/roadmap/resources',
    progress: '/api/roadmap/progress',
  },
  vela: {
    message: '/api/vela/message',
  },
  dashboard: {
    summary: '/api/dashboard/summary',
  },
};

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

export async function apiRequest(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  const headers = new Headers(options.headers);

  if (!headers.has('Content-Type') && options.body && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(url, { ...options, headers });

  if (!response.ok) {
    let errorMessage = `Request failed with status ${response.status}`;
    try {
      const payload = await response.json();
      errorMessage = payload.detail || payload.message || errorMessage;
    } catch {
      // Keep default status message if response is not JSON
    }
    throw new ApiError(errorMessage, response.status);
  }

  return response.json();
}
