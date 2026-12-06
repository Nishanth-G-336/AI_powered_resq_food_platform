import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import DonorLayout from '../layouts/DonorLayout';
import DonorDashboard from '../pages/donor/DonorDashboard';
import PostFoodPage from '../pages/donor/PostFoodPage';
import MyDonationsPage from '../pages/donor/MyDonationsPage';
import DonationDetailPage from '../pages/donor/DonationDetailPage';

const DonorRoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<DonorLayout />}>
        {/* Default route redirects to dashboard */}
        <Route index element={<DonorDashboard />} />
        
        <Route path="post" element={<PostFoodPage />} />
        <Route path="donations" element={<MyDonationsPage />} />
        <Route path="donations/:id" element={<DonationDetailPage />} />
        
        {/* Catch-all route within donor layout */}
        <Route path="*" element={<Navigate to="/donor" replace />} />
      </Route>
    </Routes>
  );
};

export default DonorRoutes;
