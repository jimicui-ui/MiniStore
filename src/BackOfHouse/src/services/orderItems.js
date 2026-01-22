import apiClient from './api';

export const orderItemService = {
  // Update item status
  updateItemStatus: async (itemId, status) => {
    const response = await apiClient.put(`/order-items/${itemId}/status`, { status });
    return response.data || response;
  },

  // Get order items
  getOrderItems: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/items`);
    return response.data || response;
  },
};
