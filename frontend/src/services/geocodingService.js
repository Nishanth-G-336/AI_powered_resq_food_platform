import { apiClient } from './api';

export const geocodingService = {
  /**
   * Search an address string to get geocoded latitude & longitude suggestions
   */
  searchAddress: async (query) => {
    if (!query || query.trim().length < 2) return [];
    try {
      const response = await apiClient.get('/geocoding/search', {
        params: { q: query.trim(), limit: 5 }
      });
      return Array.isArray(response.data) ? response.data : [];
    } catch (err) {
      console.warn('Geocoding search failed, using local fallback:', err);
      return [
        {
          display_name: `${query.trim()}, Chennai, Tamil Nadu, India`,
          lat: 13.0418,
          lon: 80.2341,
          type: 'address',
          source: 'local_fallback'
        }
      ];
    }
  },

  /**
   * Reverse geocode device GPS coordinates into human-readable street address
   */
  reverseGeocode: async (lat, lon) => {
    try {
      const response = await apiClient.get('/geocoding/reverse', {
        params: { lat, lon }
      });
      return response.data;
    } catch (err) {
      console.warn('Reverse geocode failed:', err);
      return {
        display_name: `Location (${lat.toFixed(4)}, ${lon.toFixed(4)})`,
        lat,
        lon
      };
    }
  }
};
