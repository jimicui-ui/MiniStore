import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1';

const SESSION_TIMEOUT_HOURS = (() => {
  const h = parseInt(import.meta.env.VITE_SESSION_TIMEOUT_HOURS, 10);
  return Number.isFinite(h) && h > 0 ? h : 24;
})();
const SESSION_TIMEOUT_MS = SESSION_TIMEOUT_HOURS * 60 * 60 * 1000;
const SESSION_ACTIVITY_KEY = 'session_last_activity';

/** Check if session has timed out (idle window from VITE_SESSION_TIMEOUT_HOURS, default 24h). If expired: clear tokens, redirect to /login, return false. */
export function checkAndUpdateSessionActivity(opts = {}) {
  const url = opts?.requestUrl;
  if (typeof url === 'string' && url.includes('/auth/login')) return true;
  const stored = sessionStorage.getItem(SESSION_ACTIVITY_KEY);
  const lastActivity = stored ? parseInt(stored, 10) : Date.now();
  if (Date.now() - lastActivity >= SESSION_TIMEOUT_MS) {
    clearAuthAndRedirect();
    return false;
  }
  sessionStorage.setItem(SESSION_ACTIVITY_KEY, String(Date.now()));
  return true;
}

function clearAuthAndRedirect() {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  sessionStorage.removeItem(SESSION_ACTIVITY_KEY);
  if (!window.location.pathname.includes('/login')) window.location.href = '/login';
}

const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api/${API_VERSION}`,
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor - session activity + auth token
apiClient.interceptors.request.use(
  (config) => {
    if (!checkAndUpdateSessionActivity({ requestUrl: config?.url })) {
      return Promise.reject(new Error('Session expired'));
    }
    const token = localStorage.getItem('access_token');
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  },
  (error) => Promise.reject(error)
);

async function tryRefresh() {
  const ref = localStorage.getItem('refresh_token');
  if (!ref) return false;
  try {
    const res = await axios.post(
      `${API_BASE_URL}/api/${API_VERSION}/auth/refresh`,
      { refresh_token: ref },
      { headers: { 'Content-Type': 'application/json' } }
    );
    const tok = res.data?.access_token;
    if (tok) {
      localStorage.setItem('access_token', tok);
      return true;
    }
  } catch (_) {
    // ignore
  }
  return false;
}

// Response interceptor - on 401 try refresh once, then redirect to login
apiClient.interceptors.response.use(
  (response) => response.data,
  async (error) => {
    if (error.response?.status === 401 && !window.location.pathname.includes('/login')) {
      const isRefresh = (error.config?.url || '').includes('/auth/refresh');
      if (!isRefresh && (await tryRefresh())) {
        if (error.config) {
          error.config.headers.Authorization = `Bearer ${localStorage.getItem('access_token')}`;
          return apiClient.request(error.config);
        }
      }
      clearAuthAndRedirect();
    }
    return Promise.reject(error);
  }
);

export default apiClient;
