import React, { useState } from 'react';
import Sidebar from '../components/common/Sidebar';
import NGONavbar from '../components/ngo/NGONavbar';
import { Outlet } from 'react-router-dom';

const NGOLayout = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Sidebar with mobile drawer support */}
      <Sidebar role="ngo" isOpen={mobileMenuOpen} onClose={() => setMobileMenuOpen(false)} />
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <NGONavbar onMenuClick={() => setMobileMenuOpen(!mobileMenuOpen)} />
        
        {/* Mobile menu overlay could go here */}
        
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-6xl mx-auto h-full">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};

export default NGOLayout;
