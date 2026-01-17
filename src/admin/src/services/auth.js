import apiClient from './api';

export const authService = {
  login: async (email, password) => {
    const response = await apiClient.post('/auth/login', { email, password });
    // API interceptor already returns response.data, so response is the data object
    const { access_token, refresh_token, user } = response;
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
    return { user, access_token, refresh_token };
  },

  logout: async () => {
    await apiClient.post('/auth/logout');
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },

  getCurrentUser: async () => {
    const response = await apiClient.get('/auth/me');
    // API interceptor already returns response.data
    return response;
  },

  refreshToken: async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    const response = await apiClient.post('/auth/refresh', {
      refresh_token: refreshToken,
    });
    // API interceptor already returns response.data
    const { access_token } = response;
    localStorage.setItem('access_token', access_token);
    return access_token;
  },

  getRoles: async () => {
    const response = await apiClient.get('/auth/roles');
    // API interceptor already returns response.data
    return response;
  },
};
