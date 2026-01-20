/**
 * Order status constants
 */
export const ORDER_STATUS = {
  NEW: 'New',
  PREPARING: 'Preparing',
  PENDING_FOR_BILL: 'Pending for Bill',
  PAID: 'Paid',
  COMPLETED: 'Completed',
  CANCELLED: 'Cancelled',
  DONE: 'Done',
};

/**
 * Order type constants
 */
export const ORDER_TYPE = {
  DINE_IN: 'dine-in',
  TAKEAWAY: 'takeaway',
  WALK_IN: 'walk-in',
  PICKUP: 'pickup',
};

/**
 * Payment status constants
 */
export const PAYMENT_STATUS = {
  UNPAID: 'unpaid',
  PAID: 'paid',
  VOIDED: 'voided',
  REFUNDED_PARTIAL: 'refunded-partial',
  REFUNDED_FULL: 'refunded-full',
};

/**
 * Payment method constants
 */
export const PAYMENT_METHOD = {
  CASH: 'cash',
  CARD: 'card',
  OTHER: 'other',
};

/**
 * User status constants
 */
export const USER_STATUS = {
  ACTIVE: 'active',
  DISABLED: 'disabled',
};

/**
 * Language codes
 */
export const LANGUAGES = {
  ENGLISH: 'en',
  FRENCH: 'fr',
  CHINESE: 'zh',
};

/**
 * Language labels
 */
export const LANGUAGE_LABELS = {
  en: 'English',
  fr: 'Français',
  zh: '中文',
};

/**
 * Pagination defaults
 */
export const PAGINATION = {
  DEFAULT_PAGE: 1,
  DEFAULT_LIMIT: 20,
  MAX_LIMIT: 100,
};
