import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import VolunteerLayout from '../layouts/VolunteerLayout';
import VolunteerDashboard from '../pages/volunteer/VolunteerDashboard';
import ActivePickupPage from '../pages/volunteer/ActivePickupPage';
import DeliveryHistoryPage from '../pages/volunteer/DeliveryHistoryPage';

const VolunteerRoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<VolunteerLayout />}>
        {/* Default route index renders VolunteerDashboard */}
        <Route index element={<VolunteerDashboard />} />
        
        {/* Active pickup waypoint navigation and confirmation */}
        <Route path="active" element={<ActivePickupPage />} />
        
        {/* Past delivery records and logs */}
        <Route path="history" element={<DeliveryHistoryPage />} />
        
        {/* Catch-all route within volunteer layout */}
        <Route path="*" element={<Navigate to="/volunteer" replace />} />
      </Route>
    </Routes>
  );
};

export default VolunteerRoutes;
