import apiClient from './api';

export const discountService = {
  list: async (params) => {
    const res = await apiClient.get('/discounts', { params });
    if (Array.isArray(res)) return res;
    if (res && Array.isArray(res.data)) return res.data;
    return [];
  },
};
