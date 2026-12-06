import React from 'react';
import { BiNavigation, BiStore, BiBuildingHouse, BiCheck, BiX, BiTimeFive, BiRadar } from 'react-icons/bi';
import UrgencyBadge from '../ngo/UrgencyBadge';

const PickupRequestModal = ({
  assignment,
  onAccept,
  onDecline,
  isLoading = false
}) => {
  if (!assignment) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs transition-opacity animate-in fade-in duration-200"
        onClick={() => !isLoading && onDecline?.()}
      />

      <div className="flex min-h-full items-center justify-center p-4 text-center sm:p-0">
        <div className="relative transform overflow-hidden rounded-2xl bg-white text-left shadow-2xl transition-all sm:my-8 sm:w-full sm:max-w-lg border border-emerald-100 animate-in zoom-in-95 duration-200">
          
          {/* Top Banner */}
          <div className="bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-700 px-6 py-4 text-white">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="p-2 bg-white/20 rounded-lg backdrop-blur-xs">
                  <BiRadar size={22} className="animate-spin text-emerald-200" style={{ animationDuration: '4s' }} />
                </div>
                <div>
                  <h3 className="text-base font-bold text-white leading-tight">
                    New Nearest Pickup Assigned!
                  </h3>
                  <p className="text-xs text-emerald-100">
                    Automated nearest-neighbor dispatch match
                  </p>
                </div>
              </div>

              <UrgencyBadge urgency={assignment.urgency} />
            </div>
          </div>

          <div className="p-6 space-y-4">
            {/* Food item highlight */}
            <div className="bg-emerald-50/70 border border-emerald-200/60 rounded-xl p-4 flex items-center justify-between gap-3">
              <div>
                <p className="text-xs font-semibold text-emerald-800 uppercase tracking-wide">Rescue Item</p>
                <h4 className="text-base font-bold text-gray-900 mt-0.5">{assignment.foodType}</h4>
              </div>
              <span className="text-sm font-extrabold text-emerald-800 bg-white px-3 py-1.5 rounded-lg border border-emerald-200 shadow-xs">
                {assignment.quantity} {assignment.unit}
              </span>
            </div>

            {/* Route waypoints */}
            <div className="space-y-3 relative pl-6 before:content-[''] before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-gradient-to-b before:from-emerald-500 before:to-blue-500">
              {/* Pickup Point */}
              <div className="relative">
                <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-emerald-100 text-emerald-700 border-2 border-white flex items-center justify-center shadow-xs">
                  <BiStore size={12} />
                </div>
                <div>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Pickup From (Donor)</p>
                    <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                      {assignment.volunteerDistanceToDonor} away
                    </span>
                  </div>
                  <p className="text-sm font-bold text-gray-900">{assignment.donorName}</p>
                  <p className="text-xs text-gray-500 line-clamp-1">{assignment.donorAddress}</p>
                </div>
              </div>

              {/* Drop NGO */}
              <div className="relative pt-1">
                <div className="absolute -left-6 top-1.5 w-5 h-5 rounded-full bg-blue-100 text-blue-700 border-2 border-white flex items-center justify-center shadow-xs">
                  <BiBuildingHouse size={12} />
                </div>
                <div>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Drop Off To (NGO)</p>
                    <span className="text-xs font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded">
                      {assignment.donorToNgoDistance} leg
                    </span>
                  </div>
                  <p className="text-sm font-bold text-gray-900">{assignment.ngoName}</p>
                  <p className="text-xs text-gray-500 line-clamp-1">{assignment.ngoAddress}</p>
                </div>
              </div>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-2 gap-3 pt-2">
              <div className="bg-gray-50 rounded-xl p-3 border border-gray-100 flex items-center gap-2.5">
                <BiNavigation className="text-emerald-600" size={18} />
                <div>
                  <p className="text-[11px] text-gray-500">Total Route</p>
                  <p className="text-sm font-bold text-gray-900">{assignment.totalDistance}</p>
                </div>
              </div>

              <div className="bg-gray-50 rounded-xl p-3 border border-gray-100 flex items-center gap-2.5">
                <BiTimeFive className="text-blue-600" size={18} />
                <div>
                  <p className="text-[11px] text-gray-500">Est. Duration</p>
                  <p className="text-sm font-bold text-gray-900">{assignment.estimatedTime}</p>
                </div>
              </div>
            </div>

            <p className="text-xs text-gray-500 text-center italic pt-1">
              Tap Accept to claim this pickup and begin turn-by-turn navigation.
            </p>
          </div>

          {/* Action Buttons */}
          <div className="bg-gray-50/80 px-6 py-4 border-t border-gray-100 flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-3">
            <button
              type="button"
              disabled={isLoading}
              onClick={onDecline}
              className="w-full sm:w-auto px-5 py-2.5 rounded-xl border border-gray-300 bg-white text-gray-700 hover:bg-gray-50 font-semibold text-sm transition-colors flex items-center justify-center gap-2"
            >
              <BiX size={18} />
              Decline Assignment
            </button>

            <button
              type="button"
              disabled={isLoading}
              onClick={() => onAccept?.(assignment)}
              className="w-full sm:w-auto px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/20 hover:shadow-lg transition-all flex items-center justify-center gap-2"
            >
              <BiCheck size={20} />
              {isLoading ? 'Accepting...' : 'Accept Pickup'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PickupRequestModal;
