import React, { useState } from 'react';
import { NavLink, Link, Outlet } from 'react-router-dom';
import {
  BiGridAlt,
  BiUserCheck,
  BiListCheck,
  BiServer,
  BiMenu,
  BiX,
  BiShieldQuarter,
  BiLogOut,
  BiTransferAlt,
  BiStore,
  BiBuildings,
  BiCycling
} from 'react-icons/bi';
import { useAuth } from '../context/AuthContext';

const AdminLayout = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const { user, logout } = useAuth();

  const navItems = [
    { name: 'Platform Overview', path: '/admin', icon: <BiGridAlt size={20} /> },
    { name: 'Users & Organizations', path: '/admin/users', icon: <BiUserCheck size={20} /> },
    { name: 'Food Rescue Audit Log', path: '/admin/donations', icon: <BiListCheck size={20} /> },
    { name: 'System Diagnostics', path: '/admin/system', icon: <BiServer size={20} /> },
  ];

  const sidebarContent = (
    <div className="flex flex-col h-full bg-slate-900 text-white border-r border-slate-800">
      {/* Brand Header */}
      <div className="p-6 border-b border-slate-800/80 flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-2xl font-black bg-gradient-to-r from-purple-400 via-pink-400 to-amber-300 bg-clip-text text-transparent">
              ResQ
            </span>
            <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-400/30">
              Admin HQ
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">Platform Control & Audit</p>
        </div>
        <button
          onClick={() => setMobileMenuOpen(false)}
          className="p-1 rounded-lg text-slate-400 hover:text-white md:hidden"
          aria-label="Close menu"
        >
          <BiX size={24} />
        </button>
      </div>

      {/* Nav Menu */}
      <nav className="flex-1 px-4 space-y-1.5 mt-5 overflow-y-auto">
        <p className="px-3 text-[11px] font-bold text-slate-400 uppercase tracking-wider mb-2">
          Administration
        </p>
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/admin'}
            onClick={() => setMobileMenuOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                isActive
                  ? 'bg-purple-600 text-white font-semibold shadow-md shadow-purple-600/30'
                  : 'text-slate-300 hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            {item.icon}
            {item.name}
          </NavLink>
        ))}
      </nav>

      {/* Cross-Portal Switcher & Sign Out */}
      <div className="p-4 border-t border-slate-800/80 bg-slate-950/60">
        <div className="rounded-xl p-3 bg-slate-900 border border-slate-800 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Inspect Portals</span>
            <BiTransferAlt className="text-slate-500" size={14} />
          </div>

          <div className="space-y-1">
            <Link
              to="/donor"
              className="w-full flex items-center gap-2 py-1.5 px-2 bg-slate-800/60 hover:bg-emerald-950/40 text-slate-300 hover:text-emerald-300 rounded-lg text-xs font-medium border border-slate-700/60 transition-colors"
            >
              <BiStore size={14} className="text-emerald-400" />
              <span>Donor Portal</span>
            </Link>

            <Link
              to="/ngo"
              className="w-full flex items-center gap-2 py-1.5 px-2 bg-slate-800/60 hover:bg-blue-950/40 text-slate-300 hover:text-blue-300 rounded-lg text-xs font-medium border border-slate-700/60 transition-colors"
            >
              <BiBuildings size={14} className="text-blue-400" />
              <span>NGO Portal</span>
            </Link>

            <Link
              to="/volunteer"
              className="w-full flex items-center gap-2 py-1.5 px-2 bg-slate-800/60 hover:bg-teal-950/40 text-slate-300 hover:text-teal-300 rounded-lg text-xs font-medium border border-slate-700/60 transition-colors"
            >
              <BiCycling size={14} className="text-teal-400" />
              <span>Volunteer Portal</span>
            </Link>
          </div>

          <div className="mt-2.5 pt-2 border-t border-slate-800">
            <button
              onClick={logout}
              className="w-full flex items-center justify-center gap-2 py-1.5 px-2 rounded-lg text-xs font-semibold text-rose-300 hover:bg-rose-950/50 transition-colors"
            >
              <BiLogOut size={16} />
              <span>Sign Out Admin</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden">
      {/* Desktop Sidebar */}
      <aside className="w-64 hidden md:flex flex-col h-full shrink-0">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div
            className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs transition-opacity"
            onClick={() => setMobileMenuOpen(false)}
          />
          <div className="fixed inset-y-0 left-0 w-72 max-w-full bg-slate-900 shadow-2xl z-10 animate-in slide-in-from-left duration-200">
            {sidebarContent}
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Navbar */}
        <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-4 sm:px-6 sticky top-0 z-10">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileMenuOpen(true)}
              className="p-2 -ml-2 text-gray-500 hover:bg-gray-100 rounded-lg md:hidden"
              aria-label="Open sidebar"
            >
              <BiMenu size={24} />
            </button>
            <div className="flex items-center gap-2">
              <BiShieldQuarter size={22} className="text-purple-600 hidden sm:block" />
              <h1 className="text-lg font-bold text-gray-900">
                Administration Console
              </h1>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-semibold">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              <span>PostgreSQL 18 Connected</span>
            </div>

            <div className="flex items-center gap-3 pl-3 border-l border-gray-200">
              <div className="hidden sm:block text-right">
                <p className="text-sm font-semibold text-gray-900 leading-tight">
                  {user?.fullName || 'System Admin'}
                </p>
                <p className="text-xs text-purple-600 font-bold">Super Administrator</p>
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

        {/* Page Body */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-7xl mx-auto h-full">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};

export default AdminLayout;
