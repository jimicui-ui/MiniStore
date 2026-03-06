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

  describe('getDashboardStats', () => {
    it('should fetch dashboard statistics', async () => {
      const dateFrom = new Date();
      dateFrom.setDate(1);
      const dateTo = new Date();
      apiClient.get
        .mockResolvedValueOnce({ total_orders: 50, total_revenue: 2000 })
        .mockResolvedValueOnce({ total_revenue: 2000, total_tax: 100, total_discounts: 50 });

      const result = await dashboardService.getDashboardStats(1);

      expect(apiClient.get).toHaveBeenCalledWith('/reports/orders/summary', expect.objectContaining({
        params: expect.objectContaining({ store_id: 1 }),
      }));
      expect(apiClient.get).toHaveBeenCalledWith('/reports/sales', expect.any(Object));
      expect(result).toMatchObject({
        totalOrders: 50,
        totalRevenue: 2000,
        totalTax: 100,
        totalDiscounts: 50,
      });
    });
  });

  describe('getRecentOrders', () => {
    it('should fetch recent orders', async () => {
      const mockOrders = [{ id: 1, order_number: 'ORD-001' }];
      apiClient.get.mockResolvedValue({ data: mockOrders });

      const result = await dashboardService.getRecentOrders(1, 5);

      expect(apiClient.get).toHaveBeenCalledWith('/orders', {
        params: { store_id: 1, page: 1, limit: 5, sort: '-created_at' },
      });
      expect(result).toEqual(mockOrders);
    });
  });

  describe('getLowStockItems', () => {
    it('should fetch low stock items from backofhouse', async () => {
      const mockItems = [{ id: 1, product_name: 'Product 1', on_hand_qty: 2, reorder_level: 5 }];
      apiClient.get.mockResolvedValue({ data: mockItems });

      const result = await dashboardService.getLowStockItems(1);

      expect(apiClient.get).toHaveBeenCalledWith('/backofhouse/items', {
        params: { store_id: 1 },
      });
      expect(result).toEqual(mockItems);
    });
  });

  describe('getTodaySummary', () => {
    it('should fetch today summary (daily summary)', async () => {
      const mockSummary = {
        total_orders: 10,
        total_revenue: 500,
        total_tax: 25,
        total_discounts: 10,
        payment_methods: { cash: 300, card: 200 },
      };
      apiClient.get.mockResolvedValue(mockSummary);

      const result = await dashboardService.getTodaySummary(1);

      expect(apiClient.get).toHaveBeenCalledWith('/reports/daily-summary', {
        params: { store_id: 1, date: expect.any(String) },
      });
      expect(result).toMatchObject({
        todayOrders: 10,
        todayRevenue: 500,
        todayTax: 25,
        todayDiscounts: 10,
        paymentMethods: { cash: 300, card: 200 },
      });
    });
  });

  describe('getProductCount', () => {
    it('should fetch product count from pagination', async () => {
      apiClient.get.mockResolvedValue({ pagination: { total: 42 } });

      const result = await dashboardService.getProductCount(1);

      expect(apiClient.get).toHaveBeenCalledWith('/products', {
        params: { store_id: 1, is_active: true, page: 1, limit: 1 },
      });
      expect(result).toBe(42);
    });
  });

  describe('getUserCount', () => {
    it('should fetch user count from pagination', async () => {
      apiClient.get.mockResolvedValue({ pagination: { total: 8 } });

      const result = await dashboardService.getUserCount(1);

      expect(apiClient.get).toHaveBeenCalledWith('/users', {
        params: { store_id: 1, status: 'active', page: 1, limit: 1 },
      });
      expect(result).toBe(8);
    });
  });
});
