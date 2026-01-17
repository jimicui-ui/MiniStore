import { describe, it, expect, beforeEach, vi } from 'vitest';
import { storeService } from '../../src/services/stores';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('storeService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('getStore', () => {
    it('should fetch store details', async () => {
      const mockStore = { id: 1, name: 'Store 1' };
      apiClient.get.mockResolvedValue({ data: mockStore });

      const result = await storeService.getStore(1);

      expect(apiClient.get).toHaveBeenCalledWith('/stores/1');
      expect(result).toEqual(mockStore);
    });
  });

  describe('updateStore', () => {
    it('should update store', async () => {
      const storeData = { name: 'Updated Store' };
      const mockResponse = { data: { id: 1, ...storeData } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await storeService.updateStore(1, storeData);

      expect(apiClient.put).toHaveBeenCalledWith('/stores/1', storeData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('updateTheme', () => {
    it('should update store theme', async () => {
      const themeData = { theme_primary_color: '#000000' };
      const mockResponse = { data: themeData };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await storeService.updateTheme(1, themeData);

      expect(apiClient.put).toHaveBeenCalledWith('/stores/1/branding/theme', themeData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('uploadBrandingLogo', () => {
    it('should upload logo', async () => {
      const file = new File(['test'], 'logo.jpg', { type: 'image/jpeg' });
      const mockResponse = { data: { logo_url: 'http://example.com/logo.jpg' } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await storeService.uploadBrandingLogo(1, file);

      expect(apiClient.post).toHaveBeenCalledWith(
        '/stores/1/branding/logo',
        expect.any(FormData),
        expect.objectContaining({
          headers: { 'Content-Type': 'multipart/form-data' },
        })
      );
      expect(result).toEqual(mockResponse.data);
    });
  });
});
