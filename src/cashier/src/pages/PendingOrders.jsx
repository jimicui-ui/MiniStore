import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { orderService } from '../services/orders';
import { storeService } from '../services/stores';
import { formatDate, formatTime } from '../utils/formatting';
import { ORDER_TYPE_LABEL, ITEM_STATUS_OPTIONS, PAYMENT_STATUS_LABEL } from '@shared/orderItemStatus';
import './PendingOrders.css';

/** Order status options for dropdown. "Paid" is not an order status—payment is shown in Payment status. */
const ORDER_STATUS_OPTS = ['New', 'Preparing', 'Pending for Bill', 'Done'];
const ITEM_STATUS_OPTS = ITEM_STATUS_OPTIONS;
const PENDING_ONLY = ['New', 'Preparing', 'Pending for Bill', 'Paid'];
/** Statuses that must never appear on Pending Orders (excluded from list and API). */
const EXCLUDED_FROM_PENDING = ['Cancelled', 'Done', 'Completed'];

const PendingOrders = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id;

  const [list, setList] = useState([]);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  const [updating, setUpdating] = useState(null); // 'order-{id}' | 'item-{id}'
  const [lastRefresh, setLastRefresh] = useState(new Date());

  const load = useCallback(async () => {
    if (!storeId) return;
    setLoading(true);
    setLoadError(null);
    try {
      const [res, tabs] = await Promise.all([
        orderService.list({
          store_id: storeId,
          status_in: 'New,Preparing,Pending for Bill,Paid',
          include_items: true,
          limit: 50,
        }),
        storeService.getTables(storeId),
      ]);
      const raw = Array.isArray(res?.data) ? res.data : (res?.data ?? []);
      setList(raw.filter((o) => o.status && PENDING_ONLY.includes(o.status) && !EXCLUDED_FROM_PENDING.includes(o.status)));
      setTables(Array.isArray(tabs) ? tabs : []);
      setLastRefresh(new Date());
    } catch (e) {
      const msg = e.response?.data?.error?.message || e.message || 'Failed to load pending orders';
      setLoadError(msg);
      showError(msg);
    } finally {
      setLoading(false);
    }
  }, [storeId, showError]);

  useEffect(() => {
    load();
    // Auto-refresh every 10 seconds to get updates from BOH
    const interval = setInterval(load, 10000);
    return () => clearInterval(interval);
  }, [load]);

  const handleOrderStatusChange = async (orderId, newStatus) => {
    const key = `order-${orderId}`;
    setUpdating(key);
    try {
      await orderService.updateOrderStatus(orderId, newStatus);
      showSuccess('Order status updated');
      load();
    } catch (e) {
      showError(e.response?.data?.error?.message || e.message || 'Failed to update order status');
    } finally {
      setUpdating(null);
    }
  };

  const handleItemStatusChange = async (orderId, itemId, newStatus) => {
    const key = `item-${itemId}`;
    setUpdating(key);
    try {
      await orderService.updateItemStatus(orderId, itemId, newStatus);
      showSuccess('Item status updated');
      load();
    } catch (e) {
      showError(e.response?.data?.error?.message || e.message || 'Failed to update item status');
    } finally {
      setUpdating(null);
    }
  };

  if (!storeId) return <div className="pending-orders-loading">Loading...</div>;

  const handleRefresh = () => {
    load();
  };

  return (
    <div className="pending-orders-page">
      <div className="pending-orders-header-row">
        <h1 className="page-title pending-orders-title">Pending Orders</h1>
        <div className="pending-orders-header-actions">
          <span className="pending-orders-updated" aria-live="polite" title="Last time the list was refreshed">
            Last updated: {formatTime(lastRefresh)}
          </span>
          <button
            type="button"
            onClick={handleRefresh}
            disabled={loading}
            className="btn-refresh-pending"
          >
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>
      <p className="pending-orders-intro">Update item and order status. When an order is <strong>Pending for Bill</strong>, use <strong>Pay</strong> to process payment. When <strong>Payment status</strong> is Paid, set order status to <strong>Done</strong> when fully served—the order will then be removed from this list.</p>
      <p style={{ fontSize: '0.875rem', color: '#6b7280', marginTop: '0.5rem', marginBottom: '1rem' }}>
        This page auto-refreshes every 10 seconds to show updates from Back of House.
      </p>

      {loadError ? (
        <div className="pending-orders-error">
          <p>Could not load pending orders.</p>
          <p className="pending-orders-error-message">{loadError}</p>
          <button type="button" onClick={handleRefresh} className="btn-refresh-pending">
            Retry
          </button>
        </div>
      ) : loading ? (
        <div className="pending-orders-loading">Loading...</div>
      ) : (
        <div className="pending-orders-grid">
          {list.length === 0 && <p className="pending-orders-empty">No pending orders.</p>}
          {list.map((o) => (
            <div key={o.id} className="pending-order-card">
              <div className="pending-order-header">
                <span className="pending-order-num">Order #{o.order_number || o.id}</span>
                <span className="pending-order-time">Order place time: {formatDate(o.created_at)}</span>
                <span className="pending-order-type">Order type: {ORDER_TYPE_LABEL[o.order_type] || o.order_type}</span>
                {o.order_type === 'dine-in' && o.table_id != null && (
                  <span className="pending-order-table">Table: {tables.find((t) => t.id === o.table_id)?.name_or_number || `#${o.table_id}`}</span>
                )}
              </div>

              <ul className="pending-order-items">
                {(o.items || []).map((i) => (
                  <li key={i.id} className="pending-item-row">
                    <span className="pending-item-name">{i.product_name_snapshot} × {i.quantity}</span>
                    <select
                      className="pending-item-status-select"
                      value={i.status || 'pending'}
                      onChange={(e) => handleItemStatusChange(o.id, i.id, e.target.value)}
                      disabled={updating === `item-${i.id}`}
                      aria-label={`Item status: ${i.product_name_snapshot}`}
                    >
                      {ITEM_STATUS_OPTS.map((opt) => (
                        <option key={opt.value} value={opt.value}>{opt.label}</option>
                      ))}
                    </select>
                  </li>
                ))}
              </ul>

              <div className="pending-order-footer">
                <div className="pending-order-status-row">
                  <label>Order status:</label>
                  <select
                    className="pending-order-status-select"
                    value={o.status === 'Paid' ? 'New' : (o.status || 'New')}
                    onChange={(e) => handleOrderStatusChange(o.id, e.target.value)}
                    disabled={updating === `order-${o.id}`}
                    aria-label="Order status"
                  >
                    {ORDER_STATUS_OPTS.map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>
                <div className="pending-order-payment-row">
                  <label>Payment status:</label>
                  <span className={`pending-payment-badge payment-${(o.payment_status ?? (['Paid', 'Completed', 'Done'].includes(o.status) ? 'paid' : 'unpaid'))}`}>
                    {PAYMENT_STATUS_LABEL[o.payment_status ?? (['Paid', 'Completed', 'Done'].includes(o.status) ? 'paid' : 'unpaid')] ?? 'Unpaid' ?? 'Unpaid'}
                  </span>
                </div>

                {o.status === 'Pending for Bill' && (
                  <Link to={`/orders/${o.id}`} className="btn-pay-pending">Pay</Link>
                )}
                {(o.payment_status === 'paid' || o.status === 'Paid') && o.status !== 'Pending for Bill' && (
                  <Link to={`/orders/${o.id}`} className="btn-view-pending">View</Link>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default PendingOrders;
