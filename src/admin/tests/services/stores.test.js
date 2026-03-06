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

  describe('getStoreHours', () => {
    it('should fetch store hours', async () => {
      const mockHours = { data: { monday: '09:00-17:00' } };
      apiClient.get.mockResolvedValue(mockHours);

      const result = await storeService.getStoreHours(1);

      expect(apiClient.get).toHaveBeenCalledWith('/stores/1/hours');
      expect(result).toEqual(mockHours.data);
    });
  });

  describe('updateStoreHours', () => {
    it('should update store hours', async () => {
      const hoursData = { monday: '10:00-18:00' };
      const mockResponse = { data: hoursData };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await storeService.updateStoreHours(1, hoursData);

      expect(apiClient.put).toHaveBeenCalledWith('/stores/1/hours', hoursData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('getStoreLanguages', () => {
    it('should fetch store languages', async () => {
      const mockData = { data: { languages: ['en', 'fr'] } };
      apiClient.get.mockResolvedValue(mockData);

      const result = await storeService.getStoreLanguages(1);

      expect(apiClient.get).toHaveBeenCalledWith('/stores/1/languages');
      expect(result).toEqual(mockData.data);
    });
  });

  describe('updateStoreLanguages', () => {
    it('should update store languages', async () => {
      const languagesData = { languages: ['en', 'fr', 'zh'] };
      const mockResponse = { data: languagesData };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await storeService.updateStoreLanguages(1, languagesData);

      expect(apiClient.put).toHaveBeenCalledWith('/stores/1/languages', languagesData);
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
