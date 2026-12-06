import { apiClient } from './api';

export const volunteerService = {
  getVolunteerProfile: async () => {
    const response = await apiClient.get('/volunteer/profile');
    return response.data;
  },

  updateAvailability: async (isAvailable) => {
    const response = await apiClient.post('/volunteer/availability', { isAvailable });
    return response.data;
  },

  getVolunteerStats: async () => {
    const response = await apiClient.get('/volunteer/stats');
    return response.data;
  },

  getAvailablePickups: async () => {
    const response = await apiClient.get('/volunteer/available');
    return Array.isArray(response.data) ? response.data : [];
  },

  getActivePickup: async () => {
    const response = await apiClient.get('/volunteer/active');
    return response.data;
  },

  acceptAssignment: async (assignment) => {
    const response = await apiClient.post('/volunteer/accept', {
      id: assignment.id,
      donationId: assignment.donationId
    });
    return response.data?.pickup || response.data;
  },

  updatePickupStage: async (pickupId, newStage, extra = {}) => {
    const response = await apiClient.post('/volunteer/update-stage', {
      pickupId,
      stage: newStage,
      otp: extra.otp || undefined,
      podPhotoUrl: extra.podPhotoUrl || undefined
    });
    return response.data?.pickup || response.data;
  },

  clearCompletedPickup: async () => {
    await apiClient.post('/volunteer/clear-active');
    return true;
  },

  getDeliveryHistory: async () => {
    const response = await apiClient.get('/volunteer/history');
    return Array.isArray(response.data) ? response.data : [];
  }
};
