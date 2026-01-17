import { describe, it, expect, beforeEach, vi } from 'vitest';
import { productService } from '../../src/services/products';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('productService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('listProducts', () => {
    it('should fetch products list', async () => {
      const mockResponse = { data: [{ id: 1, name: 'Product 1' }] };
      apiClient.get.mockResolvedValue(mockResponse);

      const result = await productService.listProducts({ store_id: 1 });

      expect(apiClient.get).toHaveBeenCalledWith('/products', {
        params: { store_id: 1 },
      });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('getProduct', () => {
    it('should fetch single product', async () => {
      const mockProduct = { id: 1, name: 'Product 1', base_price: 10.99 };
      apiClient.get.mockResolvedValue({ data: mockProduct });

      const result = await productService.getProduct(1);

      expect(apiClient.get).toHaveBeenCalledWith('/products/1', { params: {} });
      expect(result).toEqual(mockProduct);
    });

    it('should fetch product with language', async () => {
      const mockProduct = { id: 1, name: 'Product 1' };
      apiClient.get.mockResolvedValue({ data: mockProduct });

      await productService.getProduct(1, 'en');

      expect(apiClient.get).toHaveBeenCalledWith('/products/1', { params: { language: 'en' } });
    });
  });

  describe('createProduct', () => {
    it('should create a new product', async () => {
      const productData = {
        store_id: 1,
        name: 'New Product',
        base_price: 15.99,
      };
      const mockResponse = { data: { id: 1, ...productData } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await productService.createProduct(productData);

      expect(apiClient.post).toHaveBeenCalledWith('/products', productData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('updateProduct', () => {
    it('should update existing product', async () => {
      const productData = { name: 'Updated Product' };
      const mockResponse = { data: { id: 1, ...productData } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await productService.updateProduct(1, productData);

      expect(apiClient.put).toHaveBeenCalledWith('/products/1', productData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('deleteProduct', () => {
    it('should delete a product', async () => {
      apiClient.delete.mockResolvedValue({});

      await productService.deleteProduct(1);

      expect(apiClient.delete).toHaveBeenCalledWith('/products/1');
    });
  });

  describe('uploadProductImage', () => {
    it('should upload product image', async () => {
      const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
      const mockResponse = { data: { image_url: 'http://example.com/image.jpg' } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await productService.uploadProductImage(1, file);

      expect(apiClient.post).toHaveBeenCalledWith(
        '/products/1/image',
        expect.any(FormData),
        expect.objectContaining({
          headers: { 'Content-Type': 'multipart/form-data' },
        })
      );
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('deleteProductImage', () => {
    it('should delete product image', async () => {
      apiClient.delete.mockResolvedValue({});

      await productService.deleteProductImage(1);

      expect(apiClient.delete).toHaveBeenCalledWith('/products/1/image');
    });
  });
});
