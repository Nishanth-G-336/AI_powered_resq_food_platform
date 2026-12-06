import React, { useState } from 'react';
import {
  BiMapPin,
  BiShieldQuarter,
  BiNavigation,
  BiLockAlt,
  BiErrorCircle,
  BiRefresh,
  BiCheckCircle,
  BiX
} from 'react-icons/bi';

const LocationPermissionModal = ({
  isOpen,
  permissionState,
  permissionError,
  onGrant,
  onDeny,
  onRecheck,
  onClose
}) => {
  const [requesting, setRequesting] = useState(false);

  if (!isOpen) return null;

  const isBrowserBlocked = permissionState === 'denied';
  const isUnsupported = permissionState === 'unsupported';

  const handleAllowClick = async () => {
    setRequesting(true);
    try {
      await onGrant();
    } finally {
      setRequesting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-[2000] overflow-y-auto">
      <div className="fixed inset-0 bg-slate-900/65 backdrop-blur-xs transition-opacity" onClick={onClose} />

      <div className="flex min-h-full items-center justify-center p-4">
        <div className="relative bg-white rounded-3xl max-w-lg w-full shadow-2xl border border-gray-200 overflow-hidden animate-in zoom-in-95 duration-200">
          {/* Header Banner */}
          <div className="bg-gradient-to-r from-slate-900 via-emerald-950 to-slate-900 p-5 sm:p-6 text-white flex items-start justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-11 h-11 rounded-2xl bg-cyan-500/20 border border-cyan-400/40 text-cyan-300 flex items-center justify-center shrink-0">
                <BiNavigation size={24} />
              </div>
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-300">
                  Real-Time Tracking Access
                </span>
                <h3 className="text-lg font-extrabold text-white leading-tight mt-0.5">
                  Location Permission Required
                </h3>
              </div>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/10 transition-colors cursor-pointer"
              aria-label="Close permission dialog"
            >
              <BiX size={22} />
            </button>
          </div>

          <div className="p-5 sm:p-6 space-y-5 text-sm">
            {/* Permission Error / Blocked Alert */}
            {(isBrowserBlocked || isUnsupported || permissionError) && (
              <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 text-xs flex items-start gap-2.5">
                <BiErrorCircle size={18} className="text-amber-600 shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <p className="font-bold">
                    {isBrowserBlocked
                      ? 'Location Access Currently Blocked by Browser'
                      : isUnsupported
                      ? 'Geolocation Unavailable'
                      : 'Location Notice'}
                  </p>
                  <p className="text-amber-800 leading-relaxed">
                    {permissionError ||
                      'Your browser blocked location permissions. Update site permissions in your address bar to enable live GPS.'}
                  </p>
                </div>
              </div>
            )}

            {/* Required Permissions List */}
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-gray-500 mb-2.5">
                Required Permissions & Purpose
              </p>
              <div className="space-y-2.5">
                <div className="flex items-start gap-3 p-3 rounded-xl bg-gray-50 border border-gray-200/80">
                  <BiMapPin size={20} className="text-emerald-600 shrink-0 mt-0.5" />
                  <div>
                    <p className="text-xs font-bold text-gray-900">Precise GPS Location (High Accuracy)</p>
                    <p className="text-[11px] text-gray-600 mt-0.5">
                      Reads real-time latitude, longitude, and accuracy radius from your device to plot your live courier pin and calculate dynamic ETAs.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 rounded-xl bg-gray-50 border border-gray-200/80">
                  <BiShieldQuarter size={20} className="text-cyan-600 shrink-0 mt-0.5" />
                  <div>
                    <p className="text-xs font-bold text-gray-900">Active Rescue Telemetry Broadcast</p>
                    <p className="text-[11px] text-gray-600 mt-0.5">
                      Streams live location updates exclusively during active rescue missions so the Donor and receiving NGO can coordinate timely handoffs.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 rounded-xl bg-gray-50 border border-gray-200/80">
                  <BiLockAlt size={20} className="text-indigo-600 shrink-0 mt-0.5" />
                  <div>
                    <p className="text-xs font-bold text-gray-900">Foreground-Only & Revocable Anytime</p>
                    <p className="text-[11px] text-gray-600 mt-0.5">
                      Tracking stops immediately when you toggle GPS off, leave the active mission view, or complete delivery.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Browser Blocked Instructions */}
            {isBrowserBlocked && (
              <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 space-y-2 text-xs text-slate-700">
                <p className="font-bold text-slate-900">How to Re-enable Location Access:</p>
                <ol className="list-decimal list-inside space-y-1 text-[11px]">
                  <li>Click the <strong>Lock / Site Settings icon</strong> on the left side of your browser address bar.</li>
                  <li>Find <strong>Location</strong> and change it from <em>Block</em> to <strong>Allow</strong>.</li>
                  <li>Click <strong>Re-check Permission</strong> below to verify and start live tracking.</li>
                </ol>
              </div>
            )}

            {/* Action Buttons */}
            <div className="pt-2 border-t border-gray-100 flex flex-col sm:flex-row items-center justify-end gap-2.5">
              <button
                type="button"
                onClick={onDeny}
                disabled={requesting}
                className="w-full sm:w-auto px-4 py-2.5 rounded-xl text-xs font-bold text-gray-700 hover:bg-gray-100 border border-gray-300 transition-colors cursor-pointer"
              >
                Deny (Use Static Route Mode)
              </button>

              {isBrowserBlocked ? (
                <button
                  type="button"
                  onClick={onRecheck}
                  className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-700 shadow-md transition-colors cursor-pointer"
                >
                  <BiRefresh size={16} />
                  <span>Re-check Permission</span>
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleAllowClick}
                  disabled={requesting || isUnsupported}
                  className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-emerald-600 hover:bg-emerald-700 shadow-md transition-colors cursor-pointer disabled:opacity-50"
                >
                  <BiCheckCircle size={16} />
                  <span>{requesting ? 'Requesting Browser Access...' : 'Allow Real-Time Tracking'}</span>
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LocationPermissionModal;
