import apiClient from './api';

export const productOptionService = {
  createOption: async (optionData) => {
    const response = await apiClient.post('/product-options', optionData);
    return response.data || response;
  },

  updateOption: async (optionId, optionData) => {
    const response = await apiClient.put(`/product-options/${optionId}`, optionData);
    return response.data || response;
  },

  deleteOption: async (optionId) => {
    await apiClient.delete(`/product-options/${optionId}`);
  },

  createOptionValue: async (optionId, valueData) => {
    const response = await apiClient.post(`/product-options/${optionId}/values`, valueData);
    return response.data || response;
  },

  updateOptionValue: async (valueId, valueData) => {
    const response = await apiClient.put(`/product-options/values/${valueId}`, valueData);
    return response.data || response;
  },

  deleteOptionValue: async (valueId) => {
    await apiClient.delete(`/product-options/values/${valueId}`);
  },
};
