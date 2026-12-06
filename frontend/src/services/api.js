/**
 * Centralized API client for PlacementPrep AI frontend.
 * Handles token storage, refresh, and typed service calls.
 */

const API_BASE = '/api/v1';

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('placementprep_token');
  const headers = { ...options.headers };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  if (options.body && !(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    // Attempt refresh token exchange
    const refreshToken = localStorage.getItem('placementprep_refresh_token');
    if (refreshToken) {
      try {
        const refreshRes = await fetch(`${API_BASE}/auth/refresh`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (refreshRes.ok) {
          const refreshData = await refreshRes.json();
          localStorage.setItem('placementprep_token', refreshData.access_token);
          headers['Authorization'] = `Bearer ${refreshData.access_token}`;
          const retryResponse = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers,
          });
          if (retryResponse.ok) {
            const ct = retryResponse.headers.get('content-type');
            return ct && ct.includes('application/json') ? retryResponse.json() : retryResponse;
          }
        }
      } catch (_) { /* fall through */ }
    }
    // Clear auth and throw
    localStorage.removeItem('placementprep_token');
    localStorage.removeItem('placementprep_refresh_token');
    window.location.href = '/login';
    throw new Error('Session expired. Please log in again.');
  }

  if (!response.ok) {
    let errorDetail = `Request failed (${response.status})`;
    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorDetail;
    } catch {
      errorDetail = response.statusText || errorDetail;
    }
    throw new Error(errorDetail);
  }

  const contentType = response.headers.get('content-type');
  if (contentType && contentType.includes('application/json')) {
    return response.json();
  }
  return response;
}

// ─── Auth ──────────────────────────────────────────────────────────────────

export const authAPI = {
  register: (data) =>
    apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  login: (email, password) =>
    apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  refresh: (refreshToken) =>
    apiRequest('/auth/refresh', {
      method: 'POST',
      body: JSON.stringify({ refresh_token: refreshToken }),
    }),

  me: () => apiRequest('/auth/me'),
};

// ─── Users ─────────────────────────────────────────────────────────────────

export const usersAPI = {
  getProfile: () => apiRequest('/users/profile'),
  updateProfile: (data) =>
    apiRequest('/users/profile', {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  getDashboard: () => apiRequest('/users/dashboard'),
};

// ─── Documents ─────────────────────────────────────────────────────────────

export const documentsAPI = {
  uploadPersonal: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiRequest('/documents/upload', {
      method: 'POST',
      body: formData,
    });
  },

  listPersonal: () => apiRequest('/documents/'),

  deletePersonal: (docId) =>
    apiRequest(`/documents/${docId}`, { method: 'DELETE' }),

  listCommon: () => apiRequest('/documents/common'),
};

// ─── RAG / Chat ─────────────────────────────────────────────────────────────

export const ragAPI = {
  createSession: (title, sourceMode) =>
    apiRequest('/rag/sessions', {
      method: 'POST',
      body: JSON.stringify({ title, source_mode: sourceMode }),
    }),

  listSessions: () => apiRequest('/rag/sessions'),

  getMessages: (sessionId) => apiRequest(`/rag/sessions/${sessionId}/messages`),

  chat: (query, sessionId, sourceMode, topK = 4) =>
    apiRequest('/rag/chat', {
      method: 'POST',
      body: JSON.stringify({
        query,
        session_id: sessionId || undefined,
        source_mode: sourceMode,
        top_k: topK,
      }),
    }),
};
