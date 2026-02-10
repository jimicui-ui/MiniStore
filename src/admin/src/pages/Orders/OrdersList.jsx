import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { orderService } from '../../services/orders';
import { formatCurrency, formatDate } from '../../utils/formatting';
import { ORDER_STATUS, ORDER_TYPE } from '../../utils/constants';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './OrdersList.css';

// Local date (YYYY-MM-DD) so "today" matches the user's calendar; backend uses store TZ for the range
const todayStr = () => {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
};

const OrdersList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    status: '',
    order_type: '',
    search: '',
    date_from: todayStr(),
    date_to: todayStr(),
  });
  const [pagination, setPagination] = useState({
    page: 1,
    limit: 20,
    total: 0,
    total_pages: 0,
  });

  useEffect(() => {
    loadOrders();
  }, [storeId, filters, pagination.page]);

  const loadOrders = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
        page: pagination.page,
        limit: pagination.limit,
      };

      if (filters.status) params.status = filters.status;
      if (filters.order_type) params.order_type = filters.order_type;
      if (filters.search) params.search = filters.search;
      // Start of day 00:00:00 and end of day 23:59:59 in store TZ so the search covers the whole day
      if (filters.date_from) params.date_from = filters.date_from;
      if (filters.date_to) params.date_to = filters.date_to;

      const response = await orderService.listOrders(params);
      setOrders(response.data || []);
      setPagination({
        ...pagination,
        total: response.pagination?.total || 0,
        total_pages: response.pagination?.total_pages || 0,
      });
    } catch (error) {
      console.error('Error loading orders:', error);
      showError('Failed to load orders');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters({ ...filters, [key]: value });
    setPagination({ ...pagination, page: 1 });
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

  const columns = [
    {
      key: 'order_number',
      header: 'Order #',
      render: (value, row) => (
        <div>
          <div className="order-number-link" onClick={() => navigate(`/orders/${row.id}`)}>
            {value}
          </div>
          <div className="order-date-small">{formatDate(row.created_at, 'short')}</div>
        </div>
      ),
    },
    {
      key: 'customer_name',
      header: 'Customer',
      render: (value, row) => (
        <div>
          {value || row.customer_email || 'Walk-in'}
          {row.table_id && <div className="table-info">Table: {row.table_name || row.table_id}</div>}
        </div>
      ),
    },
    {
      key: 'order_type',
      header: 'Type',
      render: (value) => (
        <span className="order-type-badge">
          {value === ORDER_TYPE.DINE_IN ? '🍽️ Dine-in' :
           value === ORDER_TYPE.TAKEAWAY ? '🥡 Takeaway' :
           value === ORDER_TYPE.WALK_IN ? '🚶 Walk-in' : value}
        </span>
      ),
    },
    {
      key: 'status',
      header: 'Order status',
      render: (value) => (
        <span className={`badge ${getStatusBadgeClass(value)}`}>
          {value}
        </span>
      ),
    },
    {
      key: 'payment_status',
      header: 'Payment status',
      render: (value, row) => {
        const ps = value ?? (['Paid', 'Completed', 'Done'].includes(row.status) ? 'paid' : 'unpaid');
        const label = { unpaid: 'Unpaid', paid: 'Paid', partial: 'Partial', refunded: 'Refunded' }[ps] ?? ps;
        return (
          <span className={`badge ${getPaymentStatusBadgeClass(ps)}`}>
            {label}
          </span>
        );
      },
    },
    {
      key: 'total_amount',
      header: 'Total',
      render: (value) => <div className="order-total">{formatCurrency(value)}</div>,
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '120px',
      render: (_, row) => (
        <div className="table-actions">
          <Button
            size="small"
            variant="outline"
            onClick={() => navigate(`/orders/${row.id}`)}
          >
            View
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="orders-list">
      <div className="page-header">
        <h1 className="page-title">Orders</h1>
      </div>

      <Card className="orders-list-card">
        <div className="filters-section">
          <div className="filter-search">
            <Input
              placeholder="Search order #, customer…"
              value={filters.search}
              onChange={(e) => handleFilterChange('search', e.target.value)}
            />
          </div>
          <div className="filter-select">
            <Select
              placeholder="All Status"
              value={filters.status}
              onChange={(e) => handleFilterChange('status', e.target.value)}
              options={[
                { value: '', label: 'All Status' },
                { value: ORDER_STATUS.NEW, label: ORDER_STATUS.NEW },
                { value: ORDER_STATUS.PREPARING, label: ORDER_STATUS.PREPARING },
                { value: ORDER_STATUS.PENDING_FOR_BILL, label: ORDER_STATUS.PENDING_FOR_BILL },
                { value: ORDER_STATUS.PAID, label: ORDER_STATUS.PAID },
                { value: ORDER_STATUS.COMPLETED, label: ORDER_STATUS.COMPLETED },
                { value: ORDER_STATUS.CANCELLED, label: ORDER_STATUS.CANCELLED },
                { value: ORDER_STATUS.DONE, label: ORDER_STATUS.DONE },
              ]}
            />
          </div>
          <div className="filter-select">
            <Select
              placeholder="All Types"
              value={filters.order_type}
              onChange={(e) => handleFilterChange('order_type', e.target.value)}
              options={[
                { value: '', label: 'All Types' },
                { value: ORDER_TYPE.DINE_IN, label: 'Dine-in' },
                { value: ORDER_TYPE.TAKEAWAY, label: 'Takeaway' },
                { value: ORDER_TYPE.WALK_IN, label: 'Walk-in' },
              ]}
            />
          </div>
          <div className="filter-daterange">
            <Input
              type="date"
              placeholder="From"
              value={filters.date_from}
              onChange={(e) => handleFilterChange('date_from', e.target.value)}
              aria-label="From date"
            />
            <span className="daterange-sep">–</span>
            <Input
              type="date"
              placeholder="To"
              value={filters.date_to}
              onChange={(e) => handleFilterChange('date_to', e.target.value)}
              aria-label="To date"
            />
          </div>
        </div>

        {loading ? (
          <Loading message="Loading orders..." />
        ) : (
          <>
            <Table
              columns={columns}
              data={orders}
              emptyMessage="No orders found"
              onRowClick={(row) => navigate(`/orders/${row.id}`)}
            />
            {pagination.total_pages > 1 && (
              <div className="pagination">
                <Button
                  size="small"
                  variant="outline"
                  disabled={pagination.page === 1}
                  onClick={() => setPagination({ ...pagination, page: pagination.page - 1 })}
                >
                  Previous
                </Button>
                <span className="pagination-info">
                  Page {pagination.page} of {pagination.total_pages} ({pagination.total} total)
                </span>
                <Button
                  size="small"
                  variant="outline"
                  disabled={pagination.page >= pagination.total_pages}
                  onClick={() => setPagination({ ...pagination, page: pagination.page + 1 })}
                >
                  Next
                </Button>
              </div>
            )}
          </>
        )}
      </Card>
    </div>
  );
};

export default OrdersList;
