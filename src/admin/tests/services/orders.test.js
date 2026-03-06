import { describe, it, expect, beforeEach, vi } from 'vitest';
import { orderService } from '../../src/services/orders';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('orderService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('listOrders', () => {
    it('should fetch orders list', async () => {
      const mockResponse = { data: [{ id: 1, order_number: 'ORD-001' }] };
      apiClient.get.mockResolvedValue(mockResponse);

      const result = await orderService.listOrders({ store_id: 1 });

      expect(apiClient.get).toHaveBeenCalledWith('/orders', { params: { store_id: 1 } });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('getOrder', () => {
    it('should fetch single order', async () => {
      const mockOrder = { id: 1, order_number: 'ORD-001', status: 'New' };
      apiClient.get.mockResolvedValue({ data: mockOrder });

      const result = await orderService.getOrder(1);

      expect(apiClient.get).toHaveBeenCalledWith('/orders/1');
      expect(result).toEqual(mockOrder);
    });
  });

  describe('updateOrder', () => {
    it('should update order', async () => {
      const orderData = { notes: 'Updated notes' };
      const mockResponse = { data: { id: 1, ...orderData } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await orderService.updateOrder(1, orderData);

      expect(apiClient.put).toHaveBeenCalledWith('/orders/1', orderData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('getOrderStatusHistory', () => {
    it('should fetch order status history', async () => {
      const mockHistory = { data: [{ status: 'New', created_at: '2024-01-01T00:00:00Z' }] };
      apiClient.get.mockResolvedValue(mockHistory);

      const result = await orderService.getOrderStatusHistory(1);

      expect(apiClient.get).toHaveBeenCalledWith('/orders/1/status');
      expect(result).toEqual(mockHistory.data);
    });
  });

  describe('updateOrderStatus', () => {
    it('should update order status', async () => {
      const mockResponse = { data: { id: 1, status: 'Preparing' } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await orderService.updateOrderStatus(1, 'Preparing');

      expect(apiClient.put).toHaveBeenCalledWith('/orders/1/status', { status: 'Preparing' });
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('cancelOrder', () => {
    it('should cancel an order', async () => {
      apiClient.delete.mockResolvedValue({});

      await orderService.cancelOrder(1);

      expect(apiClient.delete).toHaveBeenCalledWith('/orders/1');
    });
  });

  describe('getReceipt', () => {
    it('should generate receipt with default format', async () => {
      const mockReceipt = '<html>Receipt content</html>';
      apiClient.get.mockResolvedValue(mockReceipt);

      const result = await orderService.getReceipt(1);

      expect(apiClient.get).toHaveBeenCalledWith('/orders/1/receipt', {
        params: { format: 'text' },
      });
      expect(result).toEqual(mockReceipt);
    });

    it('should generate receipt with custom options', async () => {
      const mockReceipt = '<html>Receipt content</html>';
      apiClient.get.mockResolvedValue(mockReceipt);

      await orderService.getReceipt(1, {
        format: 'html',
        printer_width: 80,
        language: 'en',
      });

      expect(apiClient.get).toHaveBeenCalledWith('/orders/1/receipt', {
        params: { format: 'html', printer_width: 80, language: 'en' },
      });
    });
  });
});
