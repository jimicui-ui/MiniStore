import apiClient from './api';

export const productService = {
  list: async (params) => apiClient.get('/products', { params }),
  get: async (id, language) => {
    const res = await apiClient.get(`/products/${id}`, language ? { params: { language } } : {});
    return res?.data ?? res;
  },
  getOptions: async (productId, language) => {
    const res = await apiClient.get(`/products/${productId}/options`, language ? { params: { language } } : {});
    return Array.isArray(res) ? res : res?.data ?? [];
  },
};
