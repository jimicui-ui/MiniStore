import apiClient from './api';

export const inventoryService = {
  listInventory: async (params) => {
    const response = await apiClient.get('/inventory/items', { params });
    // Backend returns List[InventoryItemResponse] directly (not wrapped)
    // API interceptor returns response.data, but if backend returns array directly,
    // response.data is the array itself
    return Array.isArray(response) ? response : [];
  },
  
  listInventoryItems: async (params) => {
    const response = await apiClient.get('/inventory/items', { params });
    // Backend returns List[InventoryItemResponse] directly (not wrapped)
    return Array.isArray(response) ? response : [];
  },

  getInventoryItem: async (itemId) => {
    const response = await apiClient.get(`/inventory/items/${itemId}`);
    return response.data;
  },

  updateInventoryItem: async (itemId, itemData) => {
    const response = await apiClient.put(`/inventory/items/${itemId}`, itemData);
    return response.data;
  },

  adjustInventory: async (itemId, adjustmentData) => {
    const response = await apiClient.post(`/inventory/items/${itemId}/adjust`, adjustmentData);
    return response.data;
  },

  listInventoryMovements: async (params) => {
    const response = await apiClient.get('/inventory/movements', { params });
    return response;
  },

  getProductInventory: async (productId) => {
    const response = await apiClient.get(`/products/${productId}/inventory`);
    return response.data;
  },
};
