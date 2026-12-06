import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import NGOLayout from '../layouts/NGOLayout';
import NGODashboard from '../pages/ngo/NGODashboard';
import MatchedDonationsPage from '../pages/ngo/MatchedDonationsPage';
import DonationHistoryPage from '../pages/ngo/DonationHistoryPage';

const NGORoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<NGOLayout />}>
        {/* Default route redirects to dashboard */}
        <Route index element={<NGODashboard />} />
        
        <Route path="matches" element={<MatchedDonationsPage />} />
        <Route path="history" element={<DonationHistoryPage />} />
        
        {/* Catch-all route within ngo layout */}
        <Route path="*" element={<Navigate to="/ngo" replace />} />
      </Route>
    </Routes>
  );
};

export default NGORoutes;
