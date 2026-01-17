import apiClient from './api';

export const reportService = {
  getOrderSummary: async (params) => {
    const response = await apiClient.get('/reports/orders/summary', { params });
    return response.data;
  },

  getDailyOrderReport: async (date) => {
    const response = await apiClient.get('/reports/orders/daily', {
      params: { date },
    });
    return response.data;
  },

  getSalesReport: async (params) => {
    const response = await apiClient.get('/reports/sales', { params });
    return response.data;
  },

  exportReport: async (reportType, format, params) => {
    const response = await apiClient.post('/reports/export', {
      report_type: reportType,
      format,
      ...params,
    });
    return response;
  },
};
