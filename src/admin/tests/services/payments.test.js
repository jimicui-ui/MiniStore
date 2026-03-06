import { describe, it, expect, beforeEach, vi } from 'vitest';
import { paymentService } from '../../src/services/payments';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
  },
}));

describe('paymentService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('getPaymentHistory', () => {
    it('should fetch payment history with params', async () => {
      const params = { store_id: 1, page: 1, limit: 20 };
      const mockResponse = { data: [{ id: 1, amount: 10 }], pagination: {} };
      apiClient.get.mockResolvedValue(mockResponse);

      const result = await paymentService.getPaymentHistory(params);

      expect(apiClient.get).toHaveBeenCalledWith('/payments', { params });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('getOrderPayments', () => {
    it('should fetch payments for an order', async () => {
      const mockPayments = [{ id: 1, order_id: 1, amount: 25 }];
      apiClient.get.mockResolvedValue(mockPayments);

      const result = await paymentService.getOrderPayments(1);

      expect(apiClient.get).toHaveBeenCalledWith('/orders/1/payments');
      expect(result).toEqual(mockPayments);
    });

    it('should return array when response has data', async () => {
      apiClient.get.mockResolvedValue({ data: [{ id: 1 }] });

      const result = await paymentService.getOrderPayments(1);

      expect(result).toEqual([{ id: 1 }]);
    });
  });

  describe('getPayment', () => {
    it('should fetch single payment', async () => {
      const mockPayment = { id: 1, amount: 50, status: 'paid' };
      apiClient.get.mockResolvedValue({ data: mockPayment });

      const result = await paymentService.getPayment(1);

      expect(apiClient.get).toHaveBeenCalledWith('/payments/1');
      expect(result).toEqual(mockPayment);
    });
  });

  describe('updatePayment', () => {
    it('should update payment', async () => {
      const paymentData = { status: 'refunded' };
      const mockResponse = { data: { id: 1, ...paymentData } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await paymentService.updatePayment(1, paymentData);

      expect(apiClient.put).toHaveBeenCalledWith('/payments/1', paymentData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('refundPayment', () => {
    it('should refund payment', async () => {
      const refundData = { amount: 25, reason: 'customer request' };
      const mockResponse = { data: { id: 1, status: 'refunded' } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await paymentService.refundPayment(1, refundData);

      expect(apiClient.post).toHaveBeenCalledWith('/payments/1/refund', refundData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('processRefund', () => {
    it('should call refundPayment (alias)', async () => {
      const refundData = { amount: 10 };
      apiClient.post.mockResolvedValue({ data: { id: 1 } });

      const result = await paymentService.processRefund(1, refundData);

      expect(apiClient.post).toHaveBeenCalledWith('/payments/1/refund', refundData);
      expect(result).toBeDefined();
    });
  });

  describe('voidPayment', () => {
    it('should void payment', async () => {
      const voidData = { reason: 'duplicate' };
      const mockResponse = { data: { id: 1, status: 'voided' } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await paymentService.voidPayment(1, voidData);

      expect(apiClient.post).toHaveBeenCalledWith('/payments/1/void', voidData);
      expect(result).toEqual(mockResponse.data);
    });

    it('should void with empty object when no data', async () => {
      apiClient.post.mockResolvedValue({ data: { id: 1, status: 'voided' } });

      await paymentService.voidPayment(1);

      expect(apiClient.post).toHaveBeenCalledWith('/payments/1/void', {});
    });
  });
});
