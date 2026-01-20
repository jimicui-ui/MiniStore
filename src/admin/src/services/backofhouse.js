import apiClient from './api';

export const backofhouseService = {
  listBackOfHouse: async (params) => {
    const response = await apiClient.get('/backofhouse/items', { params });
    return Array.isArray(response) ? response : [];
  },

  listBackOfHouseItems: async (params) => {
    const response = await apiClient.get('/backofhouse/items', { params });
    return Array.isArray(response) ? response : [];
  },

  getBackOfHouseItem: async (itemId) => {
    const response = await apiClient.get(`/backofhouse/items/${itemId}`);
    return response;
  },

  updateBackOfHouseItem: async (itemId, itemData) => {
    const response = await apiClient.put(`/backofhouse/items/${itemId}`, itemData);
    return response;
  },

  adjustBackOfHouse: async (itemId, adjustmentData) => {
    const response = await apiClient.post(`/backofhouse/items/${itemId}/adjust`, adjustmentData);
    return response;
  },

  listBackOfHouseMovements: async (params) => {
    const response = await apiClient.get('/backofhouse/movements', { params });
    return response;
  },

  getProductStock: async (productId, storeId) => {
    const response = await apiClient.get(`/backofhouse/products/${productId}/stock`, {
      params: { store_id: storeId },
    });
    return response;
  },
};
