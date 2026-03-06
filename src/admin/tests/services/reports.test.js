import { describe, it, expect, beforeEach, vi } from 'vitest';
import { reportService } from '../../src/services/reports';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
  },
}));

describe('reportService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('getOrderSummary', () => {
    it('should fetch order summary with params', async () => {
      const params = { store_id: 1, start_date: '2024-01-01', end_date: '2024-01-31' };
      const mockSummary = { total_orders: 100 };
      apiClient.get.mockResolvedValue(mockSummary);

      const result = await reportService.getOrderSummary(params);

      expect(apiClient.get).toHaveBeenCalledWith('/reports/orders/summary', { params });
      expect(result).toEqual(mockSummary);
    });
  });

  describe('getDailyOrderReport', () => {
    it('should fetch daily order report', async () => {
      const date = '2024-01-15';
      const mockReport = { orders: [], total: 10 };
      apiClient.get.mockResolvedValue(mockReport);

      const result = await reportService.getDailyOrderReport(date);

      expect(apiClient.get).toHaveBeenCalledWith('/reports/orders/daily', {
        params: { date },
      });
      expect(result).toEqual(mockReport);
    });
  });

  describe('getSalesReport', () => {
    it('should fetch sales report with params', async () => {
      const params = { store_id: 1, start_date: '2024-01-01', end_date: '2024-01-31' };
      const mockSales = { total_revenue: 5000, total_tax: 250 };
      apiClient.get.mockResolvedValue(mockSales);

      const result = await reportService.getSalesReport(params);

      expect(apiClient.get).toHaveBeenCalledWith('/reports/sales', { params });
      expect(result).toEqual(mockSales);
    });
  });

  describe('exportReport', () => {
    it('should export report with type, format and params', async () => {
      const mockBlob = new Blob(['csv data'], { type: 'text/csv' });
      apiClient.post.mockResolvedValue(mockBlob);

      const result = await reportService.exportReport('sales', 'csv', {
        store_id: 1,
        start_date: '2024-01-01',
      });

      expect(apiClient.post).toHaveBeenCalledWith('/reports/export', {
        report_type: 'sales',
        format: 'csv',
        store_id: 1,
        start_date: '2024-01-01',
      });
      expect(result).toEqual(mockBlob);
    });
  });
});
