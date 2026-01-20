import apiClient from './api';

export const categoryService = {
  list: async (params) => {
    const res = await apiClient.get('/categories', { params });
    return res?.data ?? res;
  },
};
