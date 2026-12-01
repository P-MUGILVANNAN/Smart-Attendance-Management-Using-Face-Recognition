import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Camera,
  UserCheck,
  Users,
  GraduationCap,
  CalendarCheck,
  BarChart3,
  FileSpreadsheet,
  ShieldAlert,
  Settings,
  LogOut,
  Menu,
  X,
  Sparkles,
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface LayoutProps {
  children: React.ReactNode;
}

export const DashboardLayout: React.FC<LayoutProps> = ({ children }) => {
  const { user, role, logout } = useAuth();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard, roles: ['super_admin', 'admin', 'faculty', 'student'] },
    { name: 'Live Face Recognition', href: '/live-recognition', icon: Camera, roles: ['super_admin', 'admin', 'faculty'] },
    { name: 'Face Enrollment', href: '/face-enrollment', icon: UserCheck, roles: ['super_admin', 'admin', 'faculty'] },
    { name: 'Student Management', href: '/students', icon: Users, roles: ['super_admin', 'admin', 'faculty'] },
    { name: 'Faculty Management', href: '/faculty', icon: GraduationCap, roles: ['super_admin', 'admin'] },
    { name: 'Attendance Sessions', href: '/sessions', icon: CalendarCheck, roles: ['super_admin', 'admin', 'faculty'] },
    { name: 'Attendance Reports', href: '/reports', icon: FileSpreadsheet, roles: ['super_admin', 'admin', 'faculty'] },
    { name: 'Audit Logs', href: '/audit-logs', icon: ShieldAlert, roles: ['super_admin', 'admin'] },
    { name: 'Settings', href: '/settings', icon: Settings, roles: ['super_admin', 'admin'] },
  ];

  const normalizedRole = (role || '').toLowerCase();
  const allowedNav = navigation.filter(
    (item) => !role || item.roles.map((r) => r.toLowerCase()).includes(normalizedRole)
  );

  const roleLabels: Record<string, { label: string; badge: string }> = {
    super_admin: { label: 'Super Admin', badge: 'bg-purple-100 text-purple-700 border-purple-200' },
    admin: { label: 'Administrator', badge: 'bg-purple-100 text-purple-700 border-purple-200' },
    faculty: { label: 'Faculty Proctor', badge: 'bg-blue-100 text-blue-700 border-blue-200' },
    student: { label: 'Student', badge: 'bg-emerald-100 text-emerald-700 border-emerald-200' },
  };

  const currentRoleInfo = (normalizedRole && roleLabels[normalizedRole]) || { label: 'User', badge: 'bg-slate-100 text-slate-700' };

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Mobile Sidebar Backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/50 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-slate-900 text-white flex flex-col transition-transform duration-300 ease-in-out lg:static lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div className="h-16 px-6 flex items-center justify-between border-b border-slate-800">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-white shadow-md shadow-brand-500/20">
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <h1 className="font-bold text-sm tracking-wide text-white">Smart Attendance</h1>
              <p className="text-[10px] text-slate-400 font-mono">FaceNet + Anti-Spoof</p>
            </div>
          </div>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden text-slate-400 hover:text-white"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Navigation Items */}
        <div className="flex-1 px-3 py-6 space-y-1 overflow-y-auto">
          <p className="px-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-2">
            Navigation Menu
          </p>
          {allowedNav.map((item) => {
            const isActive = location.pathname === item.href;
            const Icon = item.icon;
            return (
              <Link
                key={item.name}
                to={item.href}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center px-3 py-2.5 rounded-lg text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-brand-600 text-white shadow-sm'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`}
              >
                <Icon className={`w-4 h-4 mr-3 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                {item.name}
              </Link>
            );
          })}
        </div>

        {/* User Card at Bottom */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/40">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3 overflow-hidden">
              <div className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center font-bold text-xs text-brand-300">
                {user?.full_name?.charAt(0) || 'U'}
              </div>
              <div className="truncate">
                <p className="text-xs font-semibold text-white truncate">{user?.full_name || 'Academic User'}</p>
                <span className={`inline-block px-1.5 py-0.2 rounded text-[10px] border ${currentRoleInfo.badge}`}>
                  {currentRoleInfo.label}
                </span>
              </div>
            </div>
            <button
              onClick={() => logout()}
              title="Sign Out"
              className="p-1.5 text-slate-400 hover:text-rose-400 hover:bg-slate-800 rounded-lg transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Navbar */}
        <header className="h-16 bg-white border-b border-slate-200/80 px-6 flex items-center justify-between">
          <div className="flex items-center">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden mr-4 text-slate-600 hover:text-slate-900"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center space-x-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-xs font-medium text-slate-600">Biometric Engine Online (ArcFace 512-D)</span>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <span className="text-xs text-slate-500 hidden sm:inline-block">
              {new Date().toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })}
            </span>
            <div className="h-4 w-px bg-slate-200 hidden sm:inline-block" />
            <span className="text-xs font-mono text-slate-600 font-medium bg-slate-100 px-2.5 py-1 rounded-md border border-slate-200">
              {user?.email}
            </span>
          </div>
        </header>

        {/* Page Content Viewport */}
        <main className="flex-1 overflow-y-auto p-6 md:p-8">
          <div className="max-w-7xl mx-auto">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
};

