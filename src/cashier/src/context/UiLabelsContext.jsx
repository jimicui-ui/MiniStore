import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { useAuth } from './AuthContext';
import { useLanguage } from './LanguageContext';
import { storeService } from '../services/stores';

const fallback = {
  new_order: 'New order',
  search_products: 'Search products...',
  cart: 'Cart',
  submit_order: 'Submit order',
  view_receipt: 'View receipt (HTML)',
  print_receipt: 'Print receipt (text)',
  pay: 'Pay',
  refund: 'Refund',
  cancel: 'Cancel',
  save: 'Save',
  sign_in: 'Sign In',
  email_or_username: 'Email or username',
  password: 'Password',
  logout: 'Logout',
  orders: 'Orders',
  settings: 'Settings',
  language: 'Language',
  all_statuses: 'All statuses',
  optional: 'Optional',
  required: 'Required',
  add_with_defaults: 'Add with defaults',
  add: 'Add',
  customize: 'Customize',
  discount_est: 'Discount (est.)',
  total_est: 'Total (est.)',
  override_store_hours: 'Override store hours',
  item_note: 'Item note',
  order_notes: 'Order notes',
  reference_optional: 'Reference (optional)',
  print_width: 'Print width',
  status_history: 'Status history',
};

const UiLabelsContext = createContext();

export const useUiLabels = () => {
  const c = useContext(UiLabelsContext);
  return c || { t: (k) => fallback[k] || k };
};

export const UiLabelsProvider = ({ children }) => {
  const { user } = useAuth();
  const { language } = useLanguage();
  const [labels, setLabels] = useState({});

  useEffect(() => {
    if (!user?.store_id) { setLabels({}); return; }
    storeService.getUiLabels(user.store_id, language).then((r) => {
      const m = r && typeof r === 'object' ? r : {};
      setLabels(typeof m.data === 'object' ? m.data : m);
    }).catch(() => setLabels({}));
  }, [user?.store_id, language]);

  const t = useCallback((key) => (labels && labels[key]) || fallback[key] || key, [labels]);

  return (
    <UiLabelsContext.Provider value={{ t, labels }}>
      {children}
    </UiLabelsContext.Provider>
  );
};
