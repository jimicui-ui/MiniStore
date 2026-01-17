import apiClient from './api';

export const userService = {
  listUsers: async (params) => {
    const response = await apiClient.get('/users', { params });
    return response;
  },

  getUser: async (userId) => {
    const response = await apiClient.get(`/users/${userId}`);
    return response.data;
  },

  createUser: async (userData) => {
    const response = await apiClient.post('/users', userData);
    return response.data;
  },

  updateUser: async (userId, userData) => {
    const response = await apiClient.put(`/users/${userId}`, userData);
    return response.data;
  },

  deleteUser: async (userId) => {
    await apiClient.delete(`/users/${userId}`);
  },

  getUserRoles: async (userId) => {
    const response = await apiClient.get(`/users/${userId}/roles`);
    return response.data;
  },

  assignUserRoles: async (userId, rolesData) => {
    const response = await apiClient.put(`/users/${userId}/roles`, rolesData);
    return response.data;
  },
};
