import { apiClient } from './api';

export const notificationService = {
  getNotifications: async (unreadOnly = false) => {
    const response = await apiClient.get('/notifications', {
      params: unreadOnly ? { unread_only: true } : {}
    });
    return response.data;
  },

  markAsRead: async (id) => {
    const response = await apiClient.post(`/notifications/${id}/read`);
    return response.data;
  },

  markAllAsRead: async () => {
    const response = await apiClient.post('/notifications/read-all');
    return response.data;
  },

  getWebSocketUrl: () => {
    const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';
    const wsBase = apiBase.replace(/^http/, 'ws');
    const token = localStorage.getItem('resq_token') || '';
    return `${wsBase}/notifications/ws?token=${encodeURIComponent(token)}`;
  }
};
