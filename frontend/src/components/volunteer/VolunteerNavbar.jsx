import React from 'react';
import { BiMenu, BiCycling, BiLogOut } from 'react-icons/bi';
import { useAuth } from '../../context/AuthContext';
import NotificationBell from '../common/NotificationBell';
import PortalSwitcherPills from '../common/PortalSwitcherPills';

const VolunteerNavbar = ({ onMenuClick }) => {
  const { user, logout } = useAuth();
  const displayName = user?.fullName || 'Volunteer Courier';
  const displayRole = user?.vehicleInfo || user?.organizationName || 'Verified Volunteer Courier';

  return (
    <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-4 sm:px-6 sticky top-0 z-20">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="text-gray-500 hover:text-gray-700 focus:outline-none p-2 -ml-2 md:hidden"
          aria-label="Open sidebar menu"
        >
          <BiMenu size={24} />
        </button>

        <h1 className="text-xl font-bold bg-gradient-to-r from-emerald-600 to-teal-600 bg-clip-text text-transparent md:hidden">
          ResQ
        </h1>

        <PortalSwitcherPills />
      </div>

      <div className="flex items-center gap-3 sm:gap-4">
        <NotificationBell />

        <div className="flex items-center gap-3 pl-3 sm:pl-4 border-l border-gray-200">
          <div className="hidden sm:block text-right">
            <p className="text-sm font-semibold text-gray-900 leading-tight">{displayName}</p>
            <p className="text-xs text-emerald-600 font-medium">{displayRole}</p>
          </div>
          <div className="h-9 w-9 rounded-full bg-emerald-100 flex items-center justify-center text-emerald-700 font-bold shadow-xs border border-emerald-200">
            <BiCycling size={20} />
          </div>
          <button
            onClick={logout}
            className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-xl transition-colors"
            title="Sign Out"
            aria-label="Sign out"
          >
            <BiLogOut size={20} />
          </button>
        </div>
      </div>
    </header>
  );
};

export default VolunteerNavbar;
