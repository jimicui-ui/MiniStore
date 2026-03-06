/**
 * Shared order/item status labels for Cashier and BackOfHouse.
 * Single source of truth so wording stays identical across portals.
 */

/** Item-level status options (value + display label) */
export const ITEM_STATUS_OPTIONS = [
  { value: 'pending', label: 'Placed order' },
  { value: 'start_making', label: 'Preparing' },
  { value: 'ready_for_pickup', label: 'Ready for pickup' },
  { value: 'item_done', label: 'Done' },
];

/** Order type labels */
export const ORDER_TYPE_LABEL = {
  'walk-in': 'Walk-in',
  'dine-in': 'Dine-in',
  'takeaway': 'Takeaway',
  'pickup': 'Pickup',
};

/** Payment status labels */
export const PAYMENT_STATUS_LABEL = {
  unpaid: 'Unpaid',
  partial: 'Partial',
  paid: 'Paid',
  refunded: 'Refunded',
};

/** BOH prep queue uses only these item statuses (no Done on card) */
export const ITEM_STATUS_OPTIONS_BOH = ITEM_STATUS_OPTIONS.filter(
  (o) => o.value !== 'item_done'
);
