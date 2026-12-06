import React from 'react';
import { BiMenu, BiBuildingHouse, BiLogOut } from 'react-icons/bi';
import { useAuth } from '../../context/AuthContext';
import NotificationBell from '../common/NotificationBell';
import PortalSwitcherPills from '../common/PortalSwitcherPills';

const NGONavbar = ({ onMenuClick }) => {
  const { user, logout } = useAuth();
  const displayName = user?.fullName || 'NGO Coordinator';
  const displayOrg = user?.organizationName || 'Verified NGO';

  return (
    <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-4 sm:px-6 sticky top-0 z-10">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="text-gray-500 hover:text-gray-700 focus:outline-none p-2 -ml-2 md:hidden"
          aria-label="Open sidebar menu"
        >
          <BiMenu size={24} />
        </button>
        <h1 className="text-xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent md:hidden">
          ResQ
        </h1>

        <PortalSwitcherPills />
      </div>

      <div className="flex items-center gap-3 sm:gap-4">
        <NotificationBell />
        <div className="flex items-center gap-3 pl-3 sm:pl-4 border-l border-gray-200">
          <div className="hidden sm:block text-right">
            <p className="text-sm font-medium text-gray-900 leading-tight">{displayName}</p>
            <p className="text-xs text-blue-600 font-semibold">{displayOrg}</p>
          </div>
          <div className="h-9 w-9 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 font-bold text-sm shadow-xs">
            <BiBuildingHouse size={18} />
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

export default NGONavbar;
