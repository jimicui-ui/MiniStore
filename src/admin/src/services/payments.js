import apiClient from './api';

export const paymentService = {
  getPaymentHistory: async (params) => {
    const response = await apiClient.get('/payments', { params });
    // API interceptor already returns response.data, so response is the data object
    // Backend returns paginated response with {data: [...], pagination: {...}}
    return response || { data: [] };
  },

  getOrderPayments: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/payments`);
    // API interceptor already returns response.data
    return Array.isArray(response) ? response : (response?.data || []);
  },

  getPayment: async (paymentId) => {
    const response = await apiClient.get(`/payments/${paymentId}`);
    // API interceptor already returns response.data
    return response?.data || response;
  },

  updatePayment: async (paymentId, paymentData) => {
    const response = await apiClient.put(`/payments/${paymentId}`, paymentData);
    // API interceptor already returns response.data
    return response?.data || response;
  },

  refundPayment: async (paymentId, refundData) => {
    const response = await apiClient.post(`/payments/${paymentId}/refund`, refundData);
    // API interceptor already returns response.data
    return response?.data || response;
  },

  processRefund: async (paymentId, refundData) => {
    // Alias for refundPayment
    return paymentService.refundPayment(paymentId, refundData);
  },

  voidPayment: async (paymentId, voidData) => {
    const response = await apiClient.post(`/payments/${paymentId}/void`, voidData || {});
    // API interceptor already returns response.data
    return response?.data || response;
  },
};
