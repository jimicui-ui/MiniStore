import apiClient from './api';

export const roleService = {
  listRoles: async (storeId) => {
    const response = await apiClient.get('/users/roles', {
      params: { store_id: parseInt(storeId) }
    });
    // API interceptor already returns response.data, so response is the data array
    return response || [];
  },

  createRole: async (roleData) => {
    const response = await apiClient.post('/roles', roleData);
    return response.data;
  },

  updateRole: async (roleId, roleData) => {
    const response = await apiClient.put(`/roles/${roleId}`, roleData);
    return response.data;
  },
};
