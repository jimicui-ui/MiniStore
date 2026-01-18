import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { paymentService } from '../../services/payments';
import { formatCurrency, formatDate } from '../../utils/formatting';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './PaymentsList.css';

const PaymentsList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refundModal, setRefundModal] = useState({ isOpen: false, payment: null });
  const [refundAmount, setRefundAmount] = useState('');
  const [filters, setFilters] = useState({
    payment_method: '',
    status: '',
    search: '',
  });

  useEffect(() => {
    loadPayments();
  }, [storeId, filters]);

  const loadPayments = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
      };

      if (filters.payment_method) params.payment_method = filters.payment_method;
      if (filters.status) params.status = filters.status;
      if (filters.search) params.search = filters.search;

      const response = await paymentService.getPaymentHistory(params);
      // API interceptor already returns response.data, so response is the data object
      // Backend returns {data: [...], pagination: {...}} or {data: [...]}
      setPayments(Array.isArray(response) ? response : (response.data || []));
    } catch (error) {
      console.error('Error loading payments:', error);
      showError('Failed to load payments');
    } finally {
      setLoading(false);
    }
  };

  const handleRefund = async () => {
    if (!refundModal.payment) return;

    const amount = parseFloat(refundAmount);
    if (isNaN(amount) || amount <= 0) {
      showError('Please enter a valid refund amount');
      return;
    }

    if (amount > refundModal.payment.amount) {
      showError('Refund amount cannot exceed payment amount');
      return;
    }

    try {
      await paymentService.refundPayment(refundModal.payment.id, {
        refund_amount: amount,
        reason: 'Admin refund',
      });
      showSuccess('Refund processed successfully');
      setRefundModal({ isOpen: false, payment: null });
      setRefundAmount('');
      loadPayments();
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to process refund';
      showError(errorMessage);
    }
  };

  const handleVoid = async (payment) => {
    if (!window.confirm(`Are you sure you want to void payment #${payment.id}?`)) {
      return;
    }

    try {
      await paymentService.voidPayment(payment.id);
      showSuccess('Payment voided successfully');
      loadPayments();
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to void payment';
      showError(errorMessage);
    }
  };

  const getPaymentStatusBadge = (status) => {
    const statusMap = {
      completed: { label: 'Completed', class: 'status-completed' },
      pending: { label: 'Pending', class: 'status-pending' },
      failed: { label: 'Failed', class: 'status-failed' },
      refunded: { label: 'Refunded', class: 'status-refunded' },
      voided: { label: 'Voided', class: 'status-voided' },
    };
    const statusInfo = statusMap[status] || { label: status, class: 'status-unknown' };
    return <span className={`badge ${statusInfo.class}`}>{statusInfo.label}</span>;
  };

  const columns = [
    {
      key: 'id',
      header: 'Payment ID',
      render: (value) => <div className="payment-id">#{value}</div>,
    },
    {
      key: 'order_id',
      header: 'Order ID',
      render: (value) => (
        <Button
          size="small"
          variant="link"
          onClick={() => navigate(`/orders/${value}`)}
        >
          #{value}
        </Button>
      ),
    },
    {
      key: 'amount',
      header: 'Amount',
      render: (value) => <div className="amount">{formatCurrency(value)}</div>,
    },
    {
      key: 'payment_method',
      header: 'Payment Method',
      render: (value) => value || '-',
    },
    {
      key: 'status',
      header: 'Status',
      render: (value) => getPaymentStatusBadge(value),
    },
    {
      key: 'created_at',
      header: 'Date',
      render: (value) => formatDate(value, 'short'),
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '200px',
      render: (_, row) => (
        <div className="table-actions">
          {row.status === 'completed' && (
            <Button
              size="small"
              variant="outline"
              onClick={() => {
                setRefundModal({ isOpen: true, payment: row });
                setRefundAmount(row.amount.toString());
              }}
            >
              Refund
            </Button>
          )}
          {row.status === 'pending' && (
            <Button
              size="small"
              variant="danger"
              onClick={() => handleVoid(row)}
            >
              Void
            </Button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="payments-list">
      <div className="page-header">
        <h1 className="page-title">Payment History</h1>
        <Button onClick={loadPayments} variant="outline">
          Refresh
        </Button>
      </div>

      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search by order ID..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="search-input"
          />
          <Select
            placeholder="All Methods"
            value={filters.payment_method}
            onChange={(e) => setFilters({ ...filters, payment_method: e.target.value })}
            options={[
              { value: '', label: 'All Methods' },
              { value: 'cash', label: 'Cash' },
              { value: 'card', label: 'Card' },
              { value: 'mobile', label: 'Mobile Payment' },
            ]}
          />
          <Select
            placeholder="All Status"
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            options={[
              { value: '', label: 'All Status' },
              { value: 'completed', label: 'Completed' },
              { value: 'pending', label: 'Pending' },
              { value: 'failed', label: 'Failed' },
              { value: 'refunded', label: 'Refunded' },
              { value: 'voided', label: 'Voided' },
            ]}
          />
        </div>

        {loading ? (
          <Loading message="Loading payments..." />
        ) : (
          <Table
            columns={columns}
            data={payments}
            emptyMessage="No payments found"
          />
        )}
      </Card>

      <Modal
        isOpen={refundModal.isOpen}
        onClose={() => {
          setRefundModal({ isOpen: false, payment: null });
          setRefundAmount('');
        }}
        title="Process Refund"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => {
                setRefundModal({ isOpen: false, payment: null });
                setRefundAmount('');
              }}
            >
              Cancel
            </Button>
            <Button onClick={handleRefund}>
              Process Refund
            </Button>
          </>
        }
      >
        {refundModal.payment && (
          <div className="refund-form">
            <div className="refund-info">
              <p><strong>Payment ID:</strong> #{refundModal.payment.id}</p>
              <p><strong>Order ID:</strong> #{refundModal.payment.order_id}</p>
              <p><strong>Original Amount:</strong> {formatCurrency(refundModal.payment.amount)}</p>
            </div>
            <Input
              label="Refund Amount"
              type="number"
              step="0.01"
              min="0"
              max={refundModal.payment.amount}
              value={refundAmount}
              onChange={(e) => setRefundAmount(e.target.value)}
              required
              helperText={`Maximum refund: ${formatCurrency(refundModal.payment.amount)}`}
            />
          </div>
        )}
      </Modal>
    </div>
  );
};

export default PaymentsList;
