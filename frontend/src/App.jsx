import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import DonorRoutes from './routes/DonorRoutes';
import NGORoutes from './routes/NGORoutes';
import VolunteerRoutes from './routes/VolunteerRoutes';
import AdminRoutes from './routes/AdminRoutes';
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/common/ProtectedRoute';

const RootRedirect = () => {
  const { user, isAuthenticated, isLoading } = useAuth();
  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-gray-50">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary-600 border-t-transparent"></div>
      </div>
    );
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  const role = (user?.role || '').toUpperCase();
  if (role === 'ADMIN') return <Navigate to="/admin" replace />;
  if (role === 'NGO') return <Navigate to="/ngo" replace />;
  if (role === 'VOLUNTEER') return <Navigate to="/volunteer" replace />;
  return <Navigate to="/donor" replace />;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<RootRedirect />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          {/* Donor Module Routes (Protected) */}
          <Route
            path="/donor/*"
            element={
              <ProtectedRoute allowedRoles={['DONOR', 'ADMIN']}>
                <DonorRoutes />
              </ProtectedRoute>
            }
          />

          {/* NGO Module Routes (Protected) */}
          <Route
            path="/ngo/*"
            element={
              <ProtectedRoute allowedRoles={['NGO', 'ADMIN']}>
                <NGORoutes />
              </ProtectedRoute>
            }
          />

          {/* Volunteer Module Routes (Protected) */}
          <Route
            path="/volunteer/*"
            element={
              <ProtectedRoute allowedRoles={['VOLUNTEER', 'ADMIN']}>
                <VolunteerRoutes />
              </ProtectedRoute>
            }
          />

          {/* Admin Module Routes (Protected) */}
          <Route
            path="/admin/*"
            element={
              <ProtectedRoute allowedRoles={['ADMIN']}>
                <AdminRoutes />
              </ProtectedRoute>
            }
          />

          {/* Catch-all for 404 */}
          <Route
            path="*"
            element={
              <div className="flex h-screen items-center justify-center bg-gray-50">
                <div className="text-center">
                  <h1 className="text-4xl font-bold text-gray-900 mb-2">404</h1>
                  <p className="text-gray-600">Page not found</p>
                </div>
              </div>
            }
          />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
