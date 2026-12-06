import { useState, useEffect, useCallback } from 'react';
import { apiClient } from '../services/api';

/**
 * Manages browser Geolocation permission checks, explicit in-app consent,
 * and live permission change listeners before enabling real-time GPS tracking.
 *
 * States:
 * - 'checking'      : Initial probe of navigator.permissions
 * - 'prompt'        : Browser will ask user when requested
 * - 'granted'       : Browser & user granted location access
 * - 'denied'        : Blocked at browser/OS level (requires site settings reset)
 * - 'denied_in_app' : User declined in-app consent dialog (fallback mode)
 * - 'unsupported'   : Browser lacks geolocation or secure context
 */
export const useLocationPermission = () => {
  const [permissionState, setPermissionState] = useState('checking');
  const [inAppConsent, setInAppConsent] = useState(() => {
    return localStorage.getItem('resq_gps_consent') === 'granted';
  });
  const [permissionError, setPermissionError] = useState(null);

  const checkBrowserPermission = useCallback(async () => {
    if (typeof window === 'undefined' || !('geolocation' in navigator)) {
      setPermissionState('unsupported');
      setPermissionError('Geolocation API is not supported by this browser or device.');
      return 'unsupported';
    }

    if (!window.isSecureContext && window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
      setPermissionState('unsupported');
      setPermissionError('Real-time GPS tracking requires an HTTPS secure connection.');
      return 'unsupported';
    }

    try {
      if (navigator.permissions && navigator.permissions.query) {
        const statusObj = await navigator.permissions.query({ name: 'geolocation' });
        setPermissionState(statusObj.state);

        statusObj.onchange = () => {
          setPermissionState(statusObj.state);
          if (statusObj.state === 'denied') {
            setInAppConsent(false);
            localStorage.removeItem('resq_gps_consent');
          }
        };
        return statusObj.state;
      } else {
        setPermissionState('prompt');
        return 'prompt';
      }
    } catch {
      setPermissionState('prompt');
      return 'prompt';
    }
  }, []);

  useEffect(() => {
    checkBrowserPermission();
  }, [checkBrowserPermission]);

  const logPermissionDecision = async (decision, reason = null) => {
    try {
      await apiClient.post('/volunteer/location-permission', {
        status: decision,
        reason
      });
    } catch {
      // Non-blocking audit call
    }
  };

  /**
   * Triggers native browser geolocation prompt after explicit user consent.
   */
  const requestLocationAccess = useCallback(() => {
    return new Promise((resolve) => {
      if (!('geolocation' in navigator)) {
        setPermissionState('unsupported');
        resolve({ granted: false, state: 'unsupported', error: 'Geolocation not supported.' });
        return;
      }

      setPermissionError(null);
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          setPermissionState('granted');
          setInAppConsent(true);
          localStorage.setItem('resq_gps_consent', 'granted');
          logPermissionDecision('granted', 'User granted precise foreground geolocation');
          resolve({ granted: true, state: 'granted', coords: pos.coords });
        },
        (err) => {
          let nextState = 'denied';
          let errMsg = 'Location access was denied. Using route waypoint coordinates instead.';

          if (err.code === 1) {
            // PERMISSION_DENIED
            nextState = 'denied';
            errMsg = 'Location permission denied by browser/device settings.';
            setInAppConsent(false);
            localStorage.removeItem('resq_gps_consent');
            logPermissionDecision('denied', err.message || 'Browser PERMISSION_DENIED');
          } else if (err.code === 2) {
            // POSITION_UNAVAILABLE
            nextState = 'prompt';
            errMsg = 'GPS signal unavailable. Please ensure device location services are turned on.';
          } else if (err.code === 3) {
            // TIMEOUT
            nextState = 'prompt';
            errMsg = 'Location request timed out. Please try again outdoors or near a window.';
          }

          setPermissionState(nextState);
          setPermissionError(errMsg);
          resolve({ granted: false, state: nextState, error: errMsg });
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 0
        }
      );
    });
  }, []);

  const denyInAppAccess = useCallback(() => {
    setInAppConsent(false);
    localStorage.setItem('resq_gps_consent', 'denied');
    setPermissionState((prev) => (prev === 'denied' ? 'denied' : 'denied_in_app'));
    setPermissionError('Real-time GPS sharing declined. Map remains in static waypoint mode.');
    logPermissionDecision('denied_in_app', 'User declined real-time tracking in consent modal');
  }, []);

  const resetInAppConsent = useCallback(() => {
    localStorage.removeItem('resq_gps_consent');
    setInAppConsent(false);
    setPermissionError(null);
    checkBrowserPermission();
  }, [checkBrowserPermission]);

  const isReadyToTrack = permissionState === 'granted' && inAppConsent;

  return {
    permissionState,
    inAppConsent,
    isReadyToTrack,
    permissionError,
    checkBrowserPermission,
    requestLocationAccess,
    denyInAppAccess,
    resetInAppConsent
  };
};
