import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { reportService } from '../../services/reports';
import { formatCurrency, formatDate } from '../../utils/formatting';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './Reports.css';

const Reports = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [activeTab, setActiveTab] = useState('summary');
  const [loading, setLoading] = useState(false);

  // Order Summary filters
  const [summaryFilters, setSummaryFilters] = useState({
    start_date: '',
    end_date: '',
    status: '',
    order_type: '',
  });
  const [summaryData, setSummaryData] = useState(null);

  // Daily Orders filters
  const [dailyDate, setDailyDate] = useState(new Date().toISOString().split('T')[0]);
  const [dailyData, setDailyData] = useState(null);

  // Sales Report filters
  const [salesFilters, setSalesFilters] = useState({
    start_date: '',
    end_date: '',
  });
  const [salesData, setSalesData] = useState(null);

  const loadOrderSummary = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
      };

      if (summaryFilters.start_date) {
        params.start_date = new Date(summaryFilters.start_date).toISOString();
      }
      if (summaryFilters.end_date) {
        params.end_date = new Date(summaryFilters.end_date).toISOString();
      }
      if (summaryFilters.status) params.status = summaryFilters.status;
      if (summaryFilters.order_type) params.order_type = summaryFilters.order_type;

      const data = await reportService.getOrderSummary(params);
      setSummaryData(data);
    } catch (error) {
      console.error('Error loading order summary:', error);
      showError('Failed to load order summary');
    } finally {
      setLoading(false);
    }
  };

  const loadDailyOrders = async () => {
    setLoading(true);
    try {
      const data = await reportService.getDailyOrderReport(dailyDate);
      setDailyData(data);
    } catch (error) {
      console.error('Error loading daily orders:', error);
      showError('Failed to load daily orders report');
    } finally {
      setLoading(false);
    }
  };

  const loadSalesReport = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
      };

      if (salesFilters.start_date) {
        params.start_date = new Date(salesFilters.start_date).toISOString();
      }
      if (salesFilters.end_date) {
        params.end_date = new Date(salesFilters.end_date).toISOString();
      }

      const data = await reportService.getSalesReport(params);
      setSalesData(data);
    } catch (error) {
      console.error('Error loading sales report:', error);
      showError('Failed to load sales report');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (reportType, format) => {
    try {
      const params = {
        store_id: storeId,
        report_type: reportType,
        format,
      };

      if (reportType === 'orders_summary') {
        if (summaryFilters.start_date) {
          params.start_date = new Date(summaryFilters.start_date).toISOString();
        }
        if (summaryFilters.end_date) {
          params.end_date = new Date(summaryFilters.end_date).toISOString();
        }
      } else if (reportType === 'daily_orders') {
        params.date = dailyDate;
      } else if (reportType === 'sales') {
        if (salesFilters.start_date) {
          params.start_date = new Date(salesFilters.start_date).toISOString();
        }
        if (salesFilters.end_date) {
          params.end_date = new Date(salesFilters.end_date).toISOString();
        }
      }

      const response = await reportService.exportReport(
        reportType,
        format,
        params
      );

      // Create download link
      const blob = new Blob([response.data], {
        type: format === 'csv' ? 'text/csv' : 'application/json',
      });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `report_${reportType}_${Date.now()}.${format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);

      showSuccess('Report exported successfully');
    } catch (error) {
      console.error('Error exporting report:', error);
      showError('Failed to export report');
    }
  };

  useEffect(() => {
    if (activeTab === 'summary' && !summaryData) {
      loadOrderSummary();
    } else if (activeTab === 'daily' && !dailyData) {
      loadDailyOrders();
    } else if (activeTab === 'sales' && !salesData) {
      loadSalesReport();
    }
  }, [activeTab]);

  return (
    <div className="reports">
      <div className="page-header">
        <h1 className="page-title">Reports</h1>
      </div>

      <div className="reports-tabs">
        <button
          className={`tab ${activeTab === 'summary' ? 'active' : ''}`}
          onClick={() => setActiveTab('summary')}
        >
          Order Summary
        </button>
        <button
          className={`tab ${activeTab === 'daily' ? 'active' : ''}`}
          onClick={() => setActiveTab('daily')}
        >
          Daily Orders
        </button>
        <button
          className={`tab ${activeTab === 'sales' ? 'active' : ''}`}
          onClick={() => setActiveTab('sales')}
        >
          Sales Report
        </button>
      </div>

      {activeTab === 'summary' && (
        <Card>
          <div className="report-filters">
            <Input
              label="Start Date"
              type="date"
              value={summaryFilters.start_date}
              onChange={(e) =>
                setSummaryFilters({ ...summaryFilters, start_date: e.target.value })
              }
            />
            <Input
              label="End Date"
              type="date"
              value={summaryFilters.end_date}
              onChange={(e) =>
                setSummaryFilters({ ...summaryFilters, end_date: e.target.value })
              }
            />
            <select
              className="form-select"
              value={summaryFilters.status}
              onChange={(e) =>
                setSummaryFilters({ ...summaryFilters, status: e.target.value })
              }
            >
              <option value="">All Status</option>
              <option value="pending">Pending</option>
              <option value="confirmed">Confirmed</option>
              <option value="preparing">Preparing</option>
              <option value="ready">Ready</option>
              <option value="completed">Completed</option>
              <option value="cancelled">Cancelled</option>
            </select>
            <select
              className="form-select"
              value={summaryFilters.order_type}
              onChange={(e) =>
                setSummaryFilters({ ...summaryFilters, order_type: e.target.value })
              }
            >
              <option value="">All Types</option>
              <option value="dine_in">Dine In</option>
              <option value="takeout">Takeout</option>
              <option value="delivery">Delivery</option>
            </select>
            <Button onClick={loadOrderSummary} disabled={loading}>
              {loading ? 'Loading...' : 'Generate Report'}
            </Button>
            <div className="export-buttons">
              <Button
                variant="outline"
                size="small"
                onClick={() => handleExport('orders_summary', 'csv')}
              >
                Export CSV
              </Button>
              <Button
                variant="outline"
                size="small"
                onClick={() => handleExport('orders_summary', 'json')}
              >
                Export JSON
              </Button>
            </div>
          </div>

          {loading ? (
            <Loading message="Loading report..." />
          ) : summaryData ? (
            <div className="report-content">
              <div className="summary-grid">
                <div className="summary-card">
                  <div className="summary-label">Total Orders</div>
                  <div className="summary-value">{summaryData.total_orders || 0}</div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Revenue</div>
                  <div className="summary-value">
                    {formatCurrency(summaryData.total_revenue || 0)}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Tax</div>
                  <div className="summary-value">
                    {formatCurrency(summaryData.total_tax || 0)}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Discounts</div>
                  <div className="summary-value">
                    {formatCurrency(summaryData.total_discounts || 0)}
                  </div>
                </div>
              </div>

              {summaryData.status_breakdown && (
                <div className="breakdown-section">
                  <h3>Status Breakdown</h3>
                  <div className="breakdown-list">
                    {Object.entries(summaryData.status_breakdown).map(([status, count]) => (
                      <div key={status} className="breakdown-item">
                        <span className="breakdown-label">{status}</span>
                        <span className="breakdown-value">{count}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {summaryData.type_breakdown && (
                <div className="breakdown-section">
                  <h3>Order Type Breakdown</h3>
                  <div className="breakdown-list">
                    {Object.entries(summaryData.type_breakdown).map(([type, count]) => (
                      <div key={type} className="breakdown-item">
                        <span className="breakdown-label">{type}</span>
                        <span className="breakdown-value">{count}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : null}
        </Card>
      )}

      {activeTab === 'daily' && (
        <Card>
          <div className="report-filters">
            <Input
              label="Date"
              type="date"
              value={dailyDate}
              onChange={(e) => setDailyDate(e.target.value)}
            />
            <Button onClick={loadDailyOrders} disabled={loading}>
              {loading ? 'Loading...' : 'Generate Report'}
            </Button>
            <div className="export-buttons">
              <Button
                variant="outline"
                size="small"
                onClick={() => handleExport('daily_orders', 'csv')}
              >
                Export CSV
              </Button>
              <Button
                variant="outline"
                size="small"
                onClick={() => handleExport('daily_orders', 'json')}
              >
                Export JSON
              </Button>
            </div>
          </div>

          {loading ? (
            <Loading message="Loading report..." />
          ) : dailyData ? (
            <div className="report-content">
              <div className="summary-grid">
                <div className="summary-card">
                  <div className="summary-label">Date</div>
                  <div className="summary-value">
                    {formatDate(dailyData.date, 'short')}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Orders</div>
                  <div className="summary-value">{dailyData.total_orders || 0}</div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Revenue</div>
                  <div className="summary-value">
                    {formatCurrency(dailyData.total_revenue || 0)}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Items</div>
                  <div className="summary-value">{dailyData.total_items || 0}</div>
                </div>
              </div>

              {dailyData.hourly_breakdown && (
                <div className="breakdown-section">
                  <h3>Hourly Breakdown</h3>
                  <div className="breakdown-list">
                    {Object.entries(dailyData.hourly_breakdown)
                      .sort(([a], [b]) => a.localeCompare(b))
                      .map(([hour, count]) => (
                        <div key={hour} className="breakdown-item">
                          <span className="breakdown-label">{hour}</span>
                          <span className="breakdown-value">{count} orders</span>
                        </div>
                      ))}
                  </div>
                </div>
              )}
            </div>
          ) : null}
        </Card>
      )}

      {activeTab === 'sales' && (
        <Card>
          <div className="report-filters">
            <Input
              label="Start Date"
              type="date"
              value={salesFilters.start_date}
              onChange={(e) =>
                setSalesFilters({ ...salesFilters, start_date: e.target.value })
              }
            />
            <Input
              label="End Date"
              type="date"
              value={salesFilters.end_date}
              onChange={(e) =>
                setSalesFilters({ ...salesFilters, end_date: e.target.value })
              }
            />
            <Button onClick={loadSalesReport} disabled={loading}>
              {loading ? 'Loading...' : 'Generate Report'}
            </Button>
            <div className="export-buttons">
              <Button
                variant="outline"
                size="small"
                onClick={() => handleExport('sales', 'csv')}
              >
                Export CSV
              </Button>
              <Button
                variant="outline"
                size="small"
                onClick={() => handleExport('sales', 'json')}
              >
                Export JSON
              </Button>
            </div>
          </div>

          {loading ? (
            <Loading message="Loading report..." />
          ) : salesData ? (
            <div className="report-content">
              <div className="summary-grid">
                <div className="summary-card">
                  <div className="summary-label">Total Revenue</div>
                  <div className="summary-value">
                    {formatCurrency(salesData.total_revenue || 0)}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Subtotal</div>
                  <div className="summary-value">
                    {formatCurrency(salesData.total_subtotal || 0)}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Tax</div>
                  <div className="summary-value">
                    {formatCurrency(salesData.total_tax || 0)}
                  </div>
                </div>
                <div className="summary-card">
                  <div className="summary-label">Total Discounts</div>
                  <div className="summary-value">
                    {formatCurrency(salesData.total_discounts || 0)}
                  </div>
                </div>
              </div>

              {salesData.payment_methods && (
                <div className="breakdown-section">
                  <h3>Payment Methods</h3>
                  <div className="breakdown-list">
                    {Object.entries(salesData.payment_methods).map(([method, amount]) => (
                      <div key={method} className="breakdown-item">
                        <span className="breakdown-label">{method}</span>
                        <span className="breakdown-value">{formatCurrency(amount)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : null}
        </Card>
      )}
    </div>
  );
};

export default Reports;
