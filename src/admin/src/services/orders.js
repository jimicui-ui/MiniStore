import apiClient from './api';

export const orderService = {
  listOrders: async (params) => {
    const response = await apiClient.get('/orders', { params });
    return response;
  },

  getOrder: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}`);
    return response.data;
  },

  updateOrder: async (orderId, orderData) => {
    const response = await apiClient.put(`/orders/${orderId}`, orderData);
    return response.data;
  },

  cancelOrder: async (orderId) => {
    await apiClient.delete(`/orders/${orderId}`);
  },

  updateOrderStatus: async (orderId, status) => {
    const response = await apiClient.put(`/orders/${orderId}/status`, { status });
    return response.data;
  },

  getOrderStatusHistory: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/status`);
    return response.data;
  },

  getReceipt: async (orderId, options = {}) => {
    const { format = 'text', printer_width, language } = options;
    const params = { format };
    if (printer_width) params.printer_width = printer_width;
    if (language) params.language = language;
    
    const response = await apiClient.get(`/orders/${orderId}/receipt`, { params });
    return response;
  },
};
