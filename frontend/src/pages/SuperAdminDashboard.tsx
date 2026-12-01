import React, { useState, useEffect } from 'react';
import { StatsCard } from '../components/StatsCard';
import { AttendanceChart } from '../components/AttendanceChart';
import { DepartmentBarChart } from '../components/DepartmentBarChart';
import { analyticsService } from '../services/api';
import { DashboardStats, TrendPoint, DepartmentAttendanceStat, LowAttendanceAlert } from '../types';
import {
  Users,
  GraduationCap,
  CalendarCheck,
  CheckCircle,
  Clock,
  XCircle,
  Percent,
  ShieldCheck,
  AlertTriangle,
} from 'lucide-react';

export const SuperAdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [trends, setTrends] = useState<TrendPoint[]>([]);
  const [deptStats, setDeptStats] = useState<DepartmentAttendanceStat[]>([]);
  const [lowAttendance, setLowAttendance] = useState<LowAttendanceAlert[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const [s, t, d, l] = await Promise.all([
          analyticsService.getDashboardKpis(),
          analyticsService.getDailyTrends(14),
          analyticsService.getDepartmentStats(),
          analyticsService.getLowAttendanceWarnings(75.0),
        ]);
        setStats(s);
        setTrends(t);
        setDeptStats(d);
        setLowAttendance(l);
      } catch (err) {
        console.error('Failed to load dashboard metrics:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  if (loading || !stats) {
    return (
      <div className="h-64 flex items-center justify-center">
        <div className="w-8 h-8 border-3 border-brand-600 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight">Institutional Attendance Analytics</h2>
        <p className="text-xs text-slate-500 mt-0.5">
          Real-time biometric recognition metrics, daily attendance volume, and automated early warnings
        </p>
      </div>

      {/* KPI Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatsCard
          title="Active Students"
          value={stats.total_students}
          subtitle={`${stats.total_departments} Academic Departments`}
          icon={GraduationCap}
          color="blue"
        />
        <StatsCard
          title="Today's Present"
          value={stats.today_present}
          subtitle={`${stats.today_late} Late Arrivals Recorded`}
          icon={CheckCircle}
          color="green"
        />
        <StatsCard
          title="Avg Attendance Rate"
          value={`${stats.average_attendance_percentage}%`}
          subtitle="Enterprise Benchmark: >75%"
          icon={Percent}
          color="indigo"
        />
        <StatsCard
          title="Recognition Accuracy"
          value={`${stats.recognition_success_rate}%`}
          subtitle={`${stats.failed_verification_attempts} Verification Failures`}
          icon={ShieldCheck}
          color="purple"
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <AttendanceChart data={trends} />
        <DepartmentBarChart data={deptStats} />
      </div>

      {/* Low Attendance Early Warnings Table */}
      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden p-5">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100 mb-3">
          <div className="flex items-center space-x-2">
            <AlertTriangle className="w-4 h-4 text-amber-500" />
            <h3 className="font-bold text-sm text-slate-900">Attendance Early-Warning Alerts (&lt; 75%)</h3>
          </div>
          <span className="text-xs font-semibold text-slate-500 font-mono">
            {lowAttendance.length} At-Risk Student(s) Identified
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-50 text-[10px] uppercase tracking-wider text-slate-600 font-semibold border-b border-slate-200">
                <th className="py-2.5 px-3">Registration ID</th>
                <th className="py-2.5 px-3">Student Name</th>
                <th className="py-2.5 px-3">Department & Class</th>
                <th className="py-2.5 px-3">Sessions Attended</th>
                <th className="py-2.5 px-3">Attendance %</th>
                <th className="py-2.5 px-3 text-right">Risk Level</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {lowAttendance.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-slate-400">
                    All enrolled students currently meet the minimum 75% attendance threshold.
                  </td>
                </tr>
              ) : (
                lowAttendance.map((st) => (
                  <tr key={st.student_id} className="hover:bg-slate-50/60 transition">
                    <td className="py-2.5 px-3 font-mono font-medium text-slate-900">{st.registration_id}</td>
                    <td className="py-2.5 px-3 font-semibold text-slate-900">{st.student_name}</td>
                    <td className="py-2.5 px-3 text-slate-600">{st.department_name} ({st.class_name})</td>
                    <td className="py-2.5 px-3 text-slate-600 font-mono">
                      {st.attended_sessions} / {st.total_sessions}
                    </td>
                    <td className="py-2.5 px-3 font-bold font-mono text-rose-600">
                      {st.attendance_percentage}%
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <span
                        className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                          st.status_tier === 'critical'
                            ? 'bg-rose-100 text-rose-800 border border-rose-200'
                            : 'bg-amber-100 text-amber-800 border border-amber-200'
                        }`}
                      >
                        {st.status_tier}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

