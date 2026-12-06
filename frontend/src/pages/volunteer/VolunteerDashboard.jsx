import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BiCheckShield,
  BiTrendingUp,
  BiNavigation,
  BiRadar,
  BiChevronRight,
  BiPackage,
  BiHistory,
  BiInfoCircle
} from 'react-icons/bi';
import Card from '../../components/common/Card';
import AvailabilityToggle from '../../components/volunteer/AvailabilityToggle';
import AssignedPickupCard from '../../components/volunteer/AssignedPickupCard';
import PickupRequestModal from '../../components/volunteer/PickupRequestModal';
import { useVolunteerPickups } from '../../hooks/useVolunteerPickups';

const VolunteerDashboard = () => {
  const {
    profile,
    isAvailable,
    stats,
    activePickup,
    incomingAssignment,
    isLoading,
    actionLoading,
    toggleAvailability,
    simulateNewAssignment,
    acceptAssignment,
    declineAssignment
  } = useVolunteerPickups();

  const [notificationMsg, setNotificationMsg] = useState(null);

  const handleSimulate = async () => {
    if (!isAvailable) {
      setNotificationMsg('Please toggle Availability to "Available" first so the algorithm can assign deliveries.');
      setTimeout(() => setNotificationMsg(null), 4000);
      return;
    }
    const res = await simulateNewAssignment();
    if (!res.success) {
      setNotificationMsg(res.reason);
      setTimeout(() => setNotificationMsg(null), 4000);
    }
  };

  if (isLoading || !profile) {
    return (
      <div className="flex justify-center items-center py-24">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      {/* Toast Notification Alert */}
      {notificationMsg && (
        <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-sm flex items-center gap-2.5 animate-in slide-in-from-top-2">
          <BiInfoCircle size={18} className="text-amber-600 shrink-0" />
          <span>{notificationMsg}</span>
        </div>
      )}

      {/* Welcome Header & Dev Simulation Trigger */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-gray-900">
              Welcome back, {profile.name}!
            </h1>
            <span className="hidden sm:inline-flex text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800">
              {profile.vehicle}
            </span>
          </div>
          <p className="text-gray-500 text-sm mt-1">
            Nearest-neighbor dispatch is active. Ready to rescue surplus food and feed local communities.
          </p>
        </div>

        {/* Dev Simulation Button */}
        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={handleSimulate}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-600 hover:to-amber-700 text-white font-bold text-xs uppercase tracking-wider shadow-sm hover:shadow transition-all"
            title="Simulate automated assignment dispatch"
          >
            <BiRadar size={18} />
            <span>Check Dispatch Queue</span>
          </button>
        </div>
      </div>

      {/* Prominent Availability Toggle */}
      <AvailabilityToggle
        isAvailable={isAvailable}
        onToggle={toggleAvailability}
        disabled={actionLoading}
      />

      {/* Quick Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 sm:gap-6">
        {/* Deliveries Completed */}
        <Card className="p-5 sm:p-6 bg-emerald-50/70 border-emerald-100/90 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-emerald-100 text-emerald-700 rounded-xl shrink-0">
              <BiCheckShield size={26} />
            </div>
            <div>
              <p className="text-xs sm:text-sm font-medium text-emerald-800">Deliveries Completed</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-emerald-950 mt-0.5">
                {stats.deliveriesCompleted}
              </h3>
            </div>
          </div>
        </Card>

        {/* Distance Covered */}
        <Card className="p-5 sm:p-6 bg-blue-50/70 border-blue-100/90 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-blue-100 text-blue-700 rounded-xl shrink-0">
              <BiTrendingUp size={26} />
            </div>
            <div>
              <p className="text-xs sm:text-sm font-medium text-blue-800">Distance Covered</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-blue-950 mt-0.5">
                {stats.distanceCoveredKm} <span className="text-base font-bold text-blue-700">km</span>
              </h3>
            </div>
          </div>
        </Card>

        {/* Active Pickup (0 or 1) */}
        <Card className={`p-5 sm:p-6 shadow-xs ${
          activePickup 
            ? 'bg-amber-50/70 border-amber-200/90' 
            : 'bg-gray-50/80 border-gray-100'
        }`}>
          <div className="flex items-center gap-4">
            <div className={`p-3 rounded-xl shrink-0 ${
              activePickup 
                ? 'bg-amber-100 text-amber-700' 
                : 'bg-gray-200 text-gray-500'
            }`}>
              <BiNavigation size={26} />
            </div>
            <div>
              <p className={`text-xs sm:text-sm font-medium ${
                activePickup ? 'text-amber-800' : 'text-gray-500'
              }`}>
                Active Pickup
              </p>
              <h3 className={`text-2xl sm:text-3xl font-extrabold mt-0.5 ${
                activePickup ? 'text-amber-950' : 'text-gray-700'
              }`}>
                {activePickup ? 1 : 0}
              </h3>
            </div>
          </div>
        </Card>
      </div>

      {/* Active Pickup Section */}
      <div className="pt-2">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <h2 className="text-lg sm:text-xl font-bold text-gray-900">Current Task</h2>
            {activePickup && (
              <span className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
              </span>
            )}
          </div>

          <Link
            to="/volunteer/history"
            className="text-emerald-700 hover:text-emerald-800 font-semibold text-xs sm:text-sm flex items-center gap-1"
          >
            <BiHistory size={16} />
            <span>Delivery History</span>
            <BiChevronRight size={18} />
          </Link>
        </div>

        {activePickup ? (
          <AssignedPickupCard pickup={activePickup} />
        ) : (
          <Card className="p-8 sm:p-12 text-center border-dashed border-2 border-gray-200 bg-white">
            <div className="w-14 h-14 bg-emerald-50 text-emerald-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <BiPackage size={30} />
            </div>
            <h3 className="text-base sm:text-lg font-bold text-gray-900">No Active Pickup Assignment</h3>
            <p className="text-xs sm:text-sm text-gray-500 max-w-md mx-auto mt-1.5">
              {isAvailable
                ? 'You are active and online. When an NGO accepts a nearby surplus donation, the nearest-neighbor algorithm will dispatch it directly to your screen.'
                : 'You are currently offline. Turn your availability toggle ON above to receive rescue deliveries.'}
            </p>

            {isAvailable && (
              <button
                type="button"
                onClick={handleSimulate}
                className="mt-5 inline-flex items-center gap-2 px-4 py-2 bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 rounded-xl text-xs font-bold transition-colors"
              >
                <BiRadar size={16} />
                Test Dispatch (Simulate Assignment)
              </button>
            )}
          </Card>
        )}
      </div>

      {/* How Nearest-Neighbor Assignment Works Banner */}
      <div className="rounded-2xl p-4 sm:p-5 bg-gradient-to-r from-emerald-900 via-teal-950 to-slate-900 text-white shadow-sm">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center text-emerald-300 shrink-0">
              <BiRadar size={22} />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Automated Nearest-Neighbor Dispatch</h4>
              <p className="text-xs text-gray-300 mt-0.5">
                When an NGO accepts food, our platform calculates GPS euclidean & road matrix distances to dispatch the nearest active volunteer instantly with no admin delay.
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <span className="text-[11px] font-mono uppercase bg-emerald-500/20 text-emerald-300 px-2.5 py-1 rounded-md border border-emerald-400/30">
              Zero Admin Overhead
            </span>
          </div>
        </div>
      </div>

      {/* Incoming Assignment Modal Popup */}
      <PickupRequestModal
        assignment={incomingAssignment}
        onAccept={acceptAssignment}
        onDecline={declineAssignment}
        isLoading={actionLoading}
      />
    </div>
  );
};

export default VolunteerDashboard;
