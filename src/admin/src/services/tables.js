import apiClient from './api';

export const tableService = {
  listTables: async (storeId) => {
    const response = await apiClient.get(`/stores/${storeId}/tables`);
    return response.data || [];
  },

  getTable: async (tableId) => {
    const response = await apiClient.get(`/tables/${tableId}`);
    return response.data;
  },

  createTable: async (storeId, tableData) => {
    const response = await apiClient.post(`/stores/${storeId}/tables`, tableData);
    return response.data;
  },

  updateTable: async (tableId, tableData) => {
    const response = await apiClient.put(`/tables/${tableId}`, tableData);
    return response.data;
  },

  deleteTable: async (tableId) => {
    await apiClient.delete(`/tables/${tableId}`);
  },
};
