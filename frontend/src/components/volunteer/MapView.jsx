import React, { useEffect, useRef, useState, useCallback } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {
  BiCrosshair,
  BiCompass,
  BiLockOpenAlt,
  BiBlock
} from 'react-icons/bi';
import { apiClient } from '../../services/api';
import { useLocationPermission } from '../../hooks/useLocationPermission';
import LocationPermissionModal from './LocationPermissionModal';

// Default Chennai coordinates for fallback waypoint display when GPS is denied/inactive
const DEFAULT_LOCATIONS = {
  volunteer: { lat: 13.0450, lng: 80.2310, label: 'Volunteer Courier' },
  donor: { lat: 13.0418, lng: 80.2341, label: 'Green Harvest Bakery' },
  ngo: { lat: 13.0850, lng: 80.2101, label: 'Hope Foundation' }
};

const MapView = ({ pickup, className = '' }) => {
  const mapContainerRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markersRef = useRef({});
  const polylineRef = useRef([]);
  const accuracyCircleRef = useRef(null);
  const watchIdRef = useRef(null);

  const [isGpsActive, setIsGpsActive] = useState(false);
  const [gpsError, setGpsError] = useState(null);
  const [activeFocus, setActiveFocus] = useState('all'); // 'all' | 'volunteer' | 'donor' | 'ngo'
  const [showPermissionModal, setShowPermissionModal] = useState(false);
  const [currentVolunteerPos, setCurrentVolunteerPos] = useState(
    pickup?.volunteerLocation || DEFAULT_LOCATIONS.volunteer
  );

  const {
    permissionState,
    isReadyToTrack,
    permissionError,
    checkBrowserPermission,
    requestLocationAccess,
    denyInAppAccess
  } = useLocationPermission();

  const donorLocation = pickup?.donorLocation || DEFAULT_LOCATIONS.donor;
  const ngoLocation = pickup?.ngoLocation || DEFAULT_LOCATIONS.ngo;
  const stage = pickup?.stage || 'ASSIGNED';
  const donorName = pickup?.donorName || 'Donor Location';
  const ngoName = pickup?.ngoName || 'NGO Location';
  const totalDistance = pickup?.totalDistance || '5.2 km';
  const eta = pickup?.estimatedTime || '22 mins';

  const createCustomIcon = (type, label, pulse = false) => {
    let bgColor = 'bg-cyan-500';
    let borderColor = 'border-white';
    let iconSvg = '';
    let labelPosition = '-top-9';
    let labelBg = 'bg-slate-900/90 text-white border-slate-700';

    if (type === 'volunteer') {
      bgColor = 'bg-cyan-500 ring-4 ring-cyan-400/30';
      iconSvg = `<svg class="w-4 h-4 text-white transform rotate-45" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2L4.5 20.29l.71.71L12 18l6.79 3 .71-.71z"/></svg>`;
      labelPosition = 'top-10';
      labelBg = 'bg-cyan-950/95 text-cyan-200 border-cyan-600';
    } else if (type === 'donor') {
      bgColor = 'bg-emerald-600 ring-4 ring-emerald-400/30';
      iconSvg = `<svg class="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 24 24"><path d="M20 4H4v2h16V4zm1 10v-2l-1-5H4l-1 5v2h1v6h10v-6h4v6h2v-6h1zm-9 4H6v-4h6v4z"/></svg>`;
      labelPosition = '-top-9';
      labelBg = 'bg-slate-900/95 text-emerald-300 border-emerald-600/60';
    } else {
      bgColor = 'bg-indigo-600 ring-4 ring-indigo-400/30';
      iconSvg = `<svg class="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 24 24"><path d="M12 3L2 12h3v8h14v-8h3L12 3zm-2 15H8v-4h2v4zm6 0h-2v-4h2v4z"/></svg>`;
      labelPosition = '-top-9';
      labelBg = 'bg-slate-900/95 text-indigo-300 border-indigo-600/60';
    }

    const html = `
      <div class="relative group flex items-center justify-center -translate-x-1/2 -translate-y-1/2">
        ${pulse ? '<span class="absolute -inset-2 rounded-full bg-cyan-400 opacity-60 animate-ping"></span>' : ''}
        <div class="relative w-9 h-9 rounded-full ${bgColor} border-2 ${borderColor} shadow-lg flex items-center justify-center cursor-pointer transform hover:scale-110 transition-transform">
          ${iconSvg}
        </div>
        <div class="absolute left-1/2 -translate-x-1/2 ${labelPosition} ${labelBg} text-[10px] font-semibold px-2 py-0.5 rounded shadow whitespace-nowrap pointer-events-none border">
          ${label}
        </div>
      </div>
    `;

    return L.divIcon({
      html,
      className: 'resq-custom-marker',
      iconSize: [36, 36],
      iconAnchor: [18, 18],
      popupAnchor: [0, -20]
    });
  };

  // 1. Initialize Leaflet OSM Map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    if (!mapInstanceRef.current) {
      const map = L.map(mapContainerRef.current, {
        center: [donorLocation.lat, donorLocation.lng],
        zoom: 13,
        zoomControl: false,
        attributionControl: false
      });

      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        subdomains: ['a', 'b', 'c']
      }).addTo(map);

      L.control.attribution({ position: 'bottomright', prefix: false })
        .addAttribution('&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap</a>')
        .addTo(map);

      mapInstanceRef.current = map;
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, [donorLocation.lat, donorLocation.lng]);

  // 2. Render Markers & Route Polylines
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;

    Object.values(markersRef.current).forEach(marker => marker.remove());
    polylineRef.current.forEach(line => line.remove());
    polylineRef.current = [];

    const volMarker = L.marker([currentVolunteerPos.lat, currentVolunteerPos.lng], {
      icon: createCustomIcon('volunteer', isGpsActive ? 'You (Live GPS)' : 'You (Courier)', isGpsActive)
    })
      .bindPopup(`<div class="p-1"><p class="font-bold text-xs">Volunteer Courier</p><p class="text-[11px] text-gray-600">${isGpsActive ? 'Live GPS Tracking Enabled' : 'Static Waypoint Mode'}</p></div>`)
      .addTo(map);

    const donorMarker = L.marker([donorLocation.lat, donorLocation.lng], {
      icon: createCustomIcon('donor', `Pickup: ${donorName}`)
    })
      .bindPopup(`<div class="p-1"><p class="font-bold text-xs text-emerald-700">Pickup Location</p><p class="text-xs font-semibold">${donorName}</p><p class="text-[10px] text-gray-500">${pickup?.donorAddress || 'T. Nagar, Chennai'}</p></div>`)
      .addTo(map);

    const ngoMarker = L.marker([ngoLocation.lat, ngoLocation.lng], {
      icon: createCustomIcon('ngo', `Dropoff: ${ngoName}`)
    })
      .bindPopup(`<div class="p-1"><p class="font-bold text-xs text-indigo-700">Dropoff Location</p><p class="text-xs font-semibold">${ngoName}</p><p class="text-[10px] text-gray-500">${pickup?.ngoAddress || 'Anna Nagar, Chennai'}</p></div>`)
      .addTo(map);

    markersRef.current = {
      volunteer: volMarker,
      donor: donorMarker,
      ngo: ngoMarker
    };

    const leg1Line = L.polyline(
      [[currentVolunteerPos.lat, currentVolunteerPos.lng], [donorLocation.lat, donorLocation.lng]],
      {
        color: stage === 'ASSIGNED' ? '#f59e0b' : '#10b981',
        weight: 4,
        dashArray: stage === 'ASSIGNED' ? '6, 8' : undefined,
        opacity: 0.85
      }
    ).addTo(map);

    const leg2Line = L.polyline(
      [[donorLocation.lat, donorLocation.lng], [ngoLocation.lat, ngoLocation.lng]],
      {
        color: stage === 'PICKED_UP' ? '#6366f1' : '#94a3b8',
        weight: 4,
        dashArray: stage === 'PICKED_UP' ? '6, 8' : '4, 4',
        opacity: stage === 'PICKED_UP' ? 0.9 : 0.5
      }
    ).addTo(map);

    polylineRef.current = [leg1Line, leg2Line];

    const allPoints = [
      [currentVolunteerPos.lat, currentVolunteerPos.lng],
      [donorLocation.lat, donorLocation.lng],
      [ngoLocation.lat, ngoLocation.lng]
    ];
    map.fitBounds(allPoints, { padding: [50, 50], maxZoom: 15 });
  }, [currentVolunteerPos, donorLocation, ngoLocation, stage, donorName, ngoName, isGpsActive, pickup?.donorAddress, pickup?.ngoAddress]);

  const stopGpsWatch = useCallback(() => {
    if (watchIdRef.current !== null) {
      navigator.geolocation.clearWatch(watchIdRef.current);
      watchIdRef.current = null;
    }
    if (accuracyCircleRef.current) {
      accuracyCircleRef.current.remove();
      accuracyCircleRef.current = null;
    }
    setIsGpsActive(false);
  }, []);

  // 3. Start Watch Position ONLY after permissions are explicitly verified & granted
  const startLiveTrackingWatch = useCallback(() => {
    if (!('geolocation' in navigator)) {
      setGpsError('Geolocation is not supported by your browser.');
      return;
    }

    if (watchIdRef.current !== null) {
      navigator.geolocation.clearWatch(watchIdRef.current);
      watchIdRef.current = null;
    }
    setGpsError(null);
    setIsGpsActive(true);

    const id = navigator.geolocation.watchPosition(
      (pos) => {
        const { latitude, longitude, accuracy } = pos.coords;
        setCurrentVolunteerPos({ lat: latitude, lng: longitude, label: 'Live Courier Position' });
        setIsGpsActive(true);
        setGpsError(null);

        apiClient.post('/volunteer/location', {
          lat: latitude,
          lng: longitude,
          accuracy: accuracy || 10.0,
          heading: pos.coords.heading || null,
          speed: pos.coords.speed || null
        }).catch(() => {});

        const map = mapInstanceRef.current;
        if (map) {
          if (accuracyCircleRef.current) {
            accuracyCircleRef.current.setLatLng([latitude, longitude]);
            accuracyCircleRef.current.setRadius(accuracy);
          } else {
            accuracyCircleRef.current = L.circle([latitude, longitude], {
              radius: accuracy,
              color: '#38bdf8',
              fillColor: '#38bdf8',
              fillOpacity: 0.15,
              weight: 1
            }).addTo(map);
          }
        }
      },
      (err) => {
        console.warn('Geolocation tracking error:', err.message);
        if (err.code === 1) {
          setGpsError('Location permission revoked. Switched back to static route mode.');
          stopGpsWatch();
        } else {
          // Keep live tracking active during brief signal/stationary timeouts
          setGpsError('Waiting for next GPS coordinate update...');
        }
      },
      {
        enableHighAccuracy: true,
        timeout: 20000,
        maximumAge: 10000
      }
    );

    watchIdRef.current = id;
  }, [stopGpsWatch]);

  // Guarded GPS toggle enforcing the pre-tracking permission request process
  const handleToggleGps = useCallback(async () => {
    if (isGpsActive) {
      stopGpsWatch();
      setGpsError(null);
      return;
    }

    // Check permission before enabling real-time tracking
    const currentBrowserState = await checkBrowserPermission();
    if (currentBrowserState === 'granted' && isReadyToTrack) {
      startLiveTrackingWatch();
    } else {
      // Prompt user via transparent in-app permission workflow first
      setShowPermissionModal(true);
    }
  }, [isGpsActive, stopGpsWatch, checkBrowserPermission, isReadyToTrack, startLiveTrackingWatch]);

  const handleGrantPermission = async () => {
    const result = await requestLocationAccess();
    if (result.granted) {
      if (result.coords) {
        const { latitude, longitude, accuracy } = result.coords;
        setCurrentVolunteerPos({ lat: latitude, lng: longitude, label: 'Live Courier Position' });
        setIsGpsActive(true);
        apiClient.post('/volunteer/location', {
          lat: latitude,
          lng: longitude,
          accuracy: accuracy || 10.0
        }).catch(() => {});
      }
      setShowPermissionModal(false);
      startLiveTrackingWatch();
    }
  };

  const handleDenyPermission = () => {
    denyInAppAccess();
    stopGpsWatch();
    setShowPermissionModal(false);
  };

  const handleRecheckPermission = async () => {
    const st = await checkBrowserPermission();
    if (st === 'granted') {
      const res = await requestLocationAccess();
      if (res.granted) {
        setShowPermissionModal(false);
        startLiveTrackingWatch();
      }
    }
  };

  // Stop tracking automatically if browser permission gets revoked
  useEffect(() => {
    if (permissionState === 'denied' && isGpsActive) {
      stopGpsWatch();
    }
  }, [permissionState, isGpsActive, stopGpsWatch]);

  useEffect(() => {
    return () => {
      if (watchIdRef.current !== null) {
        navigator.geolocation.clearWatch(watchIdRef.current);
      }
    };
  }, []);

  const handleFocus = (target) => {
    setActiveFocus(target);
    const map = mapInstanceRef.current;
    if (!map) return;

    if (target === 'all') {
      const allPoints = [
        [currentVolunteerPos.lat, currentVolunteerPos.lng],
        [donorLocation.lat, donorLocation.lng],
        [ngoLocation.lat, ngoLocation.lng]
      ];
      map.fitBounds(allPoints, { padding: [40, 40] });
    } else if (target === 'volunteer') {
      map.flyTo([currentVolunteerPos.lat, currentVolunteerPos.lng], 16, { duration: 1 });
      markersRef.current.volunteer?.openPopup();
    } else if (target === 'donor') {
      map.flyTo([donorLocation.lat, donorLocation.lng], 16, { duration: 1 });
      markersRef.current.donor?.openPopup();
    } else if (target === 'ngo') {
      map.flyTo([ngoLocation.lat, ngoLocation.lng], 16, { duration: 1 });
      markersRef.current.ngo?.openPopup();
    }
  };

  const targetDestination = stage === 'ASSIGNED' ? donorLocation : ngoLocation;
  const googleMapsUrl = `https://www.google.com/maps/dir/?api=1&origin=${currentVolunteerPos.lat},${currentVolunteerPos.lng}&destination=${targetDestination.lat},${targetDestination.lng}&travelmode=driving`;

  const displayError = gpsError || permissionError;

  const getPermissionBadge = () => {
    if (isGpsActive) {
      return { text: 'GPS Permission: Granted (Live)', cls: 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40' };
    }
    if (permissionState === 'denied' || permissionState === 'denied_in_app') {
      return { text: 'GPS Permission: Denied (Static)', cls: 'bg-rose-500/20 text-rose-300 border-rose-500/40' };
    }
    if (permissionState === 'granted') {
      return { text: 'GPS Permission: Ready', cls: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' };
    }
    return { text: 'GPS Permission: Prompt Required', cls: 'bg-amber-500/20 text-amber-300 border-amber-500/40' };
  };

  const permBadge = getPermissionBadge();

  return (
    <>
      <div className={`relative w-full rounded-2xl overflow-hidden border border-gray-200/90 bg-slate-900 shadow-md select-none ${className}`}>
        <div ref={mapContainerRef} className="relative w-full h-80 sm:h-96 z-0" />

        {/* Floating Header Badge & Permission Status */}
        <div className="absolute top-3 left-3 z-[1000] flex flex-col gap-1.5 pointer-events-auto">
          <div className="bg-slate-900/90 backdrop-blur-md border border-slate-700/80 rounded-xl px-3.5 py-2 shadow-lg text-white flex items-center gap-2.5">
            <span className="relative flex h-2.5 w-2.5">
              <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${isGpsActive ? 'bg-cyan-400' : 'bg-emerald-400'}`}></span>
              <span className={`relative inline-flex rounded-full h-2.5 w-2.5 ${isGpsActive ? 'bg-cyan-500' : 'bg-emerald-500'}`}></span>
            </span>
            <div>
              <div className="flex items-center gap-2">
                <p className="text-[10px] text-emerald-400 font-bold uppercase tracking-wider">
                  {isGpsActive ? 'Live GPS Active' : 'Real Cartography (OSM)'}
                </p>
                <span className="text-[9px] bg-slate-800 text-slate-300 px-1.5 py-0.2 rounded border border-slate-700 font-mono">
                  Leaflet
                </span>
              </div>
              <p className="text-xs font-semibold text-gray-100">
                {totalDistance} total • {eta} ETA
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={() => setShowPermissionModal(true)}
            className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[10px] font-bold border backdrop-blur-md self-start cursor-pointer transition-opacity hover:opacity-90 ${permBadge.cls}`}
            title="Inspect or manage real-time tracking permissions"
          >
            {permissionState === 'denied' || permissionState === 'denied_in_app' ? (
              <BiBlock size={12} />
            ) : (
              <BiLockOpenAlt size={12} />
            )}
            <span>{permBadge.text}</span>
          </button>

          {displayError && (
            <div className="bg-amber-950/90 border border-amber-600/50 text-amber-200 text-[10px] px-2.5 py-1 rounded-lg backdrop-blur-sm max-w-xs">
              {displayError}
            </div>
          )}
        </div>

        {/* Top-Right Control Toolbar */}
        <div className="absolute top-3 right-3 z-[1000] flex flex-col items-end gap-2 pointer-events-auto">
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={handleToggleGps}
              title={isGpsActive ? 'Turn off live GPS streaming' : 'Request location permission & enable live GPS tracking'}
              className={`flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-semibold shadow-md transition-all cursor-pointer ${
                isGpsActive
                  ? 'bg-cyan-500 text-white shadow-cyan-500/40'
                  : 'bg-slate-900/90 text-gray-200 border border-slate-700 hover:bg-slate-800'
              }`}
            >
              <BiCrosshair size={15} className={isGpsActive ? 'animate-spin' : ''} />
              <span>{isGpsActive ? 'GPS On' : 'Enable Live Tracking'}</span>
            </button>

            <a
              href={googleMapsUrl}
              target="_blank"
              rel="noopener noreferrer"
              title="Open turn-by-turn navigation in Google Maps app"
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white shadow-md transition-colors"
            >
              <BiCompass size={15} />
              <span className="hidden sm:inline">Google Maps</span>
            </a>
          </div>

          {/* View Focus Filters */}
          <div className="bg-slate-900/90 backdrop-blur-md border border-slate-700 rounded-lg p-1 flex gap-1 shadow-md">
            <button
              type="button"
              onClick={() => handleFocus('all')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'all' ? 'bg-emerald-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
            >
              Full Route
            </button>
            <button
              type="button"
              onClick={() => handleFocus('volunteer')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'volunteer' ? 'bg-cyan-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
            >
              You
            </button>
            <button
              type="button"
              onClick={() => handleFocus('donor')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'donor' ? 'bg-emerald-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
            >
              Pickup
            </button>
            <button
              type="button"
              onClick={() => handleFocus('ngo')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'ngo' ? 'bg-indigo-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
            >
              Dropoff
            </button>
          </div>
        </div>

        {/* Bottom Floating Legend Bar */}
        <div className="absolute bottom-3 inset-x-3 sm:inset-x-auto sm:left-3 z-[1000] pointer-events-auto">
          <div className="bg-slate-900/90 backdrop-blur-md border border-slate-700/80 rounded-xl px-3 py-1.5 shadow-lg flex items-center justify-between sm:justify-start gap-3.5 text-xs text-gray-200">
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-400 shadow-sm shadow-cyan-400"></span>
              <span className="font-medium text-[11px]">Courier (You)</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 shadow-sm shadow-emerald-500"></span>
              <span className="font-medium text-[11px] line-clamp-1">{donorName}</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 shadow-sm shadow-indigo-500"></span>
              <span className="font-medium text-[11px] line-clamp-1">{ngoName}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Explicit Real-Time Tracking Permission Modal */}
      <LocationPermissionModal
        isOpen={showPermissionModal}
        permissionState={permissionState}
        permissionError={displayError}
        onGrant={handleGrantPermission}
        onDeny={handleDenyPermission}
        onRecheck={handleRecheckPermission}
        onClose={() => setShowPermissionModal(false)}
      />
    </>
  );
};

export default MapView;
