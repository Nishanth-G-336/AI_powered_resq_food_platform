import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

/**
 * Route guard ensuring the user is authenticated and possesses one of the allowed roles.
 * Redirects unauthenticated users to /login and mismatched roles to their designated home.
 */
const ProtectedRoute = ({ children, allowedRoles = [] }) => {
  const { user, isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-gray-50">
        <div className="flex flex-col items-center gap-3">
          <div className="h-10 w-10 animate-spin rounded-full border-4 border-primary-600 border-t-transparent"></div>
          <p className="text-sm font-semibold text-gray-600">Verifying security credentials...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated || !user) {
    // Redirect to login, remembering the origin destination
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // If specific roles are required, verify user's role
  if (allowedRoles.length > 0) {
    const userRole = (user.role || '').toUpperCase();
    const hasRole = allowedRoles.some((r) => r.toUpperCase() === userRole);

    if (!hasRole) {
      // Role mismatch: redirect to their designated portal
      if (userRole === 'NGO') {
        return <Navigate to="/ngo" replace />;
      }
      if (userRole === 'VOLUNTEER') {
        return <Navigate to="/volunteer" replace />;
      }
      return <Navigate to="/donor" replace />;
    }
  }

  return children;
};

export default ProtectedRoute;
