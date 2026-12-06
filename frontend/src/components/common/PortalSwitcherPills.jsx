import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const PortalSwitcherPills = () => {
  const { user, quickDemoLogin } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [switching, setSwitching] = useState(null);

  const userRole = (user?.role || '').toUpperCase();

  const portals = [
    { key: 'DONOR', path: '/donor', label: '🌱 Donor', activeClass: 'bg-white text-primary-700 shadow-xs' },
    { key: 'NGO', path: '/ngo', label: '🏢 NGO', activeClass: 'bg-white text-blue-700 shadow-xs' },
    { key: 'VOLUNTEER', path: '/volunteer', label: '🚴 Volunteer', activeClass: 'bg-white text-emerald-700 shadow-xs font-bold' }
  ];

  const handlePortalClick = async (portal) => {
    if (userRole === 'ADMIN' || userRole === portal.key) {
      navigate(portal.path);
      return;
    }

    setSwitching(portal.key);
    try {
      const res = await quickDemoLogin(portal.key);
      if (res.success) {
        navigate(portal.path);
      }
    } finally {
      setSwitching(null);
    }
  };

  return (
    <div className="flex items-center bg-gray-100/80 p-1 rounded-xl text-xs font-semibold overflow-x-auto">
      {portals.map((p) => {
        const isActive = location.pathname.startsWith(p.path);
        return (
          <button
            key={p.key}
            type="button"
            disabled={switching !== null}
            onClick={() => handlePortalClick(p)}
            className={`px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all cursor-pointer ${
              isActive ? p.activeClass : 'text-gray-500 hover:text-gray-800'
            }`}
          >
            {switching === p.key ? 'Switching...' : p.label}
          </button>
        );
      })}
    </div>
  );
};

export default PortalSwitcherPills;
