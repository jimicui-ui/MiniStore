import { describe, it, expect, beforeEach, vi } from 'vitest';
import { dashboardService } from '../../src/services/dashboard';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
  },
}));

describe('dashboardService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('getStats', () => {
    it('should fetch dashboard statistics', async () => {
      const mockStats = {
        total_orders: 100,
        total_revenue: 5000,
        total_products: 50,
        total_users: 10,
      };
      apiClient.get.mockResolvedValue({ data: mockStats });

      const result = await dashboardService.getStats(1);

      expect(apiClient.get).toHaveBeenCalledWith('/dashboard/stats', {
        params: { store_id: 1 },
      });
      expect(result).toEqual({ data: mockStats });
    });
  });

  describe('getRecentOrders', () => {
    it('should fetch recent orders', async () => {
      const mockOrders = [{ id: 1, order_number: 'ORD-001' }];
      apiClient.get.mockResolvedValue({ data: mockOrders });

      const result = await dashboardService.getRecentOrders(1, 5);

      expect(apiClient.get).toHaveBeenCalledWith('/dashboard/recent-orders', {
        params: { store_id: 1, limit: 5 },
      });
      expect(result).toEqual({ data: mockOrders });
    });
  });

  describe('getLowStockAlerts', () => {
    it('should fetch low stock alerts', async () => {
      const mockAlerts = [{ id: 1, product_name: 'Product 1', current_quantity: 5 }];
      apiClient.get.mockResolvedValue({ data: mockAlerts });

      const result = await dashboardService.getLowStockAlerts(1);

      expect(apiClient.get).toHaveBeenCalledWith('/dashboard/low-stock', {
        params: { store_id: 1 },
      });
      expect(result).toEqual({ data: mockAlerts });
    });
  });
});
