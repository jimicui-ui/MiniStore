import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1';

export const getApiBaseUrl = () => API_BASE_URL;

const SESSION_TIMEOUT_HOURS = (() => {
  const h = parseInt(import.meta.env.VITE_SESSION_TIMEOUT_HOURS, 10);
  return Number.isFinite(h) && h > 0 ? h : 24;
})();
const SESSION_TIMEOUT_MS = SESSION_TIMEOUT_HOURS * 60 * 60 * 1000;
const SESSION_ACTIVITY_KEY = 'session_last_activity';

/**
 * Check if session has timed out (idle window from VITE_SESSION_TIMEOUT_HOURS, default 24h). If expired: clear tokens, redirect to /login, return false.
 * Otherwise update last-activity and return true. Skips check for /auth/login.
 */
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
  timeout: 30000, // 30s – on timeout/network error redirect to login
});

apiClient.interceptors.request.use(
  (config) => {
    if (!checkAndUpdateSessionActivity({ requestUrl: config?.url })) {
      return Promise.reject(new Error('Session expired'));
    }
    const token = localStorage.getItem('access_token');
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  },
  (err) => Promise.reject(err)
);

async function tryRefresh() {
  const ref = localStorage.getItem('refresh_token');
  if (!ref) return false;
  try {
    const res = await axios.post(`${API_BASE_URL}/api/${API_VERSION}/auth/refresh`, { refresh_token: ref }, { headers: { 'Content-Type': 'application/json' } });
    const tok = res.data?.access_token;
    if (tok) { localStorage.setItem('access_token', tok); return true; }
  } catch (_) { /* ignore */ }
  return false;
}

function isTimeoutOrNetworkError(err) {
  const code = err?.code || '';
  const msg = String(err?.message || '').toLowerCase();
  return (
    code === 'ECONNABORTED' ||
    code === 'ERR_NETWORK' ||
    code === 'ETIMEDOUT' ||
    msg.includes('timeout') ||
    msg.includes('network error')
  );
}

apiClient.interceptors.response.use(
  (res) => res.data,
  async (err) => {
    // On timeout or network error: clear tokens and redirect to login
    if (isTimeoutOrNetworkError(err)) {
      clearAuthAndRedirect();
      return Promise.reject(err);
    }
    if (err.response?.status === 401 && !window.location.pathname.includes('/login')) {
      const isRefresh = (err.config?.url || '').includes('/auth/refresh');
      if (!isRefresh && (await tryRefresh())) {
        if (err.config) { err.config.headers.Authorization = `Bearer ${localStorage.getItem('access_token')}`; return apiClient.request(err.config); }
      }
      clearAuthAndRedirect();
    }
    return Promise.reject(err);
  }
);

export default apiClient;
