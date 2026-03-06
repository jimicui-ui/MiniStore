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

  describe('getUser', () => {
    it('should fetch single user', async () => {
      const mockUser = { id: 1, email: 'user@example.com' };
      apiClient.get.mockResolvedValue({ data: mockUser });

      const result = await userService.getUser(1);

      expect(apiClient.get).toHaveBeenCalledWith('/users/1');
      expect(result).toEqual(mockUser);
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

  describe('updateUser', () => {
    it('should update user', async () => {
      const userData = { display_name: 'Updated Name' };
      const mockResponse = { data: { id: 1, ...userData } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await userService.updateUser(1, userData);

      expect(apiClient.put).toHaveBeenCalledWith('/users/1', userData);
      expect(result).toEqual(mockResponse.data);
    });
  });

  describe('deleteUser', () => {
    it('should delete user', async () => {
      apiClient.delete.mockResolvedValue(undefined);

      await userService.deleteUser(1);

      expect(apiClient.delete).toHaveBeenCalledWith('/users/1');
    });
  });

  describe('getUserRoles', () => {
    it('should fetch user roles', async () => {
      const mockRoles = { data: [{ id: 1, name: 'admin' }] };
      apiClient.get.mockResolvedValue(mockRoles);

      const result = await userService.getUserRoles(1);

      expect(apiClient.get).toHaveBeenCalledWith('/users/1/roles');
      expect(result).toEqual(mockRoles.data);
    });
  });

  describe('assignUserRoles', () => {
    it('should assign roles to user', async () => {
      const mockResponse = { data: { id: 1, roles: [{ id: 1, name: 'admin' }] } };
      apiClient.put.mockResolvedValue(mockResponse);

      const result = await userService.assignUserRoles(1, { role_ids: [1, 2] });

      expect(apiClient.put).toHaveBeenCalledWith('/users/1/roles', { role_ids: [1, 2] });
      expect(result).toEqual(mockResponse.data);
    });
  });
});
