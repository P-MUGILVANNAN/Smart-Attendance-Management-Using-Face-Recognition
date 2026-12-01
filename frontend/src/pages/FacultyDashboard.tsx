import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { attendanceService, analyticsService } from '../services/api';
import { AttendanceSession, DashboardStats } from '../types';
import { StatsCard } from '../components/StatsCard';
import {
  CalendarCheck,
  Camera,
  Play,
  Pause,
  Square,
  Users,
  CheckCircle,
  Clock,
  ArrowRight,
  BookOpen,
} from 'lucide-react';

export const FacultyDashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [sessions, setSessions] = useState<AttendanceSession[]>([]);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    try {
      const [sessList, dashStats] = await Promise.all([
        attendanceService.getSessions(),
        analyticsService.getDashboardKpis(),
      ]);
      setSessions(sessList);
      setStats(dashStats);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleStart = async (id: number) => {
    await attendanceService.startSession(id);
    loadData();
  };

  const handlePause = async (id: number) => {
    await attendanceService.pauseSession(id);
    loadData();
  };

  const handleStop = async (id: number) => {
    await attendanceService.stopSession(id);
    loadData();
  };

  const activeSessions = sessions.filter((s) => s.status === 'active');

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 rounded-2xl p-6 text-white shadow-sm flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <span className="inline-block px-2 py-0.5 rounded text-[10px] font-semibold bg-white/20 text-white mb-2">
            Faculty Proctor Portal
          </span>
          <h2 className="text-xl font-bold">Welcome, {user?.full_name}</h2>
          <p className="text-xs text-blue-200 mt-1">
            Department of Computer Science & Engineering &bull; Instructor ID: FAC202401
          </p>
        </div>

        <button
          onClick={() => navigate('/live-recognition')}
          className="inline-flex items-center px-4 py-2.5 rounded-xl bg-brand-500 hover:bg-brand-600 text-white text-xs font-semibold shadow-lg shadow-brand-500/30 transition"
        >
          <Camera className="w-4 h-4 mr-2" />
          Launch Live Attendance Cam
        </button>
      </div>

      {/* KPI Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatsCard
            title="Active Sessions"
            value={activeSessions.length}
            subtitle="Conducted Live Today"
            icon={CalendarCheck}
            color="blue"
          />
          <StatsCard
            title="Present Today"
            value={stats.today_present}
            subtitle="Verified On-Time"
            icon={CheckCircle}
            color="green"
          />
          <StatsCard
            title="Late Arrivals"
            value={stats.today_late}
            subtitle="Within Grace Period"
            icon={Clock}
            color="amber"
          />
          <StatsCard
            title="Enrolled Students"
            value={stats.total_students}
            subtitle="Across All Courses"
            icon={Users}
            color="indigo"
          />
        </div>
      )}

      {/* Today's Teaching Sessions */}
      <div className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-sm space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <div>
            <h3 className="font-bold text-sm text-slate-900">Your Scheduled Sessions</h3>
            <p className="text-xs text-slate-500 mt-0.5">Manage and supervise ongoing lecture attendance</p>
          </div>
          <button
            onClick={() => navigate('/sessions')}
            className="text-xs font-semibold text-brand-600 hover:text-brand-700 flex items-center"
          >
            All Sessions <ArrowRight className="w-3.5 h-3.5 ml-1" />
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {sessions.slice(0, 4).map((sess) => (
            <div
              key={sess.id}
              className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-white transition flex flex-col justify-between space-y-3"
            >
              <div>
                <div className="flex items-center justify-between">
                  <span
                    className={`inline-block px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider border ${
                      sess.status === 'active'
                        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        : sess.status === 'completed'
                        ? 'bg-slate-100 text-slate-600 border-slate-200'
                        : 'bg-amber-50 text-amber-700 border-amber-200'
                    }`}
                  >
                    {sess.status}
                  </span>
                  <span className="text-[11px] font-mono text-slate-500">{sess.session_date}</span>
                </div>

                <h4 className="font-bold text-slate-900 text-xs mt-2">{sess.session_name}</h4>
                <p className="text-[11px] text-slate-500">{sess.course_name} &bull; {sess.class_name}</p>
                <p className="text-[11px] text-slate-500 font-mono mt-1">
                  Time: {sess.start_time.slice(0, 5)} - {sess.end_time.slice(0, 5)}
                </p>
              </div>

              <div className="pt-2 border-t border-slate-200 flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-700">
                  {(sess.present_count || 0) + (sess.late_count || 0)} Students Verified
                </span>
                <div className="flex items-center space-x-1.5">
                  {sess.status !== 'active' && sess.status !== 'completed' && (
                    <button
                      onClick={() => handleStart(sess.id)}
                      className="p-1 rounded bg-emerald-50 text-emerald-700 hover:bg-emerald-100"
                      title="Start Session"
                    >
                      <Play className="w-3.5 h-3.5" />
                    </button>
                  )}
                  {sess.status === 'active' && (
                    <button
                      onClick={() => handlePause(sess.id)}
                      className="p-1 rounded bg-amber-50 text-amber-700 hover:bg-amber-100"
                      title="Pause Session"
                    >
                      <Pause className="w-3.5 h-3.5" />
                    </button>
                  )}
                  {sess.status !== 'completed' && (
                    <button
                      onClick={() => handleStop(sess.id)}
                      className="p-1 rounded bg-slate-100 text-slate-700 hover:bg-slate-200"
                      title="Complete Session"
                    >
                      <Square className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

