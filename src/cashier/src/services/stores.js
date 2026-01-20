import apiClient from './api';
import { getApiBaseUrl } from './api';

export const storeService = {
  get: async (storeId) => {
    const res = await apiClient.get(`/stores/${storeId}`);
    return res?.data ?? res;
  },
  isOpen: async (storeId) => apiClient.get(`/stores/${storeId}/is-open`),
  getLanguages: async (storeId) => {
    try {
      const r = await apiClient.get(`/stores/${storeId}/languages`);
      const list = r?.data?.supported_languages ?? r?.supported_languages ?? [];
      return Array.isArray(list) && list.length > 0 ? list : ['en', 'fr', 'zh'];
    } catch (_) { return ['en', 'fr', 'zh']; }
  },
  getTables: async (storeId) => {
    const res = await apiClient.get(`/stores/${storeId}/tables`);
    return Array.isArray(res?.data) ? res.data : res?.data ?? res ?? [];
  },
  getUiLabels: async (storeId, language) =>
    apiClient.get(`/stores/${storeId}/ui-labels`, { params: { language } }),
};

export const getFileUrl = (path) => {
  if (!path) return '';
  if (path.startsWith('http')) return path;
  const base = getApiBaseUrl?.() || import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  const p = String(path).replace(/^\//, '');
  return `${base}/api/v1/files/${p}`;
};
