import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { useToast } from '../context/ToastContext';
import { useUiLabels } from '../context/UiLabelsContext';
import { productService } from '../services/products';
import { categoryService } from '../services/categories';
import { orderService } from '../services/orders';
import { storeService, getFileUrl } from '../services/stores';
import { discountService } from '../services/discounts';
import { formatMoney } from '../utils/formatting';
import './Pos.css';

const ORDER_TYPES = [{ id: 'walk-in', label: 'Walk-in' }, { id: 'dine-in', label: 'Dine-in' }, { id: 'takeaway', label: 'Takeaway' }];

const Pos = () => {
  const { user } = useAuth();
  const { language } = useLanguage();
  const { showSuccess, showError } = useToast();
  const { t } = useUiLabels();
  const storeId = user?.store_id;

  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryId, setCategoryId] = useState(null);
  const [cart, setCart] = useState([]);
  const [orderType, setOrderType] = useState('walk-in');
  const [tableId, setTableId] = useState(null);
  const [customerName, setCustomerName] = useState('');
  const [customerPhone, setCustomerPhone] = useState('');
  const [customerEmail, setCustomerEmail] = useState('');
  const [notes, setNotes] = useState('');
  const [payMethodAtSubmit, setPayMethodAtSubmit] = useState('card');
  const [discountId, setDiscountId] = useState(null);
  const [discounts, setDiscounts] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [optionModal, setOptionModal] = useState(null); // { product, options }
  const [optionSelections, setOptionSelections] = useState({}); // { optionId: valueId } or { optionId: [valueId] }
  const [optionQty, setOptionQty] = useState(1);
  const [store, setStore] = useState(null);
  const [readyToPayCount, setReadyToPayCount] = useState(0);
  const [createdOrder, setCreatedOrder] = useState(null);
  const [createdOrderPaid, setCreatedOrderPaid] = useState(false);
  const searchRef = useRef(null);
  const skipFirstSearch = useRef(true);

  const load = useCallback(async () => {
    if (!storeId) return;
    setLoading(true);
    try {
      const [catRes, prodRes, tabs, storeRes, pendingRes, discRes] = await Promise.all([
        categoryService.list({ store_id: storeId, is_active: true, language }),
        productService.list({ store_id: storeId, is_active: true, language, limit: 100, include_backofhouse: true }),
        storeService.getTables(storeId),
        storeService.get(storeId),
        orderService.list({ store_id: storeId, status: 'Pending for Bill', limit: 1 }),
        discountService.list({ store_id: storeId, is_active: true }).catch(() => ({ data: [] })),
      ]);
      setCategories(Array.isArray(catRes) ? catRes : catRes?.data ?? []);
      setProducts(Array.isArray(prodRes) ? prodRes : (prodRes?.data ?? []));
      setTables(Array.isArray(tabs) ? tabs : []);
      setStore(storeRes && typeof storeRes === 'object' ? storeRes : null);
      setReadyToPayCount(pendingRes?.pagination?.total ?? 0);
      setDiscounts(Array.isArray(discRes) ? discRes : (discRes?.data ?? []));
    } catch (e) {
      showError(e.response?.data?.error?.message || e.message || 'Failed to load');
    } finally {
      setLoading(false);
    }
  }, [storeId, language, showError]);

  useEffect(() => { load(); }, [load]);

  useEffect(() => {
    if (!storeId) return;
    if (skipFirstSearch.current) { skipFirstSearch.current = false; return; }
    const t = setTimeout(async () => {
      try {
        const res = await productService.list({
          store_id: storeId,
          is_active: true,
          language,
          limit: 100,
          include_backofhouse: true,
          search: (search || '').trim() || undefined,
          category_id: categoryId || undefined,
        });
        setProducts(Array.isArray(res) ? res : (res?.data ?? []));
      } catch (e) {
        showError(e.response?.data?.error?.message || e.message || 'Search failed');
      }
    }, 300);
    return () => clearTimeout(t);
  }, [search, categoryId, storeId, language, showError]);

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') { setOptionModal(null); setOptionSelections({}); }
      if (e.key === 'F2' || (e.ctrlKey && e.key === 'n')) { e.preventDefault(); setCart([]); setNotes(''); setTableId(null); setCustomerName(''); setCustomerPhone(''); setCustomerEmail(''); setDiscountId(null); setCreatedOrder(null); setCreatedOrderPaid(false); }
      if (e.key === '/' || (e.ctrlKey && e.key === 'f')) { if (document.activeElement?.tagName !== 'INPUT' && document.activeElement?.tagName !== 'TEXTAREA') { e.preventDefault(); searchRef.current?.focus(); } }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const addToCart = async (p) => {
    try {
      const opts = await productService.getOptions(p.id, language);
      if (opts && opts.length > 0) {
        setOptionModal({ product: p, options: opts });
        setOptionSelections({});
        setOptionQty(1);
        return;
      }
    } catch (_) { /* ignore */ }
    doAddToCart(p, [], 1);
  };

  const doAddToCart = (p, options, quantity = 1) => {
    const q = Math.max(1, parseInt(quantity, 10) || 1);
    const exists = cart.find((c) => c.product_id === p.id && !c.notes && (!c.options || c.options.length === 0));
    if (exists && (!options || options.length === 0)) {
      setCart(cart.map((c) => (c.product_id === p.id && !c.notes && (!c.options || c.options.length === 0) ? { ...c, quantity: c.quantity + q } : c)));
    } else {
      setCart([...cart, { product_id: p.id, product_name: p.name, unit_price: p.base_price, quantity: q, options: options || [], notes: '' }]);
    }
  };

  const setLineNote = (idx, note) => {
    setCart(cart.map((c, i) => (i === idx ? { ...c, notes: note || null } : c)));
  };

  const adjustQty = (idx, delta) => {
    const c = cart[idx];
    const q = c.quantity + delta;
    if (q <= 0) setCart(cart.filter((_, i) => i !== idx));
    else setCart(cart.map((line, i) => (i === idx ? { ...line, quantity: q } : line)));
  };

  const removeLine = (idx) => setCart(cart.filter((_, i) => i !== idx));

  const lineTotal = (c) => {
    const base = (Number(c.unit_price) || 0) + (c.options || []).reduce((sum, o) => sum + (Number(o.price_delta) || 0) * (o.quantity || 1), 0);
    return base * (c.quantity || 1);
  };
  const subtotal = cart.reduce((s, c) => s + lineTotal(c), 0);
  const taxRate = store && typeof store.tax_rate === 'number' ? store.tax_rate : (Number(store?.tax_rate) || 0);
  const selectedDiscount = discounts.find((d) => d.id === discountId);
  let discountEst = 0;
  if (selectedDiscount && subtotal > 0) {
    if (selectedDiscount.type === 'percent') discountEst = subtotal * (Number(selectedDiscount.value) / 100);
    else discountEst = Math.min(Number(selectedDiscount.value), subtotal);
    discountEst = Math.min(discountEst, subtotal);
  }
  const taxEst = (subtotal - discountEst) * taxRate;
  const total = Math.max(0, subtotal - discountEst + taxEst);

  const handleSubmit = async () => {
    if (!storeId || cart.length === 0) {
      showError('Add at least one item');
      return;
    }
    if (orderType === 'dine-in' && !tableId) {
      showError('Select a table for dine-in');
      return;
    }
    if (orderType === 'takeaway' && !customerEmail?.trim()) {
      showError('Email required for takeaway');
      return;
    }
    setSubmitting(true);
    try {
      const payload = {
        store_id: storeId,
        order_type: orderType,
        items: cart.map((c) => ({
          product_id: c.product_id,
          quantity: c.quantity,
          options: (c.options || []).map((o) => ({ option_id: o.option_id, value_id: o.value_id, quantity: o.quantity || 1 })),
          notes: (c.notes && c.notes.trim()) || undefined,
        })),
        table_id: orderType === 'dine-in' ? tableId : undefined,
        customer_name: customerName.trim() || undefined,
        customer_phone: customerPhone.trim() || undefined,
        customer_email: orderType === 'takeaway' ? customerEmail.trim() : undefined,
        notes: notes.trim() || undefined,
        discount_id: discountId || undefined,
        ignore_store_hours: true,
      };
      const order = await orderService.create(payload);
      setCart([]);
      setNotes('');
      setTableId(null);
      setCustomerName('');
      setCustomerPhone('');
      setCustomerEmail('');
      setDiscountId(null);
      setCreatedOrder(order?.id ? { id: order.id, order_number: order.order_number || '' } : null);
      showSuccess(`Order ${order?.order_number || ''} created`);
    } catch (e) {
      const msg = e.response?.data?.error?.message || e.response?.data?.detail || e.message || 'Order failed';
      showError(typeof msg === 'object' ? JSON.stringify(msg) : msg);
    } finally {
      setSubmitting(false);
    }
  };

  const handleSubmitWithPaid = async () => {
    if (!storeId || cart.length === 0) {
      showError('Add at least one item');
      return;
    }
    if (orderType === 'dine-in' && !tableId) {
      showError('Select a table for dine-in');
      return;
    }
    if (orderType === 'takeaway' && !customerEmail?.trim()) {
      showError('Email required for takeaway');
      return;
    }
    setSubmitting(true);
    try {
      const payload = {
        store_id: storeId,
        order_type: orderType,
        items: cart.map((c) => ({
          product_id: c.product_id,
          quantity: c.quantity,
          options: (c.options || []).map((o) => ({ option_id: o.option_id, value_id: o.value_id, quantity: o.quantity || 1 })),
          notes: (c.notes && c.notes.trim()) || undefined,
        })),
        table_id: orderType === 'dine-in' ? tableId : undefined,
        customer_name: customerName.trim() || undefined,
        customer_phone: customerPhone.trim() || undefined,
        customer_email: orderType === 'takeaway' ? customerEmail.trim() : undefined,
        notes: notes.trim() || undefined,
        discount_id: discountId || undefined,
        ignore_store_hours: true,
      };
      const order = await orderService.create(payload);
      const amount = Number(order?.total_amount ?? total);
      if (!(amount > 0)) {
        showError('Order total must be greater than 0 to record payment');
        setSubmitting(false);
        return;
      }
      await orderService.createPayment(order.id, { method: payMethodAtSubmit, amount, currency: 'USD' });
      setCart([]);
      setNotes('');
      setTableId(null);
      setCustomerName('');
      setCustomerPhone('');
      setCustomerEmail('');
      setDiscountId(null);
      setCreatedOrder(order?.id ? { id: order.id, order_number: order.order_number || '' } : null);
      setCreatedOrderPaid(true);
      showSuccess(`Order ${order?.order_number || ''} created and paid`);
    } catch (e) {
      const msg = e.response?.data?.error?.message || e.response?.data?.detail || e.message || 'Failed';
      showError(typeof msg === 'object' ? JSON.stringify(msg) : msg);
    } finally {
      setSubmitting(false);
    }
  };

  if (!storeId) return <div className="pos-loading">Loading...</div>;

  return (
    <div className="pos">
      <div className="pos-top">
        <button type="button" className="btn-new" onClick={() => { setCart([]); setNotes(''); setTableId(null); setCustomerName(''); setCustomerPhone(''); setCustomerEmail(''); setDiscountId(null); setCreatedOrder(null); setCreatedOrderPaid(false); }}>{t('new_order')}</button>
        <input ref={searchRef} type="text" className="pos-search" placeholder={t('search_products')} value={search} onChange={(e) => setSearch(e.target.value)} />
        {readyToPayCount > 0 && (
          <Link to="/orders?status=Pending%20for%20Bill" className="pos-ready-strip">{readyToPayCount} ready to pay</Link>
        )}
      </div>

      <div className="pos-main">
        <div className="pos-products">
          <div className="pos-categories">
            <button type="button" className={!categoryId ? 'active' : ''} onClick={() => setCategoryId(null)}>All</button>
            {categories.map((c) => (
              <button key={c.id} type="button" className={categoryId === c.id ? 'active' : ''} onClick={() => setCategoryId(c.id)}>{c.name}</button>
            ))}
          </div>
          {loading ? (
            <div className="pos-loading">Loading products...</div>
          ) : (
            <div className="pos-grid">
              {products.map((p) => (
                <button key={p.id} type="button" className={`product-card${p.in_stock === false ? ' out-of-stock' : ''}`} onClick={() => addToCart(p)} title={p.description || p.name}>
                  {p.image_url && <img src={getFileUrl(p.image_url)} alt="" />}
                  <span className="product-name">{p.name}</span>
                  <span className="product-price">{formatMoney(p.base_price)}</span>
                  {p.in_stock === false && <span className="product-badge-out">Out of stock</span>}
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="pos-cart">
          <h3 className="pos-cart-title">{t('cart')}</h3>
          {createdOrder && (
            <div className="pos-created-order">
              Order {createdOrder.order_number} created{createdOrderPaid ? ' and paid' : ''}. <Link to={`/orders/${createdOrder.id}`}>View order</Link>
            </div>
          )}

          <div className="pos-cart-section">
            <label className="pos-section-label">Order type</label>
            <div className="order-type">
              {ORDER_TYPES.map((t) => (
                <button key={t.id} type="button" className={orderType === t.id ? 'active' : ''} onClick={() => setOrderType(t.id)}>{t.label}</button>
              ))}
            </div>
            {orderType === 'dine-in' && (
              <div className="form-row">
                <label>Table <span className="required">*</span></label>
                <select value={tableId || ''} onChange={(e) => setTableId(e.target.value ? +e.target.value : null)} aria-invalid={!tableId}>
                  <option value="">Select table</option>
                  {tables.map((t) => (
                    <option key={t.id} value={t.id}>{t.name_or_number}</option>
                  ))}
                </select>
                {!tableId && <span className="field-hint">Required for dine-in</span>}
              </div>
            )}
            {orderType === 'takeaway' && (
              <div className="form-row">
                <label>Email <span className="required">*</span></label>
                <input type="email" value={customerEmail} onChange={(e) => setCustomerEmail(e.target.value)} placeholder="Customer email" aria-invalid={!customerEmail.trim()} />
                {!customerEmail.trim() && <span className="field-hint">Required for takeaway</span>}
              </div>
            )}
            <div className="form-row form-row-inline">
              <div className="form-group-half"><label>Name</label><input type="text" value={customerName} onChange={(e) => setCustomerName(e.target.value)} placeholder="Optional" /></div>
              <div className="form-group-half"><label>Phone</label><input type="text" value={customerPhone} onChange={(e) => setCustomerPhone(e.target.value)} placeholder="Optional" /></div>
            </div>
          </div>

          <div className="pos-cart-section">
            <label className="pos-section-label">Discount</label>
            <div className="form-row">
              <select
                value={discountId ?? ''}
                onChange={(e) => setDiscountId(e.target.value ? +e.target.value : null)}
                className="pos-discount-select"
                aria-label="Discount"
              >
                <option value="">None</option>
                {discounts.map((d) => (
                  <option key={d.id} value={d.id}>{d.name} ({d.type === 'percent' ? d.value + '%' : formatMoney(d.value)})</option>
                ))}
              </select>
            </div>
          </div>

          <div className="pos-cart-section">
            <label className="pos-section-label">Items</label>
            <ul className="cart-lines">
              {cart.length === 0 && <li className="cart-empty">Cart is empty</li>}
              {cart.map((c, i) => (
                <li key={i} className="cart-line">
                  <span className="line-name">{c.product_name} × {c.quantity}{c.options?.length ? ` · ${c.options.map((o) => o.value_name || '').filter(Boolean).join(', ')}` : ''}</span>
                  <span className="line-price">{formatMoney(lineTotal(c))}</span>
                  <div className="line-actions">
                    <button type="button" onClick={() => adjustQty(i, -1)}>−</button>
                    <span>{c.quantity}</span>
                    <button type="button" onClick={() => adjustQty(i, 1)}>+</button>
                    <button type="button" className="line-remove" onClick={() => removeLine(i)}>×</button>
                  </div>
                  <input type="text" className="line-note" placeholder={t('item_note')} value={c.notes || ''} onChange={(e) => setLineNote(i, e.target.value)} />
                </li>
              ))}
            </ul>
          </div>

          <div className="pos-cart-section pos-cart-section-totals">
            <div className="form-row">
              <label>Notes</label>
              <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder={t('order_notes')} />
            </div>
            <div className="cart-totals">
              <div className="total-row"><span>Subtotal</span><span>{formatMoney(subtotal)}</span></div>
              {discountEst > 0 && <div className="total-row"><span>Discount</span><span>−{formatMoney(discountEst)}</span></div>}
              {taxEst > 0 && <div className="total-row"><span>Tax (est.)</span><span>{formatMoney(taxEst)}</span></div>}
              <div className="total-row total"><span>{t('total_est')}</span><span>{formatMoney(total)}</span></div>
            </div>
            <div className="form-row pos-pay-method-row">
              <label>Payment method (if paid now)</label>
              <select value={payMethodAtSubmit} onChange={(e) => setPayMethodAtSubmit(e.target.value)} className="pos-pay-method-select" aria-label="Payment method for submit with paid">
                <option value="cash">Cash</option>
                <option value="card">Card</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div className="pos-submit-btns">
              <button type="button" className="btn-submit" disabled={cart.length === 0 || submitting} onClick={handleSubmit}>
                {submitting ? 'Submitting...' : t('submit_order')}
              </button>
              <button type="button" className="btn-submit btn-submit-paid" disabled={cart.length === 0 || submitting} onClick={handleSubmitWithPaid}>
                {submitting ? 'Submitting...' : 'Submit order with paid'}
              </button>
            </div>
          </div>
        </div>
      </div>

      {optionModal && (
        <div className="modal-overlay" onClick={() => { setOptionModal(null); setOptionSelections({}); }} onKeyDown={(e) => e.key === 'Escape' && (setOptionModal(null), setOptionSelections({}))}>
          <div className="modal pos-option-modal pos-option-modal-customize" onClick={(e) => e.stopPropagation()}>
            <h3>Customize: {optionModal.product.name}</h3>
            <div className="option-qty-row">
              <span className="option-group-name">Quantity</span>
              <div className="option-qty-stepper">
                <button type="button" onClick={() => setOptionQty((q) => Math.max(1, q - 1))}>−</button>
                <span>{optionQty}</span>
                <button type="button" onClick={() => setOptionQty((q) => q + 1)}>+</button>
              </div>
            </div>
            {(optionModal.options || []).map((opt) => (
              <div key={opt.id} className="option-group">
                <span className="option-group-name">{opt.name}{opt.is_required ? ' *' : ''}</span>
                {opt.selection_type === 'single' && (
                  <div className="option-values">
                    {(opt.values || []).map((v) => (
                      <label key={v.id} className="option-value">
                        <input type="radio" name={`opt-${opt.id}`} checked={(optionSelections[opt.id] || null) === v.id} onChange={() => setOptionSelections((s) => ({ ...s, [opt.id]: v.id }))} />
                        <span>{v.name}{Number(v.price_delta) !== 0 ? ` (${Number(v.price_delta) > 0 ? '+' : ''}${formatMoney(v.price_delta)})` : ''}</span>
                      </label>
                    ))}
                  </div>
                )}
                {opt.selection_type === 'multi' && (
                  <div className="option-values">
                    {(opt.values || []).map((v) => (
                      <label key={v.id} className="option-value">
                        <input type="checkbox" checked={((optionSelections[opt.id] || [])).includes(v.id)} onChange={() => setOptionSelections((s) => {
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
              <button type="button" onClick={() => { setOptionModal(null); setOptionSelections({}); }}>{t('cancel')}</button>
              <button type="button" onClick={() => { doAddToCart(optionModal.product, [], optionQty); setOptionModal(null); setOptionSelections({}); }}>{t('add_with_defaults')}</button>
              <button type="button" className="btn-primary" onClick={() => {
                const built = [];
                for (const opt of optionModal.options || []) {
                  const sel = optionSelections[opt.id];
                  if (opt.selection_type === 'single' && sel) {
                    const v = (opt.values || []).find((x) => x.id === sel);
                    if (v) built.push({ option_id: opt.id, value_id: v.id, quantity: 1, value_name: v.name, price_delta: Number(v.price_delta) || 0 });
                  }
                  if (opt.selection_type === 'multi' && Array.isArray(sel))
                    for (const vId of sel) {
                      const v = (opt.values || []).find((x) => x.id === vId);
                      if (v) built.push({ option_id: opt.id, value_id: v.id, quantity: 1, value_name: v.name, price_delta: Number(v.price_delta) || 0 });
                    }
                }
                const reqOk = (optionModal.options || []).every((opt) => {
                  if (!opt.is_required) return true;
                  const sel = optionSelections[opt.id];
                  if (opt.selection_type === 'single') return !!sel;
                  return Array.isArray(sel) && sel.length >= (opt.min_select || 1);
                });
                if (reqOk) { doAddToCart(optionModal.product, built, optionQty); setOptionModal(null); setOptionSelections({}); }
                else showError('Please select required options');
              }}>{t('add') || 'Add'}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Pos;
