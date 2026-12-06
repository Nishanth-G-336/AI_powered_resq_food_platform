import { useState, useEffect, useCallback } from 'react';
import { ngoService } from '../services/ngoService';

export const useMatchedDonations = (radiusKm = null) => {
  const [donations, setDonations] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchDonations = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await ngoService.getMatchedDonations(radiusKm);
      // Sort by urgency score descending
      const sortedData = [...data].sort((a, b) => (b.urgencyScore || 0) - (a.urgencyScore || 0));
      setDonations(sortedData);
      setError(null);
    } catch (err) {
      setError(err.message || 'Failed to fetch matched donations');
    } finally {
      setIsLoading(false);
    }
  }, [radiusKm]);

  useEffect(() => {
    fetchDonations();
  }, [fetchDonations]);

  return { donations, setDonations, isLoading, error, refetch: fetchDonations };
};
