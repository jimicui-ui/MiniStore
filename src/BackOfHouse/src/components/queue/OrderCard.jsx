import React from 'react';
import { Link } from 'react-router-dom';
import { formatTime } from '../../utils/formatting';
import './OrderCard.css';

const ITEM_STATUS_OPTIONS = [
  { value: 'pending', label: 'Placed order' },
  { value: 'start_making', label: 'Preparing' },
  { value: 'ready_for_pickup', label: 'Ready for pickup' },
];

const ORDER_TYPE_LABEL = {
  'walk-in': 'Walk-in',
  'dine-in': 'Dine-in',
  'takeaway': 'Takeaway',
  'pickup': 'Pickup',
};

const PAYMENT_STATUS_LABEL = {
  unpaid: 'Unpaid',
  partial: 'Partial',
  paid: 'Paid',
  refunded: 'Refunded',
};

const OrderCard = ({ order, onMarkWorking, onItemStatusChange, updating }) => {
  const handleItemStatusChange = (itemId, newStatus) => {
    if (onItemStatusChange) {
      onItemStatusChange(itemId, newStatus);
    }
  };

  const handleMarkWorking = () => {
    if (onMarkWorking) {
      onMarkWorking(order.id);
    }
  };

  const isUpdating = updating === `order-${order.id}`;
  const allItemsReady = order.items?.every((item) => item.status === 'ready_for_pickup');
  const paymentStatus = order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid');
  // Show "New" for workflow when backend has "Paid" (e.g. place-with-paid) so BOH sees one order status + one payment status
  const orderStatusDisplay = order.status === 'Paid' ? 'New' : (order.status || 'New');

  return (
    <div className="order-card">
      <div className="order-card-header">
        <div className="order-header-top">
          <h3 className="order-number">Order #{order.order_number || order.id}</h3>
          <div className="order-badges">
            <span className={`order-status-badge status-${orderStatusDisplay?.toLowerCase().replace(' ', '-')}`} title="Order status">
              {orderStatusDisplay}
            </span>
            <span className={`payment-status-badge payment-${paymentStatus}`} title="Payment status">
              {PAYMENT_STATUS_LABEL[paymentStatus] ?? paymentStatus}
            </span>
          </div>
        </div>
        <div className="order-header-meta">
          <span className="order-time">{formatTime(order.created_at)}</span>
          <span className="order-type">{ORDER_TYPE_LABEL[order.order_type] || order.order_type}</span>
          {order.table_id && <span className="order-table">Table {order.table_id}</span>}
          {order.assigned_to_user_id && (
            <span className="order-assigned">
              Assigned: {order.assigned_user?.name || order.assigned_user?.display_name || `User #${order.assigned_to_user_id}`}
            </span>
          )}
        </div>
      </div>

      {order.notes && (
        <div className="order-notes">
          <strong>Notes:</strong> {order.notes}
        </div>
      )}

      {(order.customer_name || order.customer_phone || order.customer_email) && (
        <div className="order-customer">
          Customer: {order.customer_name || ''}
          {order.customer_phone && ` • ${order.customer_phone}`}
          {order.customer_email && ` • ${order.customer_email}`}
        </div>
      )}

      <ul className="order-items-list">
        {(order.items || []).map((item) => (
          <li key={item.id} className="order-item">
            <div className="item-info">
              <span className="item-name">
                {item.product_name_snapshot} × {item.quantity}
              </span>
              {item.product_description_snapshot && (
                <span className="item-description">{item.product_description_snapshot}</span>
              )}
              {item.notes && <span className="item-note">({item.notes})</span>}
              {item.prep_station && <span className="item-station">[{item.prep_station}]</span>}
              {/* Item timestamps for tracking */}
              {item.started_at && (
                <span className="item-timestamp" title={`Started: ${new Date(item.started_at).toLocaleString()}`}>
                  Started: {new Date(item.started_at).toLocaleTimeString()}
                </span>
              )}
              {item.completed_at && (
                <span className="item-timestamp" title={`Completed: ${new Date(item.completed_at).toLocaleString()}`}>
                  Completed: {new Date(item.completed_at).toLocaleTimeString()}
                </span>
              )}
              {item.ready_at && (
                <span className="item-timestamp" title={`Ready: ${new Date(item.ready_at).toLocaleString()}`}>
                  Ready: {new Date(item.ready_at).toLocaleTimeString()}
                </span>
              )}
            </div>
            {item.options && item.options.length > 0 && (
              <div className="item-modifiers">
                {item.options.map((opt, idx) => (
                  <span key={idx}>
                    {opt.option_name_snapshot}: {opt.value_name_snapshot}
                    {idx < item.options.length - 1 ? ', ' : ''}
                  </span>
                ))}
              </div>
            )}
            <select
              className="item-status-select"
              value={item.status || 'pending'}
              onChange={(e) => handleItemStatusChange(item.id, e.target.value)}
              disabled={updating === `item-${item.id}`}
              aria-label={`Item status: ${item.product_name_snapshot}`}
            >
              {ITEM_STATUS_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </li>
        ))}
      </ul>

      {allItemsReady && order.status !== 'Pending for Bill' && paymentStatus === 'unpaid' && (
        <div className="order-ready-notice">
          All items ready! Order will be updated to "Pending for Bill" automatically.
        </div>
      )}

      <div className="order-card-footer">
        {(order.status === 'New' || order.status === 'Paid') && (
          <button
            onClick={handleMarkWorking}
            disabled={isUpdating}
            className="btn-mark-working"
          >
            {isUpdating ? 'Marking...' : 'Mark Working'}
          </button>
        )}
        <Link to={`/orders/${order.id}`} className="btn-view-details">
          View Details
        </Link>
      </div>
    </div>
  );
};

export default OrderCard;
