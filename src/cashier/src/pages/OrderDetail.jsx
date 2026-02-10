import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { useToast } from '../context/ToastContext';
import { orderService } from '../services/orders';
import { paymentService } from '../services/payments';
import { productService } from '../services/products';
import { discountService } from '../services/discounts';
import { formatMoney, formatDate } from '../utils/formatting';
import './OrderDetail.css';

const MODIFIABLE = ['New', 'Preparing', 'Pending for Bill'];
const ITEM_STATUS_LABEL = { pending: 'Pending', start_making: 'Making', item_done: 'Done', ready_for_pickup: 'Ready' };

const OrderDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { language } = useLanguage();
  const { showSuccess, showError } = useToast();

  const [order, setOrder] = useState(null);
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [paying, setPaying] = useState(false);
  const [applyingDiscount, setApplyingDiscount] = useState(false);
  const [payMethod, setPayMethod] = useState('card');
  const [payAmount, setPayAmount] = useState('');
  const [payReference, setPayReference] = useState('');
  const [receiptPrinterWidth, setReceiptPrinterWidth] = useState(80);
  const [statusHistory, setStatusHistory] = useState([]);
  const [receiptHtml, setReceiptHtml] = useState('');
  const [showReceipt, setShowReceipt] = useState(false);
  const [refundModal, setRefundModal] = useState(null);
  const [voidModal, setVoidModal] = useState(null);
  const [updateOpen, setUpdateOpen] = useState(false);
  const [updateForm, setUpdateForm] = useState({ notes: '', customer_name: '', customer_phone: '', customer_email: '', discount_id: null });
  const [discounts, setDiscounts] = useState([]);
  const [cancelConfirm, setCancelConfirm] = useState(false);
  const [removeConfirm, setRemoveConfirm] = useState(null);
  const [editingItemId, setEditingItemId] = useState(null);
  const [editItemForm, setEditItemForm] = useState({ quantity: 1, notes: '', options: [] });
  const [editOptionsTouched, setEditOptionsTouched] = useState(false);
  const [editOptionsOpen, setEditOptionsOpen] = useState(false);
  const [editOptionsList, setEditOptionsList] = useState([]);
  const [editOptionsSelections, setEditOptionsSelections] = useState({});
  const [addItemsOpen, setAddItemsOpen] = useState(false);
  const [addItemsProducts, setAddItemsProducts] = useState([]);
  const [addItemsQty, setAddItemsQty] = useState({});
  const [addItemModal, setAddItemModal] = useState(null); // { product, options }
  const [addItemSelections, setAddItemSelections] = useState({});
  const [addItemQtyForModal, setAddItemQtyForModal] = useState(1);

  const load = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const [o, p] = await Promise.all([orderService.get(id), orderService.getPayments(id)]);
      setOrder(o);
      const paymentsList = Array.isArray(p) ? p : (p?.data ?? []);
      setPayments(paymentsList);
      const orderTotal = Number(o?.total_amount) || 0;
      const paidTotal = paymentsList.filter((x) => x.status === 'paid' || (String(x.status || '').startsWith('refunded'))).reduce((s, x) => s + (Number(x.amount) || 0), 0);
      setPayAmount(String(Math.max(0, orderTotal - paidTotal)));
      setUpdateForm({ notes: o?.notes || '', customer_name: o?.customer_name || '', customer_phone: o?.customer_phone || '', customer_email: o?.customer_email || '', discount_id: o?.discount_id ?? null });
      orderService.getStatusHistory(id).then((h) => setStatusHistory(Array.isArray(h) ? h : (h?.data ?? []))).catch(() => setStatusHistory([]));
    } catch (e) {
      showError(e.response?.data?.error?.message || e.message || 'Failed to load');
    } finally {
      setLoading(false);
    }
  }, [id, showError]);

  useEffect(() => { load(); }, [load]);

  const loadAddItemsProducts = useCallback(async () => {
    if (!user?.store_id) return;
    try {
      const r = await productService.list({ store_id: user.store_id, is_active: true, language, limit: 100 });
      setAddItemsProducts(Array.isArray(r) ? r : (r?.data ?? []));
    } catch (e) { showError(e.message || 'Failed to load products'); }
  }, [user?.store_id, language, showError]);

  const loadDiscounts = useCallback(async () => {
    if (!user?.store_id) return;
    try {
      const list = await discountService.list({ store_id: user.store_id, is_active: true });
      setDiscounts(Array.isArray(list) ? list : []);
    } catch (e) { showError(e?.message || 'Failed to load discounts'); }
  }, [user?.store_id, showError]);

  const handleUpdateOrder = async () => {
    try {
      await orderService.update(order.id, {
        notes: updateForm.notes || undefined,
        customer_name: updateForm.customer_name || undefined,
        customer_phone: updateForm.customer_phone || undefined,
        customer_email: updateForm.customer_email || undefined,
        discount_id: updateForm.discount_id ?? null,
      });
      showSuccess('Order updated');
      setUpdateOpen(false);
      load();
    } catch (e) { showError(e.response?.data?.error?.message || e.message || 'Update failed'); }
  };

  const handleCancel = async () => {
    try {
      await orderService.cancel(order.id);
      showSuccess('Order cancelled');
      setCancelConfirm(false);
      load();
    } catch (e) { showError(e.response?.data?.error?.message || e.message || 'Cancel failed'); }
  };

  const handleRemoveItem = async (itemId) => {
    try {
      await orderService.removeItem(order.id, itemId);
      showSuccess('Item removed');
      setRemoveConfirm(null);
      load();
    } catch (e) { showError(e.response?.data?.error?.message || e.message || 'Remove failed'); }
  };

  const startEditItem = (i) => { setEditingItemId(i.id); setEditItemForm({ quantity: i.quantity, notes: i.notes || '', options: [] }); setEditOptionsTouched(false); };
  const handleUpdateItem = async () => {
    if (!editingItemId) return;
    const q = parseInt(editItemForm.quantity, 10);
    if (!(q >= 1)) { showError('Quantity must be at least 1'); return; }
    const body = { quantity: q, notes: (editItemForm.notes || '').trim() };
    if (editOptionsTouched) body.options = (editItemForm.options || []).map((o) => ({ option_id: o.option_id, value_id: o.value_id, quantity: o.quantity || 1 }));
    try {
      await orderService.updateOrderItem(editingItemId, body);
      showSuccess('Item updated');
      setEditingItemId(null);
      setEditOptionsOpen(false);
      load();
    } catch (e) { showError(e.response?.data?.error?.message || e.message || 'Update failed'); }
  };
  const openEditOptions = async (item) => {
    try {
      const opts = await productService.getOptions(item.product_id, language);
      setEditOptionsList(opts || []);
      setEditOptionsSelections({});
      setEditOptionsOpen(true);
    } catch (_) { showError('Failed to load options'); }
  };
  const applyEditOptions = () => {
    const built = [];
    for (const opt of editOptionsList || []) {
      const sel = editOptionsSelections[opt.id];
      if (opt.selection_type === 'single' && sel) {
        const v = (opt.values || []).find((x) => x.id === sel);
        if (v) built.push({ option_id: opt.id, value_id: v.id, quantity: 1 });
      }
      if (opt.selection_type === 'multi' && Array.isArray(sel))
        for (const vId of sel) { const v = (opt.values || []).find((x) => x.id === vId); if (v) built.push({ option_id: opt.id, value_id: v.id, quantity: 1 }); }
    }
    const reqOk = (editOptionsList || []).every((opt) => {
      if (!opt.is_required) return true;
      const sel = editOptionsSelections[opt.id];
      if (opt.selection_type === 'single') return !!sel;
      return Array.isArray(sel) && sel.length >= (opt.min_select || 1);
    });
    if (reqOk) { setEditItemForm((f) => ({ ...f, options: built })); setEditOptionsTouched(true); setEditOptionsOpen(false); }
    else showError('Please select required options');
  };

  const handleAddItem = async (productId, qty, options = []) => {
    const num = parseInt(qty, 10) || 1;
    if (num < 1) return;
    const opts = (options || []).map((o) => ({ option_id: o.option_id, value_id: o.value_id, quantity: o.quantity || 1 }));
    try {
      await orderService.addItems(order.id, [{ product_id: productId, quantity: num, options: opts, notes: null }]);
      showSuccess('Items added');
      setAddItemModal(null);
      setAddItemSelections({});
      load();
    } catch (e) { showError(e.response?.data?.error?.message || e.message || 'Add failed'); }
  };

  const openReceiptPrint = async () => {
    try {
      const text = await orderService.getReceipt(order.id, { format: 'text', printer_width: receiptPrinterWidth, language });
      const w = window.open('', '_blank');
      if (w) { w.document.write('<pre style="font-size:12px;padding:1rem;white-space:pre-wrap;">' + (typeof text === 'string' ? text : '').replace(/</g, '&lt;') + '</pre>'); w.document.close(); w.print(); }
      showSuccess('Receipt sent to print');
    } catch (e) { showError(e.response?.data?.error?.message || e.message || 'Failed'); }
  };

  useEffect(() => { if (addItemsOpen && user?.store_id) loadAddItemsProducts(); }, [addItemsOpen, user?.store_id, loadAddItemsProducts]);
  useEffect(() => {
    if (!user?.store_id) return;
    if (updateOpen || order?.status === 'Pending for Bill' || id) loadDiscounts();
  }, [id, updateOpen, order?.status, user?.store_id, loadDiscounts]);

  useEffect(() => {
    const onKey = (e) => {
      if (e.key !== 'Escape') return;
      if (showReceipt) setShowReceipt(false);
      else if (refundModal) setRefundModal(null);
      else if (voidModal) setVoidModal(null);
      else if (addItemModal) { setAddItemModal(null); setAddItemSelections({}); }
      else if (editOptionsOpen) { setEditOptionsOpen(false); setEditOptionsSelections({}); }
      else if (cancelConfirm) setCancelConfirm(false);
      else if (removeConfirm != null) setRemoveConfirm(null);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [showReceipt, refundModal, voidModal, addItemModal, editOptionsOpen, cancelConfirm, removeConfirm]);

  const canModify = order && MODIFIABLE.includes(order.status);

  const handlePayment = async () => {
    const amt = parseFloat(payAmount);
    if (!order || !(amt > 0)) { showError('Enter a valid amount'); return; }
    setPaying(true);
    try {
      await orderService.createPayment(order.id, { method: payMethod, amount: amt, currency: 'USD', reference: (payReference || '').trim() || undefined });
      showSuccess('Payment recorded');
      setPayAmount('');
      setPayReference('');
      load();
    } catch (e) {
      showError(e.response?.data?.error?.message || e.response?.data?.detail || e.message || 'Payment failed');
    } finally {
      setPaying(false);
    }
  };

  const openReceipt = async () => {
    try {
      const html = await orderService.getReceipt(order.id, { format: 'html', language });
      setReceiptHtml(typeof html === 'string' ? html : '');
      setShowReceipt(true);
    } catch (e) {
      showError(e.response?.data?.error?.message || e.message || 'Failed to load receipt');
    }
  };

  const handleRefund = async (paymentId, amount, reason) => {
    try {
      await paymentService.refund(paymentId, { amount: String(amount), reason });
      showSuccess('Refund processed');
      setRefundModal(null);
      load();
    } catch (e) {
      showError(e.response?.data?.error?.message || e.response?.data?.detail || e.message || 'Refund failed');
    }
  };

  const handleVoid = async (paymentId, reason) => {
    try {
      await paymentService.void(paymentId, { reason });
      showSuccess('Payment voided');
      setVoidModal(null);
      load();
    } catch (e) {
      showError(e.response?.data?.error?.message || e.response?.data?.detail || e.message || 'Void failed');
    }
  };

  const handleApplyDiscountAtPayment = async (discountId) => {
    if (!order) return;
    setApplyingDiscount(true);
    try {
      await orderService.update(order.id, { discount_id: discountId == null ? null : discountId });
      showSuccess(discountId != null ? 'Discount applied' : 'Discount removed');
      load();
    } catch (e) {
      showError(e.response?.data?.error?.message || e.response?.data?.detail || e.message || 'Failed');
    } finally {
      setApplyingDiscount(false);
    }
  };

  if (loading && !order) return <div className="order-detail-loading">Loading...</div>;
  if (!order) return <div className="order-detail-loading">Order not found.</div>;

  const canPay = order.status === 'Pending for Bill';
  const paidTotal = payments.filter((p) => p.status === 'paid' || (p.status || '').startsWith('refunded')).reduce((s, p) => s + (Number(p.amount) || 0), 0);
  const orderTotal = Number(order.total_amount) || 0;
  const remaining = Math.max(0, orderTotal - paidTotal);

  return (
    <div className="order-detail">
      <div className="order-detail-header">
        <button type="button" className="btn-back" onClick={() => navigate('/orders')}>← Orders</button>
        <h1>{order.order_number}</h1>
        <div className="order-detail-badges">
          <span className={`order-detail-status status-${(order.status || '').toLowerCase().replace(/\s/g, '-')}`} title="Order status">{order.status}</span>
          <span className={`order-detail-payment-status payment-${order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid')}`} title="Payment status">
            {order.payment_status ?? (['Paid', 'Completed', 'Done'].includes(order.status) ? 'paid' : 'unpaid')}
          </span>
        </div>
      </div>

      <div className="order-detail-meta">
        <span>{formatDate(order.created_at)}</span>
        <span>·</span>
        <span>{order.order_type}</span>
        {order.table_id && <><span>·</span><span>Table {order.table_id}</span></>}
        {(order.customer_name || order.customer_phone || order.customer_email) && (
          <div className="order-detail-meta-line">Customer: {[order.customer_name, order.customer_phone, order.customer_email].filter(Boolean).join(' · ')}</div>
        )}
      </div>
      {order.notes && <div className="order-detail-notes"><strong>Notes:</strong> {order.notes}</div>}

      {statusHistory.length > 0 && (
        <div className="order-detail-section">
          <h3>Status history</h3>
          <ul className="status-history-list">
            {statusHistory.map((h, i) => (
              <li key={i}><span>{h.status}</span>{h.created_at && <span>{formatDate(h.created_at)}</span>}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="order-detail-items">
        <h3>Items</h3>
        <ul>
          {(order.items || []).map((i) => (
            <li key={i.id} className="order-item-row">
              {editingItemId === i.id ? (
                <div className="item-edit-inline">
                  <input type="number" min={1} value={editItemForm.quantity} onChange={(e) => setEditItemForm({ ...editItemForm, quantity: e.target.value })} className="edit-qty" />
                  <input type="text" value={editItemForm.notes} onChange={(e) => setEditItemForm({ ...editItemForm, notes: e.target.value })} placeholder="Item note" className="edit-notes" />
                  <button type="button" className="btn-sm" onClick={() => openEditOptions(i)}>Options</button>
                  <button type="button" className="btn-sm" onClick={handleUpdateItem}>Save</button>
                  <button type="button" className="btn-sm" onClick={() => { setEditingItemId(null); setEditOptionsOpen(false); }}>Cancel</button>
                </div>
              ) : (
                <>
                  <div className="item-main">
                    <span>{i.product_name_snapshot} × {i.quantity}</span>
                    <span className="item-status-badge" data-status={i.status}>{ITEM_STATUS_LABEL[i.status] || i.status}</span>
                  </div>
                  <div className="item-sub">
                    <span>{formatMoney(i.line_total)}</span>
                    {canModify && (
                      <>
                        <button type="button" className="btn-sm" onClick={() => startEditItem(i)}>Edit</button>
                        <button type="button" className="btn-sm btn-remove-item" onClick={() => setRemoveConfirm(i.id)}>Remove</button>
                      </>
                    )}
                  </div>
                  {i.notes && <div className="item-notes">{i.notes}</div>}
                  {i.options && i.options.length > 0 && (
                    <div className="item-modifiers">{i.options.map((o) => (o.option_name_snapshot && o.value_name_snapshot ? `${o.option_name_snapshot}: ${o.value_name_snapshot}` : null)).filter(Boolean).join(', ')}</div>
                  )}
                </>
              )}
            </li>
          ))}
        </ul>
      </div>

      {canModify && (
        <div className="order-detail-section order-detail-actions-block">
          <h3 className="order-detail-block-title">Order actions</h3>
          <div className="order-detail-action-btns">
            <button type="button" className="btn-secondary" onClick={() => { setUpdateOpen(!updateOpen); setAddItemsOpen(false); }}>{updateOpen ? 'Hide' : 'Edit order'}</button>
            <button type="button" className="btn-secondary" onClick={() => { setAddItemsOpen(!addItemsOpen); setUpdateOpen(false); }}>{addItemsOpen ? 'Hide' : 'Add items'}</button>
            <button type="button" className="btn-danger" onClick={() => setCancelConfirm(true)}>Cancel order</button>
          </div>
          {updateOpen && (
            <div className="update-form">
              <div className="form-group"><label>Notes</label><input value={updateForm.notes} onChange={(e) => setUpdateForm({ ...updateForm, notes: e.target.value })} /></div>
              <div className="form-group"><label>Customer name</label><input value={updateForm.customer_name} onChange={(e) => setUpdateForm({ ...updateForm, customer_name: e.target.value })} /></div>
              <div className="form-group"><label>Customer phone</label><input value={updateForm.customer_phone} onChange={(e) => setUpdateForm({ ...updateForm, customer_phone: e.target.value })} /></div>
              <div className="form-group"><label>Customer email</label><input type="email" value={updateForm.customer_email} onChange={(e) => setUpdateForm({ ...updateForm, customer_email: e.target.value })} /></div>
              <div className="form-group">
                <label>Discount</label>
                <select value={updateForm.discount_id ?? ''} onChange={(e) => setUpdateForm({ ...updateForm, discount_id: e.target.value ? +e.target.value : null })}>
                  <option value="">None</option>
                  {discounts.map((d) => (
                    <option key={d.id} value={d.id}>{d.name} ({d.type === 'percent' ? d.value + '%' : formatMoney(d.value)})</option>
                  ))}
                </select>
              </div>
              <button type="button" className="btn-primary" onClick={handleUpdateOrder}>Save</button>
            </div>
          )}
          {addItemsOpen && (
            <div className="add-items-list">
              {addItemsProducts.map((p) => (
                <div key={p.id} className="add-item-row">
                  <span>{p.name} — {formatMoney(p.base_price)}</span>
                  <input type="number" min={1} value={addItemsQty[p.id] || 1} onChange={(e) => setAddItemsQty({ ...addItemsQty, [p.id]: parseInt(e.target.value, 10) || 1 })} className="add-item-qty" />
                  <button type="button" className="btn-sm" onClick={async () => {
                    try {
                      const opts = await productService.getOptions(p.id, language);
                      if (opts && opts.length > 0) {
                        setAddItemModal({ product: p, options: opts });
                        setAddItemSelections({});
                        setAddItemQtyForModal(addItemsQty[p.id] || 1);
                      } else {
                        handleAddItem(p.id, addItemsQty[p.id] || 1, []);
                      }
                    } catch (_) { handleAddItem(p.id, addItemsQty[p.id] || 1, []); }
                  }}>Add</button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="order-detail-totals">
        <div className="total-row"><span>Subtotal</span><span>{formatMoney(order.subtotal_amount)}</span></div>
        {Number(order.discount_amount) > 0 && <div className="total-row"><span>Discount</span><span>−{formatMoney(order.discount_amount)}</span></div>}
        {Number(order.tax_amount) > 0 && <div className="total-row"><span>Tax</span><span>{formatMoney(order.tax_amount)}</span></div>}
        <div className="total-row total"><span>Total</span><span>{formatMoney(order.total_amount)}</span></div>
      </div>

      <div className="order-detail-payments">
        <h3>Payments</h3>
        {payments.length === 0 && <p className="muted">No payments yet.</p>}
        <ul>
          {payments.map((p) => (
            <li key={p.id}>
              <span>{p.method} {formatMoney(p.amount)} — {p.status}</span>
              {p.status === 'paid' && (
                <button type="button" className="btn-sm btn-refund" onClick={() => setRefundModal({ payment: p, amount: String(p.amount), reason: '' })}>Refund</button>
              )}
              {p.status === 'unpaid' && (
                <button type="button" className="btn-sm btn-void" onClick={() => setVoidModal({ payment: p, reason: '' })}>Void</button>
              )}
            </li>
          ))}
        </ul>
      </div>

      {canPay && (
        <div className="order-detail-pay-panel">
          <div className="pay-panel-discount">
            <h3>Set discount before Pay</h3>
            <p className="pay-panel-discount-hint">Choose a discount below; the total and remaining will update. Then record payment.</p>
            <div className="form-row">
              <label>Discount</label>
              <select
                value={order.discount_id != null ? String(order.discount_id) : ''}
                onChange={(e) => handleApplyDiscountAtPayment(e.target.value ? Number(e.target.value) : null)}
                disabled={applyingDiscount}
                className="pay-panel-discount-select"
                aria-label="Discount"
              >
                <option value="">None</option>
                {discounts.map((d) => (
                  <option key={d.id} value={d.id}>{d.name} ({d.type === 'percent' ? d.value + '%' : formatMoney(d.value)})</option>
                ))}
              </select>
            </div>
            {applyingDiscount && <span className="pay-panel-discount-updating">Updating…</span>}
            {!applyingDiscount && (order.discount_id || Number(order.discount_amount) > 0) && (
              <span className="pay-panel-discount-applied-msg">Applied: −{formatMoney(order.discount_amount || 0)}</span>
            )}
          </div>
          <h3>Record payment</h3>
          <div className="pay-form">
            <select value={payMethod} onChange={(e) => setPayMethod(e.target.value)}>
              <option value="cash">Cash</option>
              <option value="card">Card</option>
              <option value="other">Other</option>
            </select>
            <input type="number" step="0.01" min="0" placeholder="Amount" value={payAmount} onChange={(e) => setPayAmount(e.target.value)} />
            <input type="text" placeholder="Reference (optional)" value={payReference} onChange={(e) => setPayReference(e.target.value)} />
            <span className="pay-remaining">Remaining: {formatMoney(remaining)}</span>
            <button type="button" className="btn-pay" disabled={paying || !(parseFloat(payAmount) > 0)} onClick={handlePayment}>{paying ? 'Processing...' : 'Pay'}</button>
          </div>
        </div>
      )}

      <div className="order-detail-actions">
        <span className="order-detail-actions-label">Receipt</span>
        <button type="button" className="btn-receipt" onClick={openReceipt}>View</button>
        <select value={receiptPrinterWidth} onChange={(e) => setReceiptPrinterWidth(Number(e.target.value))} className="receipt-width-select" aria-label="Print width">
          <option value={58}>58mm</option>
          <option value={80}>80mm</option>
          <option value={112}>112mm</option>
        </select>
        <button type="button" className="btn-receipt" onClick={openReceiptPrint}>Print</button>
        <button type="button" className="btn-receipt btn-receipt-reprint" onClick={openReceiptPrint} title="Reprint last receipt">Reprint</button>
      </div>

      {showReceipt && (
        <div className="receipt-modal" onClick={() => setShowReceipt(false)}>
          <div className="receipt-content" onClick={(e) => e.stopPropagation()}>
            <button type="button" className="receipt-close" onClick={() => setShowReceipt(false)}>×</button>
            <div dangerouslySetInnerHTML={{ __html: receiptHtml }} />
          </div>
        </div>
      )}

      {refundModal && (
        <div className="modal-overlay" onClick={() => setRefundModal(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Refund</h3>
            <p className="modal-confirm">Reason required for audit. Full or partial refund.</p>
            <div className="form-group">
              <label>Amount <button type="button" className="btn-link" onClick={() => setRefundModal({ ...refundModal, amount: String(refundModal.payment?.amount ?? 0) })}>Full</button></label>
              <input type="number" step="0.01" value={refundModal.amount} onChange={(e) => setRefundModal({ ...refundModal, amount: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Reason (required)</label>
              <input type="text" value={refundModal.reason} onChange={(e) => setRefundModal({ ...refundModal, reason: e.target.value })} placeholder="Reason" />
            </div>
            <div className="modal-actions">
              <button type="button" onClick={() => setRefundModal(null)}>Cancel</button>
              <button type="button" disabled={!refundModal.reason.trim() || !(parseFloat(refundModal.amount) > 0)} onClick={() => handleRefund(refundModal.payment.id, refundModal.amount, refundModal.reason)}>Refund</button>
            </div>
          </div>
        </div>
      )}

      {voidModal && (
        <div className="modal-overlay" onClick={() => setVoidModal(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Void payment</h3>
            <p className="modal-confirm">Void this unpaid payment? Reason required for audit.</p>
            <div className="form-group">
              <label>Reason (required)</label>
              <input type="text" value={voidModal.reason} onChange={(e) => setVoidModal({ ...voidModal, reason: e.target.value })} placeholder="Reason" />
            </div>
            <div className="modal-actions">
              <button type="button" onClick={() => setVoidModal(null)}>Cancel</button>
              <button type="button" disabled={!voidModal.reason.trim()} onClick={() => handleVoid(voidModal.payment.id, voidModal.reason)}>Void</button>
            </div>
          </div>
        </div>
      )}

      {editOptionsOpen && (
        <div className="modal-overlay" onClick={() => { setEditOptionsOpen(false); setEditOptionsSelections({}); }}>
          <div className="modal pos-option-modal pos-option-modal-customize" onClick={(e) => e.stopPropagation()}>
            <h3>Edit options</h3>
            {(editOptionsList || []).length === 0 ? (
              <p className="muted">No options for this product.</p>
            ) : (
            (editOptionsList || []).map((opt) => (
              <div key={opt.id} className="option-group">
                <span className="option-group-name">{opt.name}{opt.is_required ? ' *' : ''}</span>
                {opt.selection_type === 'single' && (
                  <div className="option-values">
                    {(opt.values || []).map((v) => (
                      <label key={v.id} className="option-value">
                        <input type="radio" name={`edit-opt-${opt.id}`} checked={(editOptionsSelections[opt.id] || null) === v.id} onChange={() => setEditOptionsSelections((s) => ({ ...s, [opt.id]: v.id }))} />
                        <span>{v.name}{Number(v.price_delta) !== 0 ? ` (${Number(v.price_delta) > 0 ? '+' : ''}${formatMoney(v.price_delta)})` : ''}</span>
                      </label>
                    ))}
                  </div>
                )}
                {opt.selection_type === 'multi' && (
                  <div className="option-values">
                    {(opt.values || []).map((v) => (
                      <label key={v.id} className="option-value">
                        <input type="checkbox" checked={((editOptionsSelections[opt.id] || [])).includes(v.id)} onChange={() => setEditOptionsSelections((s) => { const arr = s[opt.id] || []; return { ...s, [opt.id]: arr.includes(v.id) ? arr.filter((x) => x !== v.id) : [...arr, v.id] }; })} />
                        <span>{v.name}{Number(v.price_delta) !== 0 ? ` (${Number(v.price_delta) > 0 ? '+' : ''}${formatMoney(v.price_delta)})` : ''}</span>
                      </label>
                    ))}
                  </div>
                )}
              </div>
            )))}
            <div className="modal-actions">
              <button type="button" onClick={() => { setEditOptionsOpen(false); setEditOptionsSelections({}); }}>Cancel</button>
              <button type="button" className="btn-primary" onClick={() => { if ((editOptionsList || []).length === 0) { setEditItemForm((f) => ({ ...f, options: [] })); setEditOptionsTouched(true); setEditOptionsOpen(false); } else { applyEditOptions(); } }}>Apply</button>
            </div>
          </div>
        </div>
      )}

      {addItemModal && (
        <div className="modal-overlay" onClick={() => { setAddItemModal(null); setAddItemSelections({}); }}>
          <div className="modal pos-option-modal pos-option-modal-customize" onClick={(e) => e.stopPropagation()}>
            <h3>Add: {addItemModal.product.name} × {addItemQtyForModal}</h3>
            {(addItemModal.options || []).map((opt) => (
              <div key={opt.id} className="option-group">
                <span className="option-group-name">{opt.name}{opt.is_required ? ' *' : ''}</span>
                {opt.selection_type === 'single' && (
                  <div className="option-values">
                    {(opt.values || []).map((v) => (
                      <label key={v.id} className="option-value">
                        <input type="radio" name={`add-opt-${opt.id}`} checked={(addItemSelections[opt.id] || null) === v.id} onChange={() => setAddItemSelections((s) => ({ ...s, [opt.id]: v.id }))} />
                        <span>{v.name}{Number(v.price_delta) !== 0 ? ` (${Number(v.price_delta) > 0 ? '+' : ''}${formatMoney(v.price_delta)})` : ''}</span>
                      </label>
                    ))}
                  </div>
                )}
                {opt.selection_type === 'multi' && (
                  <div className="option-values">
                    {(opt.values || []).map((v) => (
                      <label key={v.id} className="option-value">
                        <input type="checkbox" checked={((addItemSelections[opt.id] || [])).includes(v.id)} onChange={() => setAddItemSelections((s) => {
                          const arr = s[opt.id] || [];
                          return { ...s, [opt.id]: arr.includes(v.id) ? arr.filter((x) => x !== v.id) : [...arr, v.id] };
                        })} />
                        <span>{v.name}{Number(v.price_delta) !== 0 ? ` (${Number(v.price_delta) > 0 ? '+' : ''}${formatMoney(v.price_delta)})` : ''}</span>
                      </label>
                    ))}
                  </div>
                )}
              </div>
            ))}
            <div className="modal-actions">
              <button type="button" onClick={() => { setAddItemModal(null); setAddItemSelections({}); }}>Cancel</button>
              <button type="button" onClick={() => { handleAddItem(addItemModal.product.id, addItemQtyForModal, []); }}>Add with defaults</button>
              <button type="button" className="btn-primary" onClick={() => {
                const built = [];
                for (const opt of addItemModal.options || []) {
                  const sel = addItemSelections[opt.id];
                  if (opt.selection_type === 'single' && sel) {
                    const v = (opt.values || []).find((x) => x.id === sel);
                    if (v) built.push({ option_id: opt.id, value_id: v.id, quantity: 1 });
                  }
                  if (opt.selection_type === 'multi' && Array.isArray(sel))
                    for (const vId of sel) {
                      const v = (opt.values || []).find((x) => x.id === vId);
                      if (v) built.push({ option_id: opt.id, value_id: v.id, quantity: 1 });
                    }
                }
                const reqOk = (addItemModal.options || []).every((opt) => {
                  if (!opt.is_required) return true;
                  const sel = addItemSelections[opt.id];
                  if (opt.selection_type === 'single') return !!sel;
                  return Array.isArray(sel) && sel.length >= (opt.min_select || 1);
                });
                if (reqOk) handleAddItem(addItemModal.product.id, addItemQtyForModal, built);
                else showError('Please select required options');
              }}>Add</button>
            </div>
          </div>
        </div>
      )}

      {cancelConfirm && (
        <div className="modal-overlay" onClick={() => setCancelConfirm(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Cancel order</h3>
            <p className="modal-confirm">Cancel this order? This cannot be undone.</p>
            <div className="modal-actions">
              <button type="button" onClick={() => setCancelConfirm(false)}>No</button>
              <button type="button" className="btn-danger" onClick={handleCancel}>Yes, cancel order</button>
            </div>
          </div>
        </div>
      )}

      {removeConfirm != null && (
        <div className="modal-overlay" onClick={() => setRemoveConfirm(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Remove item</h3>
            <p className="modal-confirm">Remove this item from the order?</p>
            <div className="modal-actions">
              <button type="button" onClick={() => setRemoveConfirm(null)}>No</button>
              <button type="button" className="btn-danger" onClick={() => handleRemoveItem(removeConfirm)}>Yes, remove</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default OrderDetail;
