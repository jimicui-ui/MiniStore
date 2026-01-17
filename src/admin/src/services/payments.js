import apiClient from './api';

export const paymentService = {
  getOrderPayments: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/payments`);
    return response.data || [];
  },

  getPayment: async (paymentId) => {
    const response = await apiClient.get(`/payments/${paymentId}`);
    return response.data;
  },

  updatePayment: async (paymentId, paymentData) => {
    const response = await apiClient.put(`/payments/${paymentId}`, paymentData);
    return response.data;
  },

  processRefund: async (paymentId, refundData) => {
    const response = await apiClient.post(`/payments/${paymentId}/refund`, refundData);
    return response.data;
  },

  voidPayment: async (paymentId, voidData) => {
    const response = await apiClient.post(`/payments/${paymentId}/void`, voidData);
    return response.data;
  },
};
