import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { DashboardLayout } from './layouts/DashboardLayout';
import { LoginPage } from './pages/LoginPage';
import { SuperAdminDashboard } from './pages/SuperAdminDashboard';
import { StudentDashboard } from './pages/StudentDashboard';
import { FacultyDashboard } from './pages/FacultyDashboard';
import { LiveRecognitionPage } from './pages/LiveRecognitionPage';
import { FaceEnrollmentPage } from './pages/FaceEnrollmentPage';
import { StudentManagementPage } from './pages/StudentManagementPage';
import { SessionManagementPage } from './pages/SessionManagementPage';
import { FacultyManagementPage } from './pages/FacultyManagementPage';
import { ReportsPage } from './pages/ReportsPage';
import { AuditLogsPage } from './pages/AuditLogsPage';
import { SystemSettingsPage } from './pages/SystemSettingsPage';

// Protected Route Wrapper
const ProtectedRoute: React.FC<{ children: React.ReactNode; allowedRoles?: string[] }> = ({
  children,
  allowedRoles,
}) => {
  const { isAuthenticated, isLoading, role } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center text-white text-xs">
        <div className="w-8 h-8 border-3 border-brand-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  const normalizedRole = (role || '').toLowerCase();
  const normalizedAllowed = (allowedRoles || []).map((r) => r.toLowerCase());

  if (allowedRoles && role && !normalizedAllowed.includes(normalizedRole)) {
    return <Navigate to="/dashboard" replace />;
  }

  return <DashboardLayout>{children}</DashboardLayout>;
};

const DashboardRouter: React.FC = () => {
  const { role } = useAuth();
  const normalizedRole = (role || '').toLowerCase();
  if (normalizedRole === 'student') {
    return <StudentDashboard />;
  }
  if (normalizedRole === 'faculty') {
    return <FacultyDashboard />;
  }
  return <SuperAdminDashboard />;
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardRouter />
              </ProtectedRoute>
            }
          />

          <Route
            path="/live-recognition"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin', 'faculty']}>
                <LiveRecognitionPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/face-enrollment"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin', 'faculty']}>
                <FaceEnrollmentPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/students"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin', 'faculty']}>
                <StudentManagementPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/faculty"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin']}>
                <FacultyManagementPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/sessions"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin', 'faculty']}>
                <SessionManagementPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/reports"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin', 'faculty']}>
                <ReportsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/audit-logs"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin']}>
                <AuditLogsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/settings"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'admin']}>
                <SystemSettingsPage />
              </ProtectedRoute>
            }
          />

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;

