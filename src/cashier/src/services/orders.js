import apiClient from './api';

export const orderService = {
  create: async (body) => {
    const res = await apiClient.post('/orders', body);
    return res?.data ?? res;
  },

  list: async (params) => apiClient.get('/orders', { params }),

  updateOrderStatus: async (orderId, status) => {
    const res = await apiClient.put(`/orders/${orderId}/status`, { status });
    return res?.data ?? res;
  },

  updateItemStatus: async (orderId, itemId, status) => {
    const res = await apiClient.put(`/orders/${orderId}/items/${itemId}/status`, { status });
    return res?.data ?? res;
  },

  get: async (id) => {
    const res = await apiClient.get(`/orders/${id}`);
    return res?.data ?? res;
  },

  update: async (id, body) => {
    const res = await apiClient.put(`/orders/${id}`, body);
    return res?.data ?? res;
  },

  cancel: async (id) => apiClient.delete(`/orders/${id}`),

  addItems: async (orderId, items) => {
    const res = await apiClient.post(`/orders/${orderId}/items`, items);
    return res?.data ?? res;
  },

  removeItem: async (orderId, itemId) => {
    const res = await apiClient.delete(`/orders/${orderId}/items/${itemId}`);
    return res?.data ?? res;
  },

  updateOrderItem: async (itemId, body) => {
    const res = await apiClient.put(`/order-items/${itemId}`, body);
    return res?.data ?? res;
  },

  getStatusHistory: async (orderId) => apiClient.get(`/orders/${orderId}/status`),

  getPayments: async (orderId) => {
    const res = await apiClient.get(`/orders/${orderId}/payments`);
    return res?.data ?? res;
  },

  createPayment: async (orderId, body) => {
    const res = await apiClient.post(`/orders/${orderId}/payments`, body);
    return res?.data ?? res;
  },

  getReceipt: async (orderId, opts = {}) => {
    const { format = 'html', printer_width, language } = opts;
    const params = { format };
    if (printer_width) params.printer_width = printer_width;
    if (language) params.language = language;
    return apiClient.get(`/orders/${orderId}/receipt`, { params, responseType: format === 'text' ? 'text' : undefined });
  },
};
