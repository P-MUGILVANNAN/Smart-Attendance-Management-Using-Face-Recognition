import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { attendanceService, departmentService, courseService, classService } from '../services/api';
import { AttendanceSession, Department, Course, ClassGroup } from '../types';
import {
  CalendarCheck,
  Plus,
  Play,
  Pause,
  Square,
  Camera,
  Clock,
  Users,
  CheckCircle2,
  X,
} from 'lucide-react';

export const SessionManagementPage: React.FC = () => {
  const navigate = useNavigate();
  const [sessions, setSessions] = useState<AttendanceSession[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [classes, setClasses] = useState<ClassGroup[]>([]);
  const [loading, setLoading] = useState(false);

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [formData, setFormData] = useState({
    session_name: '',
    course_id: 1,
    department_id: 1,
    class_id: 1,
    session_date: new Date().toISOString().split('T')[0],
    start_time: '09:00:00',
    end_time: '10:30:00',
    allowed_late_minutes: 15,
  });

  const loadSessions = async () => {
    setLoading(true);
    try {
      const [sList, dList, cList, clList] = await Promise.all([
        attendanceService.getSessions(),
        departmentService.getAll(),
        courseService.getAll(),
        classService.getAll(),
      ]);
      setSessions(sList);
      setDepartments(dList);
      setCourses(cList);
      setClasses(clList);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSessions();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await attendanceService.createSession(formData);
      setShowCreateModal(false);
      loadSessions();
    } catch (e) {
      alert('Failed to create session');
    }
  };

  const handleStart = async (id: number) => {
    await attendanceService.startSession(id);
    loadSessions();
  };

  const handlePause = async (id: number) => {
    await attendanceService.pauseSession(id);
    loadSessions();
  };

  const handleStop = async (id: number) => {
    await attendanceService.stopSession(id);
    loadSessions();
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 tracking-tight">Attendance Session Management</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Create, schedule, and supervise classroom and examination attendance sessions
          </p>
        </div>

        <button
          onClick={() => setShowCreateModal(true)}
          className="inline-flex items-center px-4 py-2 rounded-xl text-xs font-semibold bg-brand-600 hover:bg-brand-700 text-white shadow-sm transition"
        >
          <Plus className="w-3.5 h-3.5 mr-1.5" />
          Create New Session
        </button>
      </div>

      {/* Sessions Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {sessions.map((sess) => {
          const total = (sess.present_count || 0) + (sess.late_count || 0) + (sess.absent_count || 0);
          const presentPct = total > 0 ? Math.round(((sess.present_count || 0) / total) * 100) : 0;
          const latePct = total > 0 ? Math.round(((sess.late_count || 0) / total) * 100) : 0;

          return (
            <div
              key={sess.id}
              className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-sm hover:shadow-md transition flex flex-col justify-between"
            >
              <div>
                <div className="flex items-start justify-between">
                  <div>
                    <span
                      className={`inline-block px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider mb-2 border ${
                        sess.status === 'active'
                          ? 'bg-emerald-50 text-emerald-700 border-emerald-200 animate-pulse'
                          : sess.status === 'completed'
                          ? 'bg-slate-100 text-slate-600 border-slate-200'
                          : 'bg-amber-50 text-amber-700 border-amber-200'
                      }`}
                    >
                      {sess.status}
                    </span>
                    <h3 className="font-bold text-slate-900 text-sm">{sess.session_name}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">{sess.course_name}</p>
                  </div>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Class Section:</span>
                    <span className="font-semibold">{sess.class_name}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Date & Window:</span>
                    <span className="font-mono text-[11px]">{sess.session_date} ({sess.start_time.slice(0, 5)} - {sess.end_time.slice(0, 5)})</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Allowed Late Arrival:</span>
                    <span>{sess.allowed_late_minutes} minutes</span>
                  </div>
                </div>

                {/* Progress bar */}
                <div className="mt-4">
                  <div className="flex justify-between text-[11px] mb-1">
                    <span className="font-medium text-slate-700">Enrolled: {sess.total_enrolled_students || 0}</span>
                    <span className="font-bold text-emerald-600">
                      {(sess.present_count || 0) + (sess.late_count || 0)} attended
                    </span>
                  </div>
                  <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden flex">
                    <div style={{ width: `${presentPct}%` }} className="bg-emerald-500 h-full" />
                    <div style={{ width: `${latePct}%` }} className="bg-amber-400 h-full" />
                  </div>
                </div>
              </div>

              {/* Action Controls */}
              <div className="mt-5 pt-3 border-t border-slate-100 flex items-center justify-between">
                <div className="flex items-center space-x-1.5">
                  {sess.status !== 'active' && sess.status !== 'completed' && (
                    <button
                      onClick={() => handleStart(sess.id)}
                      className="p-1.5 rounded-lg bg-emerald-50 text-emerald-700 hover:bg-emerald-100"
                      title="Start Session"
                    >
                      <Play className="w-4 h-4" />
                    </button>
                  )}
                  {sess.status === 'active' && (
                    <button
                      onClick={() => handlePause(sess.id)}
                      className="p-1.5 rounded-lg bg-amber-50 text-amber-700 hover:bg-amber-100"
                      title="Pause Session"
                    >
                      <Pause className="w-4 h-4" />
                    </button>
                  )}
                  {sess.status !== 'completed' && (
                    <button
                      onClick={() => handleStop(sess.id)}
                      className="p-1.5 rounded-lg bg-slate-100 text-slate-700 hover:bg-slate-200"
                      title="Complete Session"
                    >
                      <Square className="w-4 h-4" />
                    </button>
                  )}
                </div>

                <button
                  onClick={() => navigate('/live-recognition')}
                  className="inline-flex items-center text-xs font-semibold text-brand-600 hover:text-brand-700"
                >
                  <Camera className="w-3.5 h-3.5 mr-1" />
                  Open Live Cam
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Create Session Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-slate-200">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100 mb-4">
              <h3 className="font-bold text-base text-slate-900">Create Attendance Session</h3>
              <button onClick={() => setShowCreateModal(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreate} className="space-y-3 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Session Title</label>
                <input
                  type="text"
                  required
                  placeholder="CS801: Computer Vision Lecture 15"
                  value={formData.session_name}
                  onChange={(e) => setFormData({ ...formData, session_name: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Course</label>
                  <select
                    value={formData.course_id}
                    onChange={(e) => setFormData({ ...formData, course_id: Number(e.target.value) })}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                  >
                    {courses.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.code} - {c.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Class</label>
                  <select
                    value={formData.class_id}
                    onChange={(e) => setFormData({ ...formData, class_id: Number(e.target.value) })}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                  >
                    {classes.map((cl) => (
                      <option key={cl.id} value={cl.id}>
                        {cl.name}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-2">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Date</label>
                  <input
                    type="date"
                    required
                    value={formData.session_date}
                    onChange={(e) => setFormData({ ...formData, session_date: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Start Time</label>
                  <input
                    type="text"
                    required
                    value={formData.start_time}
                    onChange={(e) => setFormData({ ...formData, start_time: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">End Time</label>
                  <input
                    type="text"
                    required
                    value={formData.end_time}
                    onChange={(e) => setFormData({ ...formData, end_time: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Allowed Late Arrival (Minutes)</label>
                <input
                  type="number"
                  min="0"
                  max="60"
                  value={formData.allowed_late_minutes}
                  onChange={(e) => setFormData({ ...formData, allowed_late_minutes: Number(e.target.value) })}
                  className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                />
              </div>

              <div className="pt-4 flex justify-end space-x-2">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 rounded-xl text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-semibold shadow-sm"
                >
                  Create & Launch
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

