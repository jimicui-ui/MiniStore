import apiClient from './api';

export const orderService = {
  // List orders for prep queue
  listPrepQueue: async (params) => {
    // apiClient interceptor returns res.data, so this is already the parsed JSON body
    const response = await apiClient.get('/orders', { params });
    return response; // This is { data: [...], pagination: {...} } or the response body
  },

  // Get order details
  getOrder: async (orderId, language) => {
    const params = language ? { language } : {};
    const response = await apiClient.get(`/orders/${orderId}`, { params });
    return response.data || response;
  },

  // Update order status
  updateOrderStatus: async (orderId, status) => {
    const response = await apiClient.put(`/orders/${orderId}/status`, { status });
    return response.data || response;
  },

  // Get order status history
  getStatusHistory: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/status`);
    return response.data || response;
  },

  // Search for order by order_number (optional future "Search order" feature)
  searchOrder: async (orderNumber, storeId) => {
    const params = { store_id: storeId, search: orderNumber, limit: 10 };
    const response = await apiClient.get('/orders', { params });
    return response; // { data: [...], pagination: {...} }
  },
};
