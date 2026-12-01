import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { attendanceService } from '../services/api';
import { AttendanceRecord } from '../types';
import { AttendanceStatusBadge } from '../components/AttendanceStatusBadge';
import { StatsCard } from '../components/StatsCard';
import {
  User,
  CheckCircle,
  Clock,
  XCircle,
  Percent,
  Calendar,
  AlertCircle,
  FileEdit,
  X,
} from 'lucide-react';

export const StudentDashboard: React.FC = () => {
  const { user } = useAuth();
  const [records, setRecords] = useState<AttendanceRecord[]>([]);
  const [loading, setLoading] = useState(true);

  // Correction Modal State
  const [selectedRecord, setSelectedRecord] = useState<AttendanceRecord | null>(null);
  const [correctionReason, setCorrectionReason] = useState('');
  const [desiredStatus, setDesiredStatus] = useState('present');
  const [correctionMsg, setCorrectionMsg] = useState<string | null>(null);

  useEffect(() => {
    const fetchPersonalAttendance = async () => {
      if (!user) return;
      try {
        // Query user's records
        const data = await attendanceService.getRecords();
        setRecords(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchPersonalAttendance();
  }, [user]);

  const presentCount = records.filter((r) => r.status === 'present').length;
  const lateCount = records.filter((r) => r.status === 'late').length;
  const absentCount = records.filter((r) => r.status === 'absent').length;
  const total = records.length;
  const attendanceRate = total > 0 ? Math.round(((presentCount + lateCount) / total) * 100) : 100;

  const handleCorrectionSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRecord) return;
    try {
      await attendanceService.requestCorrection({
        attendance_record_id: selectedRecord.id,
        new_status: desiredStatus,
        reason: correctionReason,
      });
      setCorrectionMsg('Correction request submitted to department head for review.');
      setTimeout(() => {
        setSelectedRecord(null);
        setCorrectionMsg(null);
        setCorrectionReason('');
      }, 2000);
    } catch (e) {
      alert('Failed to submit correction request.');
    }
  };

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="bg-gradient-to-r from-brand-900 via-brand-800 to-indigo-900 rounded-2xl p-6 text-white shadow-sm flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <span className="inline-block px-2 py-0.5 rounded text-[10px] font-semibold bg-white/20 text-white mb-2">
            Student Portal
          </span>
          <h2 className="text-xl font-bold">{user?.full_name}</h2>
          <p className="text-xs text-brand-200 mt-1">{user?.email} &bull; Biometric Registered</p>
        </div>

        <div className="bg-white/10 backdrop-blur-md px-5 py-3 rounded-xl border border-white/20 text-center">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-brand-200">Overall Attendance</p>
          <p className="text-3xl font-extrabold text-white mt-0.5">{attendanceRate}%</p>
          <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full inline-block mt-1 ${
            attendanceRate >= 75 ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'
          }`}>
            {attendanceRate >= 75 ? 'Eligible for Exams' : 'Attendance Shortage (<75%)'}
          </span>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatsCard
          title="Sessions Enrolled"
          value={total}
          subtitle="Curriculum Sessions"
          icon={Calendar}
          color="blue"
        />
        <StatsCard
          title="Present Records"
          value={presentCount}
          subtitle="On-time Verification"
          icon={CheckCircle}
          color="green"
        />
        <StatsCard
          title="Late Arrivals"
          value={lateCount}
          subtitle="Within Grace Window"
          icon={Clock}
          color="amber"
        />
        <StatsCard
          title="Absent Days"
          value={absentCount}
          subtitle="Unexcused Absences"
          icon={XCircle}
          color="red"
        />
      </div>

      {/* Attendance History Table */}
      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="px-5 py-3 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
          <h3 className="font-bold text-xs uppercase tracking-wider text-slate-600">
            Personal Attendance Records & Logs
          </h3>
          <span className="text-xs text-slate-400">Total: {records.length} entries</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider text-[10px]">
                <th className="py-2.5 px-4">Date & Time</th>
                <th className="py-2.5 px-4">Session Title</th>
                <th className="py-2.5 px-4">Course</th>
                <th className="py-2.5 px-4">Status</th>
                <th className="py-2.5 px-4">Verification Score</th>
                <th className="py-2.5 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {records.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-400">
                    No attendance records logged yet.
                  </td>
                </tr>
              ) : (
                records.map((rec) => (
                  <tr key={rec.id} className="hover:bg-slate-50/60 transition">
                    <td className="py-2.5 px-4 font-mono text-[11px] text-slate-600">
                      {new Date(rec.timestamp).toLocaleDateString()} &bull; {new Date(rec.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </td>
                    <td className="py-2.5 px-4 font-semibold text-slate-900">{rec.session_name || 'Standard Lecture'}</td>
                    <td className="py-2.5 px-4 text-slate-600">{rec.course_name || 'Computer Vision CS801'}</td>
                    <td className="py-2.5 px-4">
                      <AttendanceStatusBadge status={rec.status} size="sm" />
                    </td>
                    <td className="py-2.5 px-4 font-mono text-[11px] text-slate-700">
                      {Math.round(rec.verification_score * 100)}%
                    </td>
                    <td className="py-2.5 px-4 text-right">
                      <button
                        onClick={() => setSelectedRecord(rec)}
                        className="inline-flex items-center text-xs font-semibold text-brand-600 hover:text-brand-700"
                      >
                        <FileEdit className="w-3.5 h-3.5 mr-1" />
                        Dispute
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Dispute / Correction Modal */}
      {selectedRecord && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100 mb-4">
              <h3 className="font-bold text-base text-slate-900">Request Attendance Correction</h3>
              <button onClick={() => setSelectedRecord(null)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            {correctionMsg ? (
              <div className="p-4 rounded-xl bg-emerald-50 text-emerald-800 text-xs font-medium text-center">
                {correctionMsg}
              </div>
            ) : (
              <form onSubmit={handleCorrectionSubmit} className="space-y-3 text-xs">
                <div className="p-3 bg-slate-50 rounded-lg text-slate-600 space-y-1">
                  <p><b>Session:</b> {selectedRecord.session_name}</p>
                  <p><b>Current Status:</b> {selectedRecord.status.toUpperCase()}</p>
                  <p><b>Date:</b> {new Date(selectedRecord.timestamp).toLocaleDateString()}</p>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Requested Status</label>
                  <select
                    value={desiredStatus}
                    onChange={(e) => setDesiredStatus(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                  >
                    <option value="present">Present (On Time)</option>
                    <option value="excused">Excused (Medical / Official Leave)</option>
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Reason / Explanation</label>
                  <textarea
                    required
                    rows={3}
                    placeholder="Describe reason for dispute (e.g. verified with faculty proctor, network lag, medical certificate attached)..."
                    value={correctionReason}
                    onChange={(e) => setCorrectionReason(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2"
                  />
                </div>

                <div className="pt-3 flex justify-end space-x-2">
                  <button
                    type="button"
                    onClick={() => setSelectedRecord(null)}
                    className="px-4 py-2 rounded-xl text-slate-600 hover:bg-slate-100"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-semibold"
                  >
                    Submit Dispute
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

