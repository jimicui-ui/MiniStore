import apiClient from './api';

export const productService = {
  listProducts: async (params) => {
    const response = await apiClient.get('/products', { params });
    return response;
  },

  getProduct: async (productId, language) => {
    const params = language ? { language } : {};
    const response = await apiClient.get(`/products/${productId}`, { params });
    return response.data;
  },

  createProduct: async (productData) => {
    const response = await apiClient.post('/products', productData);
    return response.data;
  },

  updateProduct: async (productId, productData) => {
    const response = await apiClient.put(`/products/${productId}`, productData);
    return response.data;
  },

  deleteProduct: async (productId) => {
    await apiClient.delete(`/products/${productId}`);
  },

  uploadProductImage: async (productId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post(
      `/products/${productId}/image`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  deleteProductImage: async (productId) => {
    await apiClient.delete(`/products/${productId}/image`);
  },
};
