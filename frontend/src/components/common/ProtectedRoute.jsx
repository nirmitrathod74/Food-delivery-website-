import React from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

export default function ProtectedRoute({ allowedRoles, children }) {
  const { user, isAuthenticated, loading, activeRole } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-canvas">
        <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!isAuthenticated || !user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && allowedRoles.length > 0) {
    const userRoles = Array.isArray(user.roles) ? user.roles : [user.role || activeRole];
    const hasRole = allowedRoles.some((r) => userRoles.includes(r) || r === activeRole);
    const isAdmin = userRoles.includes('ADMIN') || activeRole === 'ADMIN';

    if (!hasRole && !isAdmin) {
      return <Navigate to="/" replace />;
    }
  }

  return children ? children : <Outlet />;
}
