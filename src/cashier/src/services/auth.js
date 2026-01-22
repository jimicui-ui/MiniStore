import apiClient from './api';

export const authService = {
  login: async (email, password) => {
    const res = await apiClient.post('/auth/login', { email, password });
    localStorage.setItem('access_token', res.access_token);
    localStorage.setItem('refresh_token', res.refresh_token);
    return { user: res.user, access_token: res.access_token, refresh_token: res.refresh_token };
  },

  logout: async () => {
    try { await apiClient.post('/auth/logout'); } catch (_) { /* ignore */ }
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    sessionStorage.removeItem('session_last_activity');
  },

  getCurrentUser: async () => apiClient.get('/auth/me'),
  getRoles: async () => apiClient.get('/auth/roles'),
};
