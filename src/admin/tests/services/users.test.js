import { describe, it, expect, beforeEach, vi } from 'vitest';
import { userService } from '../../src/services/users';
import apiClient from '../../src/services/api';

vi.mock('../../src/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('userService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('listUsers', () => {
    it('should fetch users list', async () => {
      const mockResponse = { data: [{ id: 1, email: 'user@example.com' }] };
      apiClient.get.mockResolvedValue(mockResponse);

      const result = await userService.listUsers({ store_id: 1 });

      expect(apiClient.get).toHaveBeenCalledWith('/users', {
        params: { store_id: 1 },
      });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('createUser', () => {
    it('should create a new user', async () => {
      const userData = { email: 'new@example.com', password: 'password123' };
      const mockResponse = { data: { id: 1, ...userData } };
      apiClient.post.mockResolvedValue(mockResponse);

      const result = await userService.createUser(userData);

      expect(apiClient.post).toHaveBeenCalledWith('/users', userData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('assignRoles', () => {
    it('should assign roles to user', async () => {
      const mockResponse = { data: { id: 1, roles: [{ id: 1, name: 'admin' }] } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await userService.assignRoles(1, [1, 2]);

      expect(apiClient.put).toHaveBeenCalledWith('/users/1/roles', { role_ids: [1, 2] });
      expect(result).toEqual(mockResponse.data);
    });
  });
});
