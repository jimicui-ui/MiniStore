import { describe, it, expect } from 'vitest';
import {
  ORDER_STATUS,
  ORDER_TYPE,
  PAYMENT_STATUS,
  PAYMENT_METHOD,
  USER_STATUS,
  LANGUAGES,
  LANGUAGE_LABELS,
  PAGINATION,
} from '../../src/utils/constants';

describe('constants', () => {
  describe('ORDER_STATUS', () => {
    it('should have all required order statuses', () => {
      expect(ORDER_STATUS.NEW).toBe('New');
      expect(ORDER_STATUS.PREPARING).toBe('Preparing');
      expect(ORDER_STATUS.PENDING_FOR_BILL).toBe('Pending for Bill');
      expect(ORDER_STATUS.PAID).toBe('Paid');
      expect(ORDER_STATUS.COMPLETED).toBe('Completed');
      expect(ORDER_STATUS.CANCELLED).toBe('Cancelled');
    });
  });

  describe('ORDER_TYPE', () => {
    it('should have all required order types', () => {
      expect(ORDER_TYPE.DINE_IN).toBe('dine-in');
      expect(ORDER_TYPE.TAKEAWAY).toBe('takeaway');
      expect(ORDER_TYPE.WALK_IN).toBe('walk-in');
      expect(ORDER_TYPE.PICKUP).toBe('pickup');
    });
  });

  describe('PAYMENT_STATUS', () => {
    it('should have all required payment statuses', () => {
      expect(PAYMENT_STATUS.UNPAID).toBe('unpaid');
      expect(PAYMENT_STATUS.PAID).toBe('paid');
      expect(PAYMENT_STATUS.VOIDED).toBe('voided');
      expect(PAYMENT_STATUS.REFUNDED_PARTIAL).toBe('refunded-partial');
      expect(PAYMENT_STATUS.REFUNDED_FULL).toBe('refunded-full');
    });
  });

  describe('PAYMENT_METHOD', () => {
    it('should have all required payment methods', () => {
      expect(PAYMENT_METHOD.CASH).toBe('cash');
      expect(PAYMENT_METHOD.CARD).toBe('card');
      expect(PAYMENT_METHOD.OTHER).toBe('other');
    });
  });

  describe('USER_STATUS', () => {
    it('should have all required user statuses', () => {
      expect(USER_STATUS.ACTIVE).toBe('active');
      expect(USER_STATUS.DISABLED).toBe('disabled');
    });
  });

  describe('LANGUAGES', () => {
    it('should have all required language codes', () => {
      expect(LANGUAGES.ENGLISH).toBe('en');
      expect(LANGUAGES.FRENCH).toBe('fr');
      expect(LANGUAGES.CHINESE).toBe('zh');
    });
  });

  describe('LANGUAGE_LABELS', () => {
    it('should have labels for all languages', () => {
      expect(LANGUAGE_LABELS.en).toBe('English');
      expect(LANGUAGE_LABELS.fr).toBe('Français');
      expect(LANGUAGE_LABELS.zh).toBe('中文');
    });
  });

  describe('PAGINATION', () => {
    it('should have pagination defaults', () => {
      expect(PAGINATION.DEFAULT_PAGE).toBe(1);
      expect(PAGINATION.DEFAULT_LIMIT).toBe(20);
      expect(PAGINATION.MAX_LIMIT).toBe(100);
    });
  });
});
