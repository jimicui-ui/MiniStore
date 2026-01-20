import apiClient from './api';

export const paymentService = {
  refund: async (paymentId, { amount, reason }) =>
    apiClient.post(`/payments/${paymentId}/refund`, { amount: String(amount), reason }),

  void: async (paymentId, { reason }) =>
    apiClient.post(`/payments/${paymentId}/void`, { reason }),
};
