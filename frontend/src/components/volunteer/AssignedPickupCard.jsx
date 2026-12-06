import React from 'react';
import { Link } from 'react-router-dom';
import { BiNavigation, BiStore, BiBuildingHouse, BiTimeFive, BiRightArrowAlt } from 'react-icons/bi';
import Card from '../common/Card';
import UrgencyBadge from '../ngo/UrgencyBadge';

const AssignedPickupCard = ({ pickup }) => {
  if (!pickup) return null;

  const isPickedUp = pickup.stage === 'PICKED_UP';
  const isDelivered = pickup.stage === 'DELIVERED';

  return (
    <Card className="border-l-4 border-l-emerald-500 shadow-sm hover:shadow-md transition-shadow">
      <div className="p-5 sm:p-6">
        {/* Top Header Row */}
        <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-gray-100">
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold bg-gray-100 text-gray-700 px-2.5 py-1 rounded-md">
              {pickup.id}
            </span>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-800">
              {isDelivered ? 'Delivered' : isPickedUp ? 'En Route to NGO' : 'Assigned (Pickup Pending)'}
            </span>
          </div>
          <UrgencyBadge urgency={pickup.urgency} />
        </div>

        {/* Food details */}
        <div className="mt-4">
          <div className="flex items-baseline justify-between gap-2">
            <h3 className="text-lg font-bold text-gray-900">{pickup.foodType}</h3>
            <span className="text-sm font-bold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-lg border border-emerald-100 shrink-0">
              {pickup.quantity} {pickup.unit}
            </span>
          </div>
        </div>

        {/* Route Locations */}
        <div className="mt-5 space-y-3 relative pl-6 before:content-[''] before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-gradient-to-b before:from-emerald-500 before:via-blue-500 before:to-emerald-600">
          {/* Pickup Point */}
          <div className="relative">
            <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-emerald-100 text-emerald-700 border-2 border-white flex items-center justify-center shadow-xs">
              <BiStore size={12} />
            </div>
            <div>
              <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Pickup From (Donor)</p>
              <p className="text-sm font-semibold text-gray-900">{pickup.donorName}</p>
              <p className="text-xs text-gray-500 line-clamp-1">{pickup.donorAddress}</p>
            </div>
          </div>

          {/* Drop Point */}
          <div className="relative pt-1">
            <div className="absolute -left-6 top-1.5 w-5 h-5 rounded-full bg-blue-100 text-blue-700 border-2 border-white flex items-center justify-center shadow-xs">
              <BiBuildingHouse size={12} />
            </div>
            <div>
              <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Deliver To (NGO)</p>
              <p className="text-sm font-semibold text-gray-900">{pickup.ngoName}</p>
              <p className="text-xs text-gray-500 line-clamp-1">{pickup.ngoAddress}</p>
            </div>
          </div>
        </div>

        {/* Route Stats & Action */}
        <div className="mt-6 pt-4 border-t border-gray-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-4 text-xs sm:text-sm text-gray-600">
            <div className="flex items-center gap-1.5">
              <BiNavigation className="text-emerald-600" size={16} />
              <span className="font-semibold text-gray-900">{pickup.totalDistance}</span> total
            </div>
            <span className="text-gray-300">•</span>
            <div className="flex items-center gap-1.5">
              <BiTimeFive className="text-emerald-600" size={16} />
              <span className="font-semibold text-gray-900">{pickup.estimatedTime}</span> est.
            </div>
          </div>

          <Link
            to="/volunteer/active"
            className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm hover:shadow transition-all group"
          >
            <span>{isPickedUp ? 'Continue Delivery' : 'Start / Continue Pickup'}</span>
            <BiRightArrowAlt size={18} className="group-hover:translate-x-0.5 transition-transform" />
          </Link>
        </div>
      </div>
    </Card>
  );
};

export default AssignedPickupCard;
