import apiClient from './api';

export const storeService = {
  getStore: async (storeId) => {
    const response = await apiClient.get(`/stores/${storeId}`);
    return response.data;
  },

  updateStore: async (storeId, storeData) => {
    const response = await apiClient.put(`/stores/${storeId}`, storeData);
    return response.data;
  },

  getStoreHours: async (storeId) => {
    const response = await apiClient.get(`/stores/${storeId}/hours`);
    return response.data;
  },

  updateStoreHours: async (storeId, hoursData) => {
    const response = await apiClient.put(`/stores/${storeId}/hours`, hoursData);
    return response.data;
  },

  checkStoreOpen: async (storeId) => {
    const response = await apiClient.get(`/stores/${storeId}/is-open`);
    return response.data;
  },

  getStoreLanguages: async (storeId) => {
    const response = await apiClient.get(`/stores/${storeId}/languages`);
    // API interceptor already returns response.data, so response is the data object
    // Backend returns {"data": {...}}, so we need to access .data
    return response.data || response;
  },

  updateStoreLanguages: async (storeId, languagesData) => {
    const response = await apiClient.put(`/stores/${storeId}/languages`, languagesData);
    // API interceptor already returns response.data, so response is the data object
    // Backend returns {"data": {...}}, so we need to access .data
    return response.data || response;
  },

  uploadBrandingIcon: async (storeId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post(
      `/stores/${storeId}/branding/icon`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  uploadBrandingLogo: async (storeId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post(
      `/stores/${storeId}/branding/logo`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  uploadBrandingBackground: async (storeId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post(
      `/stores/${storeId}/branding/background`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  updateTheme: async (storeId, themeData) => {
    const response = await apiClient.put(`/stores/${storeId}/branding/theme`, themeData);
    return response.data;
  },

  deleteBrandingIcon: async (storeId) => {
    await apiClient.delete(`/stores/${storeId}/branding/icon`);
  },

  deleteBrandingLogo: async (storeId) => {
    await apiClient.delete(`/stores/${storeId}/branding/logo`);
  },

  deleteBrandingBackground: async (storeId) => {
    await apiClient.delete(`/stores/${storeId}/branding/background`);
  },
};
