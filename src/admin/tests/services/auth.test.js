import { describe, it, expect, beforeEach, vi } from 'vitest';
import { authService } from '../../src/services/auth';
import apiClient from '../../src/services/api';

// Mock the apiClient
vi.mock('../../src/services/api', () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
  },
}));

describe('authService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
  });

  describe('login', () => {
    it('should login successfully and store tokens', async () => {
      const mockResponse = {
        access_token: 'test-access-token',
        refresh_token: 'test-refresh-token',
        user: { id: 1, email: 'test@example.com' },
      };

      apiClient.post.mockResolvedValue(mockResponse);

      const result = await authService.login('test@example.com', 'password123');

      expect(apiClient.post).toHaveBeenCalledWith('/auth/login', {
        email: 'test@example.com',
        password: 'password123',
      });
      expect(localStorage.getItem('access_token')).toBe('test-access-token');
      expect(localStorage.getItem('refresh_token')).toBe('test-refresh-token');
      expect(result).toEqual(mockResponse);
    });

    it('should handle login errors', async () => {
      const error = new Error('Invalid credentials');
      apiClient.post.mockRejectedValue(error);

      await expect(authService.login('test@example.com', 'wrong')).rejects.toThrow();
    });
  });

  describe('logout', () => {
    it('should logout and remove tokens', async () => {
      localStorage.setItem('access_token', 'token');
      localStorage.setItem('refresh_token', 'refresh');

      apiClient.post.mockResolvedValue({});

      await authService.logout();

      expect(apiClient.post).toHaveBeenCalledWith('/auth/logout');
      expect(localStorage.getItem('access_token')).toBeNull();
      expect(localStorage.getItem('refresh_token')).toBeNull();
    });
  });

  describe('getCurrentUser', () => {
    it('should fetch current user', async () => {
      const mockUser = { id: 1, email: 'test@example.com' };
      apiClient.get.mockResolvedValue(mockUser);

      const result = await authService.getCurrentUser();

      expect(apiClient.get).toHaveBeenCalledWith('/auth/me');
      expect(result).toEqual(mockUser);
    });
  });

  describe('refreshToken', () => {
    it('should refresh token and update localStorage', async () => {
      localStorage.setItem('refresh_token', 'old-refresh-token');
      const mockResponse = { access_token: 'new-access-token' };

      apiClient.post.mockResolvedValue(mockResponse);

      const result = await authService.refreshToken();

      expect(apiClient.post).toHaveBeenCalledWith('/auth/refresh', {
        refresh_token: 'old-refresh-token',
      });
      expect(localStorage.getItem('access_token')).toBe('new-access-token');
      expect(result).toBe('new-access-token');
    });
  });

  describe('getRoles', () => {
    it('should fetch user roles', async () => {
      const mockRoles = { roles: [{ id: 1, name: 'admin' }] };
      apiClient.get.mockResolvedValue(mockRoles);

      const result = await authService.getRoles();

      expect(apiClient.get).toHaveBeenCalledWith('/auth/roles');
      expect(result).toEqual(mockRoles);
    });
  });
});
