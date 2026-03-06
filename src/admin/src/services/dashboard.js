import apiClient from './api';

export const dashboardService = {
  /**
   * Get dashboard statistics
   * This aggregates data from various endpoints
   */
  getDashboardStats: async (storeId) => {
    try {
      const firstDay = new Date();
      firstDay.setDate(1);
      const dateFrom = firstDay.toISOString().split('T')[0];
      const dateTo = new Date().toISOString().split('T')[0];
      const [ordersSummary, salesReport] = await Promise.all([
        apiClient.get('/reports/orders/summary', {
          params: { store_id: storeId, start_date: dateFrom, end_date: dateTo },
        }),
        apiClient.get('/reports/sales', {
          params: { store_id: storeId, start_date: dateFrom, end_date: dateTo },
        }),
      ]);

      return {
        totalOrders: ordersSummary?.total_orders ?? 0,
        totalRevenue: salesReport?.total_revenue ?? 0,
        totalTax: salesReport?.total_tax ?? 0,
        totalDiscounts: salesReport?.total_discounts ?? 0,
      };
    } catch (error) {
      console.error('Error fetching dashboard stats:', error);
      return {
        totalOrders: 0,
        totalRevenue: 0,
        totalTax: 0,
        totalDiscounts: 0,
      };
    }
  },

  /**
   * Get today's summary (daily summary for owner: orders, revenue, tax, discounts, payment methods)
   */
  getTodaySummary: async (storeId) => {
    try {
      const today = new Date().toISOString().split('T')[0];
      const summary = await apiClient.get('/reports/daily-summary', {
        params: { store_id: storeId, date: today },
      });
      return {
        todayOrders: summary?.total_orders ?? 0,
        todayRevenue: summary?.total_revenue ?? 0,
        todayTax: summary?.total_tax ?? 0,
        todayDiscounts: summary?.total_discounts ?? 0,
        paymentMethods: summary?.payment_methods ?? {},
      };
    } catch (error) {
      console.error('Error fetching today summary:', error);
      return {
        todayOrders: 0,
        todayRevenue: 0,
        todayTax: 0,
        todayDiscounts: 0,
        paymentMethods: {},
      };
    }
  },

  /**
   * Get recent orders
   */
  getRecentOrders: async (storeId, limit = 10) => {
    try {
      const response = await apiClient.get('/orders', {
        params: {
          store_id: storeId,
          page: 1,
          limit: limit,
          sort: '-created_at',
        },
      });
      return response.data || [];
    } catch (error) {
      console.error('Error fetching recent orders:', error);
      return [];
    }
  },

  /**
   * Get low stock items
   */
  getLowStockItems: async (storeId) => {
    try {
      const response = await apiClient.get('/backofhouse/items', {
        params: {
          store_id: storeId,
        },
      });

      const items = Array.isArray(response) ? response : (response?.data || []);
      // Filter items where on_hand_qty < reorder_level
      return items.filter(
        (item) =>
          item.reorder_level !== null &&
          item.on_hand_qty < item.reorder_level
      );
    } catch (error) {
      console.error('Error fetching low stock items:', error);
      return [];
    }
  },

  /**
   * Get product count
   */
  getProductCount: async (storeId) => {
    try {
      const response = await apiClient.get('/products', {
        params: {
          store_id: storeId,
          is_active: true,
          page: 1,
          limit: 1,
        },
      });
      return response.pagination?.total || 0;
    } catch (error) {
      console.error('Error fetching product count:', error);
      return 0;
    }
  },

  /**
   * Get user count
   */
  getUserCount: async (storeId) => {
    try {
      const response = await apiClient.get('/users', {
        params: {
          store_id: storeId,
          status: 'active',
          page: 1,
          limit: 1,
        },
      });
      return response.pagination?.total || 0;
    } catch (error) {
      console.error('Error fetching user count:', error);
      return 0;
    }
  },
};
