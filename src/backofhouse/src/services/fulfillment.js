import apiClient from './api';

export const fulfillmentService = {
  // Start fulfillment (mark as working)
  startFulfillment: async (orderId) => {
    const response = await apiClient.post(`/orders/${orderId}/fulfillment/start`);
    return response.data || response;
  },

  // Get prep queue
  getQueue: async (params) => {
    const response = await apiClient.get('/fulfillment/queue', { params });
    return response;
  },

  // Get fulfillment task for an order
  getTaskByOrderId: async (orderId) => {
    const response = await apiClient.get(`/fulfillment/orders/${orderId}/task`);
    return response.data || response;
  },

  // Reassign task to different user
  reassignTask: async (taskId, userId = null) => {
    const body = userId ? { user_id: userId } : {};
    const response = await apiClient.put(`/fulfillment/tasks/${taskId}/assign`, body);
    return response.data || response;
  },

  // Complete fulfillment task
  completeTask: async (taskId) => {
    const response = await apiClient.put(`/fulfillment/tasks/${taskId}/complete`);
    return response.data || response;
  },

  // Cancel fulfillment task
  cancelTask: async (taskId) => {
    const response = await apiClient.put(`/fulfillment/tasks/${taskId}/cancel`);
    return response.data || response;
  },
};
