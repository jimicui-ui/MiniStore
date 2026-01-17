import apiClient from './api';

export const uiLabelService = {
  listLabels: async (storeId, language) => {
    const params = {};
    if (language) params.language = language;
    const response = await apiClient.get(`/stores/${storeId}/ui-labels`, { params });
    return response.data || response;
  },

  getLabel: async (storeId, labelKey, language = 'en') => {
    const response = await apiClient.get(`/stores/${storeId}/ui-labels/${labelKey}`, {
      params: { language },
    });
    return response.data || response;
  },

  createOrUpdateLabel: async (storeId, labelData) => {
    const response = await apiClient.post(`/stores/${storeId}/ui-labels`, labelData);
    return response.data || response;
  },

  deleteLabel: async (storeId, labelKey, languageCode) => {
    await apiClient.delete(`/stores/${storeId}/ui-labels/${labelKey}/${languageCode}`);
  },
};
