import { describe, it, expect, beforeEach, vi } from 'vitest';
import { categoryService } from '../../src/services/categories';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('categoryService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('listCategories', () => {
    it('should fetch categories list', async () => {
      const mockResponse = { data: [{ id: 1, name: 'Category 1' }] };
      apiClient.get.mockResolvedValue(mockResponse);

      const result = await categoryService.listCategories({ store_id: 1 });

      expect(apiClient.get).toHaveBeenCalledWith('/categories', {
        params: { store_id: 1 },
      });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('getCategory', () => {
    it('should fetch single category', async () => {
      const mockCategory = { id: 1, name: 'Category 1' };
      apiClient.get.mockResolvedValue({ data: mockCategory });

      const result = await categoryService.getCategory(1);

      expect(apiClient.get).toHaveBeenCalledWith('/categories/1', { params: {} });
      expect(result).toEqual(mockCategory);
    });
  });

  describe('createCategory', () => {
    it('should create a new category', async () => {
      const categoryData = { store_id: 1, name: 'New Category' };
      const mockResponse = { data: { id: 1, ...categoryData } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await categoryService.createCategory(categoryData);

      expect(apiClient.post).toHaveBeenCalledWith('/categories', categoryData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('updateCategory', () => {
    it('should update existing category', async () => {
      const categoryData = { name: 'Updated Category' };
      const mockResponse = { data: { id: 1, ...categoryData } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await categoryService.updateCategory(1, categoryData);

      expect(apiClient.put).toHaveBeenCalledWith('/categories/1', categoryData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('deleteCategory', () => {
    it('should delete a category', async () => {
      apiClient.delete.mockResolvedValue({});

      await categoryService.deleteCategory(1);

      expect(apiClient.delete).toHaveBeenCalledWith('/categories/1');
    });
  });
});
