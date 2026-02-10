import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { orderService } from '../../services/orders';
import { formatCurrency, formatDate, formatTime } from '../../utils/formatting';
import { ORDER_STATUS, ORDER_TYPE } from '../../utils/constants';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Select from '../../components/common/Select';
import Card from '../../components/common/Card';
import './OrderDetails.css';

const OrderDetails = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [statusModal, setStatusModal] = useState({ isOpen: false, newStatus: '' });
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    loadOrder();
  }, [id]);

  const loadOrder = async () => {
    setLoading(true);
    try {
      const orderData = await orderService.getOrder(id);
      setOrder(orderData);
    } catch (error) {
      console.error('Error loading order:', error);
      showError('Failed to load order');
      navigate('/orders');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusUpdate = async () => {
    if (!statusModal.newStatus) return;

    setUpdating(true);
    try {
      await orderService.updateOrderStatus(id, statusModal.newStatus);
      showSuccess('Order status updated successfully');
      setStatusModal({ isOpen: false, newStatus: '' });
      loadOrder();
    } catch (error) {
      showError('Failed to update order status');
    } finally {
      setUpdating(false);
    }
  };

  const handleCancelOrder = async () => {
    if (!window.confirm('Are you sure you want to cancel this order?')) {
      return;
    }

    setUpdating(true);
    try {
      await orderService.cancelOrder(id);
      showSuccess('Order cancelled successfully');
      navigate('/orders');
    } catch (error) {
      showError('Failed to cancel order');
    } finally {
      setUpdating(false);
    }
  };

  const handleGenerateReceipt = async () => {
    try {
      const response = await orderService.getReceipt(id, { format: 'html' });
      
      // Handle different response formats
      let receiptContent;
      if (typeof response === 'string') {
        receiptContent = response;
      } else if (response.data) {
        receiptContent = typeof response.data === 'string' ? response.data : JSON.stringify(response.data);
      } else {
        receiptContent = response;
      }
      
      // Create a blob from the response
      const blob = new Blob([receiptContent], { type: 'text/html' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `receipt_${order.order_number}_${Date.now()}.html`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      
      showSuccess('Receipt generated successfully');
    } catch (error) {
      console.error('Error generating receipt:', error);
      showError('Failed to generate receipt');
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

  const getOrderTypeLabel = (type) => {
    const labels = {
      [ORDER_TYPE.DINE_IN]: '🍽️ Dine-in',
      [ORDER_TYPE.TAKEAWAY]: '🥡 Takeaway',
      [ORDER_TYPE.WALK_IN]: '🚶 Walk-in',
    };
    return labels[type] || type;
  };

  if (loading) {
    return <Loading fullScreen message="Loading order details..." />;
  }

  if (!order) {
    return <div>Order not found</div>;
  }

  return (
    <div className="order-details">
      <div className="page-header">
        <div>
          <Button variant="outline" onClick={() => navigate('/orders')}>
            ← Back to Orders
          </Button>
          <h1 className="page-title">Order {order.order_number}</h1>
        </div>
        <div className="header-actions">
          <Button
            variant="outline"
            onClick={handleGenerateReceipt}
          >
            📄 Generate Receipt
          </Button>
          <Button
            variant="outline"
            onClick={() => setStatusModal({ isOpen: true, newStatus: order.status })}
          >
            Update Status
          </Button>
          {order.status !== ORDER_STATUS.CANCELLED && order.status !== ORDER_STATUS.COMPLETED && order.status !== ORDER_STATUS.DONE && (
            <Button variant="danger" onClick={handleCancelOrder} disabled={updating}>
              Cancel Order
            </Button>
          )}
        </div>
      </div>

      <div className="order-details-grid">
        {/* Order Information */}
        <Card title="Order Information">
          <div className="info-grid">
            <div className="info-item">
              <label>Order Number</label>
              <div className="info-value">{order.order_number}</div>
            </div>
            <div className="info-item">
              <label>Order status</label>
              <div>
                <span className={`badge ${getStatusBadgeClass(order.status)}`}>
                  {order.status}
                </span>
              </div>
            </div>
            <div className="info-item">
              <label>Payment status</label>
              <div>
                <span className={`badge ${getPaymentStatusBadgeClass(order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid'))}`}>
                  {PAYMENT_LABEL[order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid')] ?? 'Unpaid'}
                </span>
              </div>
            </div>
            <div className="info-item">
              <label>Order Type</label>
              <div className="info-value">{getOrderTypeLabel(order.order_type)}</div>
            </div>
            <div className="info-item">
              <label>Date & Time</label>
              <div className="info-value">
                {formatDate(order.created_at, 'medium')} at {formatTime(order.created_at)}
              </div>
            </div>
            {order.table_id && (
              <div className="info-item">
                <label>Table</label>
                <div className="info-value">{order.table_name || `Table ${order.table_id}`}</div>
              </div>
            )}
            {order.customer_name && (
              <div className="info-item">
                <label>Customer Name</label>
                <div className="info-value">{order.customer_name}</div>
              </div>
            )}
            {order.customer_email && (
              <div className="info-item">
                <label>Customer Email</label>
                <div className="info-value">{order.customer_email}</div>
              </div>
            )}
            {order.customer_phone && (
              <div className="info-item">
                <label>Customer Phone</label>
                <div className="info-value">{order.customer_phone}</div>
              </div>
            )}
            {order.notes && (
              <div className="info-item full-width">
                <label>Notes</label>
                <div className="info-value">{order.notes}</div>
              </div>
            )}
          </div>
        </Card>

        {/* Order Items */}
        <Card title="Order Items">
          <div className="order-items">
            {order.items && order.items.length > 0 ? (
              <table className="items-table">
                <thead>
                  <tr>
                    <th>Item</th>
                    <th>Options</th>
                    <th>Qty</th>
                    <th>Price</th>
                    <th>Total</th>
                  </tr>
                </thead>
                <tbody>
                  {order.items.map((item) => (
                    <tr key={item.id}>
                      <td>
                        <div className="item-name">{item.product_name_snapshot}</div>
                        {item.notes && (
                          <div className="item-notes">Note: {item.notes}</div>
                        )}
                      </td>
                      <td>
                        {item.options && item.options.length > 0 ? (
                          <div className="item-options">
                            {item.options.map((opt, idx) => (
                              <div key={idx} className="option-item">
                                {opt.option_name_snapshot}: {opt.value_name_snapshot}
                                {opt.price_delta > 0 && (
                                  <span className="option-price">
                                    (+{formatCurrency(opt.price_delta)})
                                  </span>
                                )}
                              </div>
                            ))}
                          </div>
                        ) : (
                          <span className="text-muted">No options</span>
                        )}
                      </td>
                      <td>{item.quantity}</td>
                      <td>{formatCurrency(item.unit_price)}</td>
                      <td className="item-total">{formatCurrency(item.line_total)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p className="empty-message">No items in this order</p>
            )}
          </div>
        </Card>

        {/* Pricing Summary */}
        <Card title="Pricing Summary">
          <div className="pricing-summary">
            <div className="pricing-row">
              <span>Subtotal</span>
              <span>{formatCurrency(order.subtotal_amount)}</span>
            </div>
            {order.discount_amount > 0 && (
              <div className="pricing-row discount">
                <span>Discount</span>
                <span>-{formatCurrency(order.discount_amount)}</span>
              </div>
            )}
            {order.tax_amount > 0 && (
              <div className="pricing-row">
                <span>Tax</span>
                <span>{formatCurrency(order.tax_amount)}</span>
              </div>
            )}
            <div className="pricing-row total">
              <span>Total</span>
              <span>{formatCurrency(order.total_amount)}</span>
            </div>
          </div>
        </Card>
      </div>

      {/* Status Update Modal */}
      <Modal
        isOpen={statusModal.isOpen}
        onClose={() => setStatusModal({ isOpen: false, newStatus: '' })}
        title="Update Order Status"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setStatusModal({ isOpen: false, newStatus: '' })}
            >
              Cancel
            </Button>
            <Button
              onClick={handleStatusUpdate}
              disabled={updating || !statusModal.newStatus}
            >
              {updating ? 'Updating...' : 'Update Status'}
            </Button>
          </>
        }
      >
        <Select
          label="New Status"
          value={statusModal.newStatus}
          onChange={(e) => setStatusModal({ ...statusModal, newStatus: e.target.value })}
          options={[
            { value: ORDER_STATUS.NEW, label: ORDER_STATUS.NEW },
            { value: ORDER_STATUS.PREPARING, label: ORDER_STATUS.PREPARING },
            { value: ORDER_STATUS.PENDING_FOR_BILL, label: ORDER_STATUS.PENDING_FOR_BILL },
            { value: ORDER_STATUS.PAID, label: ORDER_STATUS.PAID },
            { value: ORDER_STATUS.COMPLETED, label: ORDER_STATUS.COMPLETED },
            { value: ORDER_STATUS.CANCELLED, label: ORDER_STATUS.CANCELLED },
            { value: ORDER_STATUS.DONE, label: ORDER_STATUS.DONE },
          ]}
        />
      </Modal>
    </div>
  );
};

export default OrderDetails;
