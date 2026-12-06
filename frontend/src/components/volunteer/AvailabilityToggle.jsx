import React from 'react';
import { BiCheckCircle, BiMoon } from 'react-icons/bi';

const AvailabilityToggle = ({ isAvailable, onToggle, disabled = false }) => {
  return (
    <div
      className={`rounded-2xl border p-4 sm:p-5 transition-all duration-300 shadow-xs ${
        isAvailable
          ? 'bg-gradient-to-r from-emerald-50/90 to-primary-50/80 border-emerald-300/80 shadow-emerald-500/5'
          : 'bg-gray-50 border-gray-200'
      }`}
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        {/* Status info */}
        <div className="flex items-start sm:items-center gap-3.5">
          <div
            className={`w-11 h-11 rounded-xl flex items-center justify-center shrink-0 transition-colors ${
              isAvailable
                ? 'bg-emerald-600 text-white shadow-sm ring-4 ring-emerald-100'
                : 'bg-gray-200 text-gray-500'
            }`}
          >
            {isAvailable ? <BiCheckCircle size={24} /> : <BiMoon size={22} />}
          </div>

          <div>
            <div className="flex items-center gap-2">
              <span
                className={`inline-flex items-center gap-1.5 text-xs uppercase font-bold tracking-wider px-2.5 py-0.5 rounded-full ${
                  isAvailable
                    ? 'bg-emerald-100 text-emerald-800'
                    : 'bg-gray-200 text-gray-700'
                }`}
              >
                {isAvailable && (
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                  </span>
                )}
                {isAvailable ? 'Status: Active & Available' : 'Status: Offline / Paused'}
              </span>
            </div>

            <h3 className="text-base sm:text-lg font-bold text-gray-900 mt-1">
              {isAvailable ? 'Ready for Nearest Pickup' : 'Deliveries Paused'}
            </h3>
            <p className="text-xs sm:text-sm text-gray-500">
              {isAvailable
                ? 'Automated nearest-neighbor algorithm will dispatch matching rescue pickups to you.'
                : 'You will not receive any new pickup assignments until you go online.'}
            </p>
          </div>
        </div>

        {/* Toggle Switch */}
        <div className="flex items-center justify-between sm:justify-end gap-3 pt-2 sm:pt-0 border-t sm:border-t-0 border-gray-200/60">
          <span className="text-xs font-semibold text-gray-600 sm:hidden">
            {isAvailable ? 'Turn Offline' : 'Go Online'}
          </span>

          <button
            type="button"
            role="switch"
            aria-checked={isAvailable}
            disabled={disabled}
            onClick={onToggle}
            className={`relative inline-flex h-8 w-14 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:ring-offset-2 ${
              isAvailable ? 'bg-emerald-600' : 'bg-gray-300'
            } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
          >
            <span className="sr-only">Toggle volunteer availability</span>
            <span
              className={`pointer-events-none inline-block h-7 w-7 transform rounded-full bg-white shadow-md ring-0 transition duration-200 ease-in-out ${
                isAvailable ? 'translate-x-6' : 'translate-x-0'
              }`}
            />
          </button>
        </div>
      </div>
    </div>
  );
};

export default AvailabilityToggle;
