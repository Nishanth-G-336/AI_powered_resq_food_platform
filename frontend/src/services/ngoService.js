import { apiClient } from './api';

export const ngoService = {
  getNgoProfile: async () => {
    const response = await apiClient.get('/ngo/profile');
    return response.data;
  },

  getMatchedDonations: async (radiusKm = null) => {
    const params = radiusKm ? { radius_km: radiusKm } : {};
    const response = await apiClient.get('/ngo/matches', { params });
    return Array.isArray(response.data) ? response.data : [];
  },

  getDonationHistory: async () => {
    const response = await apiClient.get('/ngo/history');
    return Array.isArray(response.data) ? response.data : [];
  },

  acceptMatch: async (matchId) => {
    const rawId = String(matchId);
    const donationId = rawId.startsWith('m_') ? rawId.replace('m_', '') : rawId;
    const response = await apiClient.post(`/ngo/matches/${donationId}/accept`);
    return response.data;
  },

  rejectMatch: async (matchId) => {
    const rawId = String(matchId);
    const donationId = rawId.startsWith('m_') ? rawId.replace('m_', '') : rawId;
    const response = await apiClient.post(`/ngo/matches/${donationId}/reject`);
    return response.data;
  }
};
