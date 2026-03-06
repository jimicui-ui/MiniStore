import apiClient from './api';

export const storeService = {
  // Get UI labels
  getUILabels: async (storeId, language) => {
    const params = language ? { language } : {};
    const response = await apiClient.get(`/stores/${storeId}/ui-labels`, { params });
    return response.data || response;
  },

  // Get supported languages
  getLanguages: async (storeId) => {
    const response = await apiClient.get(`/stores/${storeId}/languages`);
    return response.data || response;
  },
};
