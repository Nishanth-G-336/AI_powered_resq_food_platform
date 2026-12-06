import React from 'react';
import { NavLink, Link, useNavigate } from 'react-router-dom';
import { BiHomeAlt, BiPlusCircle, BiListUl, BiTransferAlt, BiBuildings, BiStore, BiCycling, BiNavigation, BiX, BiLogOut, BiShieldQuarter } from 'react-icons/bi';
import { useAuth } from '../../context/AuthContext';

const Sidebar = ({ role = 'donor', isOpen = false, onClose = () => {} }) => {
  const { logout, user, quickDemoLogin } = useAuth();
  const navigate = useNavigate();
  const donorItems = [
    { name: 'Dashboard', path: '/donor', icon: <BiHomeAlt size={20} /> },
    { name: 'Post Food', path: '/donor/post', icon: <BiPlusCircle size={20} /> },
    { name: 'My Donations', path: '/donor/donations', icon: <BiListUl size={20} /> },
  ];

  const ngoItems = [
    { name: 'Dashboard', path: '/ngo', icon: <BiHomeAlt size={20} /> },
    { name: 'Matched Donations', path: '/ngo/matches', icon: <BiListUl size={20} /> },
    { name: 'History', path: '/ngo/history', icon: <BiListUl size={20} /> },
  ];

  const volunteerItems = [
    { name: 'Dashboard', path: '/volunteer', icon: <BiHomeAlt size={20} /> },
    { name: 'Active Pickup', path: '/volunteer/active', icon: <BiNavigation size={20} /> },
    { name: 'Delivery History', path: '/volunteer/history', icon: <BiListUl size={20} /> },
  ];

  const isVolunteer = role === 'volunteer';
  const isNgo = role === 'ngo';
  const navItems = isVolunteer ? volunteerItems : isNgo ? ngoItems : donorItems;

  const sidebarContent = (
    <div className="flex flex-col h-full bg-white border-r border-gray-200">
      {/* Header */}
      <div className="p-6 border-b border-gray-100 flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-2xl font-black bg-gradient-to-r from-primary-600 via-emerald-600 to-teal-600 bg-clip-text text-transparent">
              ResQ
            </span>
            <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full ${
              isVolunteer
                ? 'bg-emerald-100 text-emerald-800'
                : isNgo
                ? 'bg-blue-100 text-blue-700'
                : 'bg-primary-100 text-primary-700'
            }`}>
              {isVolunteer ? 'Volunteer Portal' : isNgo ? 'NGO Portal' : 'Donor Portal'}
            </span>
          </div>
          <p className="text-xs text-gray-400 mt-1">Smart Food Rescue Network</p>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-lg text-gray-400 hover:text-gray-600 md:hidden"
          aria-label="Close menu"
        >
          <BiX size={24} />
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 space-y-1.5 mt-5 overflow-y-auto">
        <p className="px-3 text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">
          {isVolunteer ? 'Volunteer Missions' : isNgo ? 'NGO Operations' : 'Donor Activities'}
        </p>
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/donor' || item.path === '/ngo' || item.path === '/volunteer'}
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                isActive
                  ? isVolunteer
                    ? 'bg-emerald-50 text-emerald-700 font-semibold shadow-xs'
                    : isNgo
                    ? 'bg-blue-50 text-blue-700 font-semibold shadow-xs'
                    : 'bg-primary-50 text-primary-700 font-semibold shadow-xs'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              }`
            }
          >
            {item.icon}
            {item.name}
          </NavLink>
        ))}
      </nav>

      {/* Portal Switcher Footer */}
      <div className="p-4 border-t border-gray-100 bg-gray-50/70">
        <div className="rounded-xl p-3 bg-white border border-gray-200/80 shadow-xs">
          <div className="flex items-center justify-between mb-2.5">
            <span className="text-[11px] font-bold text-gray-500 uppercase tracking-wider">Switch Portal</span>
            <BiTransferAlt className="text-gray-400" size={15} />
          </div>

          <div className="space-y-1.5">
            {role !== 'donor' && (
              <button
                type="button"
                onClick={async () => {
                  onClose();
                  if ((user?.role || '').toUpperCase() !== 'ADMIN') {
                    await quickDemoLogin('DONOR');
                  }
                  navigate('/donor');
                }}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-gray-50 hover:bg-primary-50 text-gray-700 hover:text-primary-700 rounded-lg text-xs font-medium border border-gray-200/70 transition-colors cursor-pointer"
              >
                <BiStore size={15} className="text-primary-600" />
                <span>Donor Portal</span>
              </button>
            )}

            {role !== 'ngo' && (
              <button
                type="button"
                onClick={async () => {
                  onClose();
                  if ((user?.role || '').toUpperCase() !== 'ADMIN') {
                    await quickDemoLogin('NGO');
                  }
                  navigate('/ngo');
                }}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-gray-50 hover:bg-blue-50 text-gray-700 hover:text-blue-700 rounded-lg text-xs font-medium border border-gray-200/70 transition-colors cursor-pointer"
              >
                <BiBuildings size={15} className="text-blue-600" />
                <span>NGO Portal</span>
              </button>
            )}

            {role !== 'volunteer' && (
              <button
                type="button"
                onClick={async () => {
                  onClose();
                  if ((user?.role || '').toUpperCase() !== 'ADMIN') {
                    await quickDemoLogin('VOLUNTEER');
                  }
                  navigate('/volunteer');
                }}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-gray-50 hover:bg-emerald-50 text-gray-700 hover:text-emerald-700 rounded-lg text-xs font-medium border border-gray-200/70 transition-colors cursor-pointer"
              >
                <BiCycling size={15} className="text-emerald-600" />
                <span>Volunteer Portal</span>
              </button>
            )}

            {user?.role?.toUpperCase() === 'ADMIN' && (
              <Link
                to="/admin"
                onClick={onClose}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-purple-50 hover:bg-purple-100 text-purple-800 rounded-lg text-xs font-bold border border-purple-200 transition-colors"
              >
                <BiShieldQuarter size={15} className="text-purple-600" />
                <span>Admin Console</span>
              </Link>
            )}
          </div>

          {/* User Sign Out */}
          <div className="mt-2.5 pt-2 border-t border-gray-100">
            <button
              onClick={() => {
                onClose();
                logout();
              }}
              className="w-full flex items-center justify-center gap-2 py-1.5 px-2.5 rounded-lg text-xs font-semibold text-red-700 hover:bg-red-50 transition-colors"
            >
              <BiLogOut size={16} />
              <span>Sign Out ({user?.role || 'Session'})</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="w-64 hidden md:flex flex-col h-full flex-shrink-0">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {isOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          {/* Backdrop */}
          <div
            className="fixed inset-0 bg-gray-900/40 backdrop-blur-xs transition-opacity"
            onClick={onClose}
          />
          {/* Slide-over panel */}
          <div className="fixed inset-y-0 left-0 w-72 max-w-full bg-white shadow-xl z-10 animate-in slide-in-from-left duration-200">
            {sidebarContent}
          </div>
        </div>
      )}
    </>
  );
};

export default Sidebar;
