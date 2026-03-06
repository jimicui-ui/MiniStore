import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { useLanguage } from '../context/LanguageContext';
import { orderService } from '../services/orders';
import { fulfillmentService } from '../services/fulfillment';
import { orderItemService } from '../services/orderItems';
import { formatDate, formatMoney } from '../utils/formatting';
import './OrderDetail.css';

const OrderDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const { language } = useLanguage();

  const [order, setOrder] = useState(null);
  const [fulfillmentTask, setFulfillmentTask] = useState(null);
  const [statusHistory, setStatusHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(null);
  const [showReassignModal, setShowReassignModal] = useState(false);
  const [showCancelModal, setShowCancelModal] = useState(false);

  useEffect(() => {
    loadOrder();
  }, [id, language]);

  const loadOrder = async () => {
    setLoading(true);
    try {
      const [orderData, history, task] = await Promise.all([
        orderService.getOrder(id, language),
        orderService.getStatusHistory(id).catch(() => []),
        fulfillmentService.getTaskByOrderId(id).catch(() => null),
      ]);
      setOrder(orderData);
      setStatusHistory(Array.isArray(history) ? history : []);
      setFulfillmentTask(task);
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to load order');
    } finally {
      setLoading(false);
    }
  };

  const handleItemStatusChange = async (itemId, newStatus) => {
    setUpdating(`item-${itemId}`);
    try {
      await orderItemService.updateItemStatus(itemId, newStatus);
      showSuccess('Item status updated');
      loadOrder();
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to update item status');
    } finally {
      setUpdating(null);
    }
  };

  const handleMarkWorking = async () => {
    setUpdating('mark-working');
    try {
      await fulfillmentService.startFulfillment(order.id);
      showSuccess('Order marked as working');
      loadOrder();
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to mark order as working');
    } finally {
      setUpdating(null);
    }
  };

  const handleComplete = async () => {
    if (!window.confirm('Mark this order as completed? Customer has picked up.')) return;
    
    try {
      if (!fulfillmentTask) {
        showError('Fulfillment task not found');
        return;
      }
      await fulfillmentService.completeTask(fulfillmentTask.id);
      showSuccess('Order marked as completed');
      navigate('/queue');
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to complete order');
    }
  };

  const handleCancel = async () => {
    if (!window.confirm('Cancel this fulfillment task? This action cannot be undone.')) return;
    
    try {
      if (!fulfillmentTask) {
        showError('Fulfillment task not found');
        return;
      }
      await fulfillmentService.cancelTask(fulfillmentTask.id);
      showSuccess('Fulfillment task cancelled');
      loadOrder();
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to cancel task');
    }
  };

  const handleReassign = async (userId) => {
    try {
      if (!fulfillmentTask) {
        showError('Fulfillment task not found');
        return;
      }
      await fulfillmentService.reassignTask(fulfillmentTask.id, userId);
      showSuccess('Order reassigned');
      setShowReassignModal(false);
      loadOrder();
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to reassign order');
    }
  };

  if (loading) {
    return <div className="order-detail-loading">Loading order...</div>;
  }

  if (!order) {
    return (
      <div className="order-detail-error">
        <p>Order not found</p>
        <Link to="/queue">Back to Queue</Link>
      </div>
    );
  }

  return (
    <div className="order-detail-page">
      <div className="order-detail-header">
        <h1>Order #{order.order_number || order.id}</h1>
        <Link to="/queue" className="btn-back">← Back to Queue</Link>
      </div>

      <div className="order-detail-content">
        <div className="order-info-section">
          <h2>Order Information</h2>
          <div className="info-grid">
            <div>
              <strong>Order status:</strong> <span className={`status-badge status-${order.status?.toLowerCase().replace(' ', '-')}`}>{order.status}</span>
            </div>
            <div>
              <strong>Payment status:</strong> <span className={`status-badge payment-status payment-${(order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid'))}`}>
                {(order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid'))}
              </span>
            </div>
            <div><strong>Type:</strong> {order.order_type}</div>
            <div><strong>Created:</strong> {formatDate(order.created_at)}</div>
            {order.table_id && <div><strong>Table:</strong> {order.table_id}</div>}
            {(order.customer_name || order.customer_phone || order.customer_email) && (
              <div>
                <strong>Customer:</strong> {order.customer_name || ''}
                {order.customer_phone && ` • ${order.customer_phone}`}
                {order.customer_email && ` • ${order.customer_email}`}
              </div>
            )}
          </div>

          {order.notes && (
            <div className="order-notes-section">
              <strong>Order Notes:</strong>
              <p>{order.notes}</p>
            </div>
          )}

          {statusHistory.length > 0 && (
            <div className="status-history-section">
              <h3>Status History</h3>
              <ul>
                {statusHistory.map((entry, idx) => (
                  <li key={idx}>
                    {entry.status} - {formatDate(entry.created_at)}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="order-items-section">
          <h2>Items</h2>
          <ul className="items-list">
            {(order.items || []).map((item) => (
              <li key={item.id} className="item-detail">
                <div className="item-header">
                  <span className="item-name">{item.product_name_snapshot} × {item.quantity}</span>
                  <select
                    value={item.status || 'pending'}
                    onChange={(e) => handleItemStatusChange(item.id, e.target.value)}
                    disabled={updating === `item-${item.id}`}
                    className="item-status-select"
                  >
                    <option value="pending">Placed order</option>
                    <option value="start_making">Preparing</option>
                    <option value="ready_for_pickup">Ready for pickup</option>
                  </select>
                </div>
                {item.notes && <div className="item-notes">Note: {item.notes}</div>}
                {item.options && item.options.length > 0 && (
                  <div className="item-modifiers">
                    {item.options.map((opt, idx) => (
                      <span key={idx}>{opt.option_name_snapshot}: {opt.value_name_snapshot}</span>
                    )).join(', ')}
                  </div>
                )}
                {item.prep_station && <div className="item-station">Station: {item.prep_station}</div>}
                {/* Item timestamps */}
                {item.started_at && (
                  <div className="item-timestamp">Started: {formatDate(item.started_at)}</div>
                )}
                {item.completed_at && (
                  <div className="item-timestamp">Completed: {formatDate(item.completed_at)}</div>
                )}
                {item.ready_at && (
                  <div className="item-timestamp">Ready: {formatDate(item.ready_at)}</div>
                )}
              </li>
            ))}
          </ul>
        </div>

        <div className="order-pricing-section">
          <h2>Pricing (Reference Only)</h2>
          <div className="pricing-details">
            <div><strong>Subtotal:</strong> {formatMoney(order.subtotal_amount || order.subtotal || 0)}</div>
            {(order.discount_amount || 0) > 0 && <div><strong>Discount:</strong> -{formatMoney(order.discount_amount)}</div>}
            <div><strong>Tax:</strong> {formatMoney(order.tax_amount || 0)}</div>
            <div className="total"><strong>Total:</strong> {formatMoney(order.total_amount || order.total || 0)}</div>
          </div>
        </div>

        {fulfillmentTask && (
          <div className="fulfillment-task-section">
            <h2>Fulfillment Task</h2>
            <div className="info-grid">
              <div><strong>Task Status:</strong> {fulfillmentTask.status}</div>
              {fulfillmentTask.assigned_to_user_id && (
                <div><strong>Assigned To:</strong> {fulfillmentTask.assigned_user?.display_name || `User #${fulfillmentTask.assigned_to_user_id}`}</div>
              )}
              {fulfillmentTask.started_at && (
                <div><strong>Started:</strong> {formatDate(fulfillmentTask.started_at)}</div>
              )}
            </div>
          </div>
        )}

        <div className="order-actions">
          {order.status === 'New' && (
            <button onClick={handleMarkWorking} disabled={updating === 'mark-working'} className="btn-primary">
              {updating === 'mark-working' ? 'Marking...' : 'Mark Working'}
            </button>
          )}
          {fulfillmentTask && fulfillmentTask.status !== 'cancelled' && fulfillmentTask.status !== 'completed' && (
            <>
              <button onClick={() => setShowReassignModal(true)} className="btn-secondary">
                Reassign
              </button>
              <button onClick={() => setShowCancelModal(true)} className="btn-danger">
                Cancel Task
              </button>
            </>
          )}
          {order.status === 'Paid' && (
            <button onClick={handleComplete} className="btn-success">
              Complete Order
            </button>
          )}
        </div>

        {showReassignModal && (
          <div className="modal-overlay" onClick={() => setShowReassignModal(false)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <h3>Reassign Order</h3>
              <p>Reassignment feature requires user list. For now, reassign to current user?</p>
              <div className="modal-actions">
                <button onClick={() => handleReassign(null)} className="btn-primary">
                  Reassign to Me
                </button>
                <button onClick={() => setShowReassignModal(false)} className="btn-secondary">
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}

        {showCancelModal && (
          <div className="modal-overlay" onClick={() => setShowCancelModal(false)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <h3>Cancel Fulfillment Task</h3>
              <p>Are you sure you want to cancel this fulfillment task? This action cannot be undone.</p>
              <div className="modal-actions">
                <button onClick={handleCancel} className="btn-danger">
                  Cancel Task
                </button>
                <button onClick={() => setShowCancelModal(false)} className="btn-secondary">
                  No, Keep It
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default OrderDetail;
