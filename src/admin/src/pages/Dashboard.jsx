import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { dashboardService } from '../services/dashboard';
import { formatCurrency, formatDate } from '../utils/formatting';
import { ORDER_STATUS } from '../utils/constants';
import Card from '../components/common/Card';
import Loading from '../components/common/Loading';
import './Dashboard.css';

const Dashboard = () => {
  const { user } = useAuth();
  const { showError } = useToast();
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    totalOrders: 0,
    totalRevenue: 0,
    totalProducts: 0,
    totalUsers: 0,
    todayOrders: 0,
    todayRevenue: 0,
    todayTax: 0,
    todayDiscounts: 0,
    paymentMethods: {},
    totalTax: 0,
    totalDiscounts: 0,
  });
  const [recentOrders, setRecentOrders] = useState([]);
  const [lowStockItems, setLowStockItems] = useState([]);

  const storeId = user?.store_id || 1; // Default to store 1 if not available

  useEffect(() => {
    loadDashboardData();
  }, [storeId]);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const [
        dashboardStats,
        todaySummary,
        productsCount,
        usersCount,
        orders,
        lowStock,
      ] = await Promise.all([
        dashboardService.getDashboardStats(storeId),
        dashboardService.getTodaySummary(storeId),
        dashboardService.getProductCount(storeId),
        dashboardService.getUserCount(storeId),
        dashboardService.getRecentOrders(storeId, 5),
        dashboardService.getLowStockItems(storeId),
      ]);

      setStats({
        ...dashboardStats,
        totalProducts: productsCount,
        totalUsers: usersCount,
        todayOrders: todaySummary.todayOrders,
        todayRevenue: todaySummary.todayRevenue,
        todayTax: todaySummary.todayTax ?? 0,
        todayDiscounts: todaySummary.todayDiscounts ?? 0,
        paymentMethods: todaySummary.paymentMethods ?? {},
      });
      setRecentOrders(orders);
      setLowStockItems(lowStock);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      showError('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadgeClass = (status) => {
    const statusClasses = {
      [ORDER_STATUS.NEW]: 'badge-new',
      [ORDER_STATUS.PREPARING]: 'badge-preparing',
      [ORDER_STATUS.PENDING_FOR_BILL]: 'badge-pending',
      [ORDER_STATUS.PAID]: 'badge-paid',
      [ORDER_STATUS.COMPLETED]: 'badge-completed',
      [ORDER_STATUS.CANCELLED]: 'badge-cancelled',
      [ORDER_STATUS.DONE]: 'badge-done',
    };
    return statusClasses[status] || 'badge-default';
  };

  const getPaymentStatusBadgeClass = (paymentStatus) => {
    const classes = { unpaid: 'badge-payment-unpaid', partial: 'badge-payment-partial', paid: 'badge-payment-paid', refunded: 'badge-payment-refunded' };
    return classes[paymentStatus] || 'badge-default';
  };

  const PAYMENT_LABEL = { unpaid: 'Unpaid', paid: 'Paid', partial: 'Partial', refunded: 'Refunded' };

  if (loading) {
    return <Loading fullScreen message="Loading dashboard..." />;
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1 className="page-title">Dashboard</h1>
        <button onClick={loadDashboardData} className="btn btn-outline btn-small">
          Refresh
        </button>
      </div>

      {/* Summary Cards */}
      <div className="dashboard-grid">
        <Card className="stat-card">
          <div className="stat-icon">📊</div>
          <div className="stat-content">
            <h3 className="stat-label">Total Orders</h3>
            <p className="stat-value">{stats.totalOrders}</p>
          </div>
        </Card>

        <Card className="stat-card">
          <div className="stat-icon">💰</div>
          <div className="stat-content">
            <h3 className="stat-label">Total Revenue</h3>
            <p className="stat-value">{formatCurrency(stats.totalRevenue)}</p>
          </div>
        </Card>

        <Card className="stat-card">
          <div className="stat-icon">📦</div>
          <div className="stat-content">
            <h3 className="stat-label">Total Products</h3>
            <p className="stat-value">{stats.totalProducts}</p>
          </div>
        </Card>

        <Card className="stat-card">
          <div className="stat-icon">👥</div>
          <div className="stat-content">
            <h3 className="stat-label">Total Users</h3>
            <p className="stat-value">{stats.totalUsers}</p>
          </div>
        </Card>

        <Card className="stat-card">
          <div className="stat-icon">📅</div>
          <div className="stat-content">
            <h3 className="stat-label">Today's Orders</h3>
            <p className="stat-value">{stats.todayOrders}</p>
          </div>
        </Card>

        <Card className="stat-card">
          <div className="stat-icon">💵</div>
          <div className="stat-content">
            <h3 className="stat-label">Today's Revenue</h3>
            <p className="stat-value">{formatCurrency(stats.todayRevenue)}</p>
          </div>
        </Card>
      </div>

      {/* Daily summary: tax, discounts, payment types today */}
      <Card title="Today's summary" className="dashboard-section daily-summary-card">
        <div className="daily-summary-grid">
          <div><strong>Tax collected:</strong> {formatCurrency(stats.todayTax)}</div>
          <div><strong>Discounts applied:</strong> {formatCurrency(stats.todayDiscounts)}</div>
        </div>
        {Object.keys(stats.paymentMethods || {}).length > 0 && (
          <div className="payment-methods-today">
            <strong>Payment methods today:</strong>
            <ul>
              {Object.entries(stats.paymentMethods).map(([method, amount]) => (
                <li key={method}>{method}: {formatCurrency(amount)}</li>
              ))}
            </ul>
          </div>
        )}
      </Card>

      <div className="dashboard-sections">
        {/* Recent Orders */}
        <Card title="Recent Orders" className="dashboard-section">
          {recentOrders.length === 0 ? (
            <p className="empty-message">No recent orders</p>
          ) : (
            <div className="orders-list">
              {recentOrders.map((order) => (
                <div key={order.id} className="order-item">
                  <div className="order-info">
                    <div className="order-number">{order.order_number}</div>
                    <div className="order-date">{formatDate(order.created_at)}</div>
                  </div>
                  <div className="order-details">
                    <span className={`badge ${getStatusBadgeClass(order.status)}`} title="Order status">{order.status}</span>
                    <span className={`badge ${getPaymentStatusBadgeClass(order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid'))}`} title="Payment status">
                      {PAYMENT_LABEL[order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid')] ?? 'Unpaid'}
                    </span>
                    <span className="order-total">
                      {formatCurrency(order.total_amount)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Low Stock Alerts */}
        <Card title="Low Stock Alerts" className="dashboard-section">
          {lowStockItems.length === 0 ? (
            <p className="empty-message">No low stock items</p>
          ) : (
            <div className="low-stock-list">
              {lowStockItems.slice(0, 5).map((item) => (
                <div key={item.id} className="stock-item">
                  <div className="stock-info">
                    <div className="stock-product">{item.product_name || 'Product'}</div>
                    <div className="stock-levels">
                      <span className="stock-current">Current: {item.on_hand_qty}</span>
                      <span className="stock-reorder">Reorder: {item.reorder_level}</span>
                    </div>
                  </div>
                  <span className="badge badge-warning">Low Stock</span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;
