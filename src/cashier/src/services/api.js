import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1';

export const getApiBaseUrl = () => API_BASE_URL;

const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api/${API_VERSION}`,
  headers: { 'Content-Type': 'application/json' },
});

apiClient.interceptors.request.use(
  (config) => {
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

apiClient.interceptors.response.use(
  (res) => res.data,
  async (err) => {
    if (err.response?.status === 401 && !window.location.pathname.includes('/login')) {
      const isRefresh = (err.config?.url || '').includes('/auth/refresh');
      if (!isRefresh && (await tryRefresh())) {
        if (err.config) { err.config.headers.Authorization = `Bearer ${localStorage.getItem('access_token')}`; return apiClient.request(err.config); }
      }
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export default apiClient;
