import { apiClient } from './api';

export const adminService = {
  getMetrics: async () => {
    const response = await apiClient.get('/admin/metrics');
    return response.data;
  },

  getUsers: async (role = 'ALL', search = '') => {
    const params = {};
    if (role && role !== 'ALL') params.role = role;
    if (search) params.search = search;
    const response = await apiClient.get('/admin/users', { params });
    return response.data;
  },

  toggleUserStatus: async (userId) => {
    const response = await apiClient.post(`/admin/users/${userId}/toggle-status`);
    return response.data;
  },

  getAllDonations: async (status = 'All', search = '') => {
    const params = {};
    if (status && status !== 'All') params.status = status;
    if (search) params.search = search;
    const response = await apiClient.get('/admin/donations', { params });
    return response.data;
  },

  deleteDonation: async (donationId) => {
    const response = await apiClient.delete(`/admin/donations/${donationId}`);
    return response.data;
  },

  getAuditLogs: async (limit = 60, action = '') => {
    const params = { limit };
    if (action) params.action = action;
    const response = await apiClient.get('/admin/audit-logs', { params });
    return Array.isArray(response.data) ? response.data : [];
  },

  runEscalationSweep: async () => {
    const response = await apiClient.post('/admin/run-escalation-sweep');
    return response.data;
  }
};
