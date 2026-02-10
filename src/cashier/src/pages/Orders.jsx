import React, { useState, useEffect, useCallback } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { useToast } from '../context/ToastContext';
import { orderService } from '../services/orders';
import { formatMoney, formatDate } from '../utils/formatting';
import './Orders.css';

const STATUSES = ['', 'New', 'Preparing', 'Pending for Bill', 'Paid', 'Completed', 'Cancelled', 'Done'];

const QUICK_STATUS = [
  { value: '', label: 'All' },
  { value: 'Pending for Bill', label: 'Unpaid' },
  { value: 'Paid', label: 'Paid' },
];

const todayStr = () => {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
};

const Orders = () => {
  const { user } = useAuth();
  const { language } = useLanguage();
  const { showError, showSuccess } = useToast();
  const [searchParams] = useSearchParams();
  const storeId = user?.store_id;

  const [list, setList] = useState([]);
  const [pagination, setPagination] = useState({});
  const [loading, setLoading] = useState(true);
  const [status, setStatus] = useState('');
  const [from, setFrom] = useState(todayStr());
  const [to, setTo] = useState(todayStr());
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);

  useEffect(() => {
    setStatus(searchParams.get('status') || '');
    setPage(1);
  }, [searchParams]);

  const load = useCallback(async () => {
    if (!storeId) return;
    setLoading(true);
    try {
      const params = { store_id: storeId, status: status || undefined, page, limit: 20 };
      // Start of day 00:00:00 and end of day 23:59:59 in store TZ so the search covers the whole day
      if (from) params.date_from = from;
      if (to) params.date_to = to;
      if (search && search.trim()) params.search = search.trim();
      const res = await orderService.list(params);
      setList(Array.isArray(res) ? res : (res?.data ?? []));
      setPagination(res?.pagination ?? {});
    } catch (e) {
      showError(e.response?.data?.error?.message || e.message || 'Failed to load orders');
    } finally {
      setLoading(false);
    }
  }, [storeId, status, from, to, search, page, showError]);

  useEffect(() => { load(); }, [load]);

  if (!storeId) return <div className="orders-loading">Loading...</div>;

  return (
    <div className="orders-page">
      <h1 className="page-title">Orders</h1>
      <div className="orders-toolbar">
        <label className="orders-toolbar-label">Status</label>
        <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}>
          {STATUSES.map((s) => (
            <option key={s || '_'} value={s}>{s || 'All'}</option>
          ))}
        </select>
        <label className="orders-toolbar-label">From</label>
        <input type="date" value={from} onChange={(e) => { setFrom(e.target.value); setPage(1); }} className="orders-filter" aria-label="From date" />
        <label className="orders-toolbar-label">To</label>
        <input type="date" value={to} onChange={(e) => { setTo(e.target.value); setPage(1); }} className="orders-filter" aria-label="To date" />
        <input type="text" value={search} onChange={(e) => { setSearch(e.target.value); setPage(1); }} placeholder="Order # or customer" className="orders-search" />
      </div>
      {loading ? (
        <div className="orders-loading">Loading...</div>
      ) : (
        <div className="orders-list">
          {list.length === 0 && <p className="orders-empty">No orders found.</p>}
          {list.map((o) => {
            const paymentStatus = o.payment_status ?? (['Paid', 'Completed', 'Done'].includes(o.status) ? 'paid' : 'unpaid');
            return (
            <div key={o.id} className={`order-card-wrapper ${o.status === 'Pending for Bill' ? 'pending-bill' : ''}`}>
              <Link to={`/orders/${o.id}`} className="order-card">
                <div className="order-card-top">
                  <span className="order-num">{o.order_number}</span>
                  <div className="order-card-badges">
                    <span className={`order-status status-${(o.status || '').toLowerCase().replace(/\s/g, '-')}`} title="Order status">{o.status}</span>
                    <span className={`payment-status payment-${paymentStatus}`} title="Payment status">{paymentStatus === 'unpaid' ? 'Unpaid' : paymentStatus === 'paid' ? 'Paid' : paymentStatus === 'partial' ? 'Partial' : paymentStatus === 'refunded' ? 'Refunded' : paymentStatus}</span>
                  </div>
                </div>
                <div className="order-card-meta">
                  <span>{formatDate(o.created_at)}</span>
                  <span>{formatMoney(o.total_amount)}</span>
                </div>
                {o.customer_name && <div className="order-card-customer">{o.customer_name}</div>}
              </Link>
              {(o.status === 'Paid' || o.status === 'Pending for Bill' || o.status === 'Done' || o.status === 'Completed') && (
                <button type="button" className="order-card-reprint" onClick={(e) => handleReprint(e, o.id)} title="Reprint receipt">
                  Reprint
                </button>
              )}
            </div>
          );})}
        </div>
      )}
      {(pagination.has_prev || pagination.has_next) && (
        <div className="orders-pagination">
          <button type="button" disabled={!pagination.has_prev} onClick={() => setPage((p) => p - 1)}>Previous</button>
          <span>Page {pagination.page ?? page} of {pagination.total_pages ?? 1}</span>
          <button type="button" disabled={!pagination.has_next} onClick={() => setPage((p) => p + 1)}>Next</button>
        </div>
      )}
    </div>
  );
};

export default Orders;
