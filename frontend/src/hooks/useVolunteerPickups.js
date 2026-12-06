import { useState, useEffect, useCallback } from 'react';
import { volunteerService } from '../services/volunteerService';

export const useVolunteerPickups = () => {
  const [profile, setProfile] = useState(null);
  const [isAvailable, setIsAvailable] = useState(true);
  const [stats, setStats] = useState({
    deliveriesCompleted: 0,
    distanceCoveredKm: 0,
    activePickups: 0,
    mealsRescued: 0
  });
  const [activePickup, setActivePickup] = useState(null);
  const [incomingAssignment, setIncomingAssignment] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [profileData, statsData, activeData] = await Promise.all([
        volunteerService.getVolunteerProfile(),
        volunteerService.getVolunteerStats(),
        volunteerService.getActivePickup()
      ]);

      setProfile(profileData);
      setIsAvailable(Boolean(profileData.isAvailable));
      setStats(statsData);
      setActivePickup(activeData);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to load volunteer details');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const toggleAvailability = async () => {
    const nextState = !isAvailable;
    setIsAvailable(nextState);
    try {
      await volunteerService.updateAvailability(nextState);
    } catch (err) {
      setIsAvailable(!nextState);
      setError(err.response?.data?.detail || 'Could not update availability');
    }
  };

  const simulateNewAssignment = async () => {
    if (!isAvailable) {
      return { success: false, reason: 'Please set availability to Online first.' };
    }
    try {
      const available = await volunteerService.getAvailablePickups();
      if (available && available.length > 0) {
        setIncomingAssignment(available[0]);
        return { success: true, assignment: available[0] };
      }
      return { success: false, reason: 'No unclaimed NGO-matched donations are currently awaiting pickup.' };
    } catch (err) {
      return { success: false, reason: err.response?.data?.detail || 'Failed to poll dispatch queue.' };
    }
  };

  const acceptAssignment = async (assignment) => {
    setActionLoading(true);
    try {
      const target = assignment || incomingAssignment;
      if (!target) return;
      const pickup = await volunteerService.acceptAssignment(target);
      if (pickup) {
        setActivePickup(pickup);
        setIncomingAssignment(null);
        const updatedStats = await volunteerService.getVolunteerStats();
        setStats(updatedStats);
      }
    } finally {
      setActionLoading(false);
    }
  };

  const declineAssignment = async () => {
    setIncomingAssignment(null);
  };

  const confirmPickup = async () => {
    if (!activePickup) return;
    setActionLoading(true);
    try {
      const pickup = await volunteerService.updatePickupStage(activePickup.id, 'PICKED_UP');
      if (pickup) {
        setActivePickup(pickup);
      }
    } finally {
      setActionLoading(false);
    }
  };

  const confirmDelivery = async ({ otp, podPhotoUrl } = {}) => {
    if (!activePickup) return { success: false, error: 'No active pickup' };
    setActionLoading(true);
    try {
      const pickup = await volunteerService.updatePickupStage(activePickup.id, 'DELIVERED', {
        otp,
        podPhotoUrl
      });
      if (pickup) {
        setActivePickup(pickup);
        const updatedStats = await volunteerService.getVolunteerStats();
        setStats(updatedStats);
      }
      return { success: true, pickup };
    } catch (err) {
      const detail = err.response?.data?.detail || err.message || 'Verification failed';
      return { success: false, error: detail };
    } finally {
      setActionLoading(false);
    }
  };

  const dismissCompletedDelivery = async () => {
    setActionLoading(true);
    try {
      await volunteerService.clearCompletedPickup();
      setActivePickup(null);
      const updatedStats = await volunteerService.getVolunteerStats();
      setStats(updatedStats);
    } finally {
      setActionLoading(false);
    }
  };

  return {
    profile,
    isAvailable,
    stats,
    activePickup,
    incomingAssignment,
    isLoading,
    actionLoading,
    error,
    toggleAvailability,
    simulateNewAssignment,
    acceptAssignment,
    declineAssignment,
    confirmPickup,
    confirmDelivery,
    dismissCompletedDelivery,
    refetch: fetchData
  };
};
