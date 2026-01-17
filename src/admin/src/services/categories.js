import apiClient from './api';

export const categoryService = {
  listCategories: async (params) => {
    const response = await apiClient.get('/categories', { params });
    return response;
  },

  getCategory: async (categoryId, language) => {
    const params = language ? { language } : {};
    const response = await apiClient.get(`/categories/${categoryId}`, { params });
    return response.data;
  },

  createCategory: async (categoryData) => {
    const response = await apiClient.post('/categories', categoryData);
    return response.data;
  },

  updateCategory: async (categoryId, categoryData) => {
    const response = await apiClient.put(`/categories/${categoryId}`, categoryData);
    return response.data;
  },

  deleteCategory: async (categoryId) => {
    await apiClient.delete(`/categories/${categoryId}`);
  },
};
