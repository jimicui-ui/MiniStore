import apiClient from './api';

export const discountService = {
  listDiscounts: async (params) => {
    const response = await apiClient.get('/discounts', { params });
    return response;
  },

  getDiscount: async (discountId) => {
    const response = await apiClient.get(`/discounts/${discountId}`);
    return response.data;
  },

  createDiscount: async (discountData) => {
    const response = await apiClient.post('/discounts', discountData);
    return response.data;
  },

  updateDiscount: async (discountId, discountData) => {
    const response = await apiClient.put(`/discounts/${discountId}`, discountData);
    return response.data;
  },

  deleteDiscount: async (discountId) => {
    await apiClient.delete(`/discounts/${discountId}`);
  },
};
