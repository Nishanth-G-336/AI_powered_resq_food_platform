import React from 'react';
import { BiNavigation, BiTimeFive, BiStore, BiBuildingHouse, BiCheck, BiInfoCircle } from 'react-icons/bi';
import Card from '../common/Card';

const RouteSummaryCard = ({ pickup }) => {
  if (!pickup) return null;

  const currentStep = pickup.stage === 'DELIVERED' ? 3 : pickup.stage === 'PICKED_UP' ? 2 : 1;

  return (
    <Card className="p-5 sm:p-6 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between pb-4 border-b border-gray-100">
        <div>
          <h3 className="text-base font-bold text-gray-900">Optimized Route Summary</h3>
          <p className="text-xs text-gray-500">Nearest-neighbor shortest path dispatch</p>
        </div>
        <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
          AI Routed
        </span>
      </div>

      {/* Metric Badges */}
      <div className="grid grid-cols-2 gap-3 mt-4">
        <div className="bg-emerald-50/80 border border-emerald-100 rounded-xl p-3 flex items-center gap-3">
          <div className="p-2 bg-emerald-100 text-emerald-700 rounded-lg shrink-0">
            <BiNavigation size={20} />
          </div>
          <div>
            <p className="text-xs text-emerald-800 font-medium">Total Distance</p>
            <p className="text-lg font-bold text-emerald-950">{pickup.totalDistance}</p>
          </div>
        </div>

        <div className="bg-blue-50/80 border border-blue-100 rounded-xl p-3 flex items-center gap-3">
          <div className="p-2 bg-blue-100 text-blue-700 rounded-lg shrink-0">
            <BiTimeFive size={20} />
          </div>
          <div>
            <p className="text-xs text-blue-800 font-medium">Estimated Time</p>
            <p className="text-lg font-bold text-blue-950">{pickup.estimatedTime}</p>
          </div>
        </div>
      </div>

      {/* Ordered Route Steps */}
      <div className="mt-6">
        <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">
          Turn-by-Turn Waypoints
        </h4>

        <div className="space-y-4 relative before:content-[''] before:absolute before:left-4 before:top-4 before:bottom-4 before:w-0.5 before:bg-gray-200">
          {/* Step 1: Head to Donor */}
          <div className="flex items-start gap-4 relative">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 z-10 text-xs font-bold transition-colors ${
                currentStep > 1
                  ? 'bg-emerald-600 text-white'
                  : 'bg-emerald-100 text-emerald-800 ring-4 ring-emerald-50'
              }`}
            >
              {currentStep > 1 ? <BiCheck size={18} /> : '1'}
            </div>
            <div className="flex-1 bg-gray-50/80 rounded-xl p-3.5 border border-gray-100">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <BiStore className="text-emerald-600" size={16} />
                  <p className="text-sm font-bold text-gray-900">Head to Donor (Pickup)</p>
                </div>
                <span className="text-xs font-semibold text-emerald-700 bg-white px-2 py-0.5 rounded border border-gray-200">
                  {pickup.volunteerDistanceToDonor}
                </span>
              </div>
              <p className="text-xs font-medium text-gray-700 mt-1">{pickup.donorName}</p>
              <p className="text-xs text-gray-500 mt-0.5">{pickup.donorAddress}</p>
              <p className="text-xs text-emerald-800 bg-emerald-50/90 rounded-md p-2 mt-2 border border-emerald-100 font-medium">
                📦 {pickup.routeSteps?.[0]?.instruction || `Collect ${pickup.quantity} ${pickup.unit} of ${pickup.foodType}`}
              </p>
            </div>
          </div>

          {/* Step 2: Deliver to NGO */}
          <div className="flex items-start gap-4 relative">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 z-10 text-xs font-bold transition-colors ${
                currentStep === 3
                  ? 'bg-emerald-600 text-white'
                  : currentStep === 2
                  ? 'bg-blue-600 text-white ring-4 ring-blue-50'
                  : 'bg-gray-200 text-gray-600'
              }`}
            >
              {currentStep === 3 ? <BiCheck size={18} /> : '2'}
            </div>
            <div className="flex-1 bg-gray-50/80 rounded-xl p-3.5 border border-gray-100">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <BiBuildingHouse className="text-blue-600" size={16} />
                  <p className="text-sm font-bold text-gray-900">Deliver to NGO (Dropoff)</p>
                </div>
                <span className="text-xs font-semibold text-blue-700 bg-white px-2 py-0.5 rounded border border-gray-200">
                  {pickup.donorToNgoDistance}
                </span>
              </div>
              <p className="text-xs font-medium text-gray-700 mt-1">{pickup.ngoName}</p>
              <p className="text-xs text-gray-500 mt-0.5">{pickup.ngoAddress}</p>
              <p className="text-xs text-blue-800 bg-blue-50/90 rounded-md p-2 mt-2 border border-blue-100 font-medium">
                🤝 {pickup.routeSteps?.[1]?.instruction || `Deliver ${pickup.foodType} to reception team`}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Special Handling Notes */}
      {pickup.notes && (
        <div className="mt-5 p-3 rounded-xl bg-amber-50/80 border border-amber-200 text-xs text-amber-900 flex items-start gap-2.5">
          <BiInfoCircle className="text-amber-600 shrink-0 mt-0.5" size={16} />
          <div>
            <span className="font-semibold">Special Instructions: </span>
            <span>{pickup.notes}</span>
          </div>
        </div>
      )}
    </Card>
  );
};

export default RouteSummaryCard;
