import React, { useState, useEffect } from 'react';
import { attendanceService, reportService } from '../services/api';
import { AttendanceSession, AttendanceRecord } from '../types';
import { AttendanceStatusBadge } from '../components/AttendanceStatusBadge';
import {
  FileSpreadsheet,
  FileText,
  FileDown,
  Download,
  Calendar,
  Filter,
} from 'lucide-react';

export const ReportsPage: React.FC = () => {
  const [sessions, setSessions] = useState<AttendanceSession[]>([]);
  const [selectedSessionId, setSelectedSessionId] = useState<number | ''>('');
  const [records, setRecords] = useState<AttendanceRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [exportingFormat, setExportingFormat] = useState<'pdf' | 'excel' | 'csv' | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);

  const handleDownload = async (format: 'pdf' | 'excel' | 'csv') => {
    if (!selectedSessionId) return;
    setExportingFormat(format);
    setExportError(null);
    try {
      if (format === 'pdf') {
        await reportService.exportPdf(Number(selectedSessionId));
      } else if (format === 'excel') {
        await reportService.exportExcel(Number(selectedSessionId));
      } else if (format === 'csv') {
        await reportService.exportCsv(Number(selectedSessionId));
      }
    } catch (err: any) {
      console.error('Export error:', err);
      setExportError(err.response?.data?.detail || 'Failed to download report. Please check server logs.');
    } finally {
      setExportingFormat(null);
    }
  };

  useEffect(() => {
    const fetchSessions = async () => {
      try {
        const data = await attendanceService.getSessions();
        setSessions(data);
        if (data.length > 0) {
          setSelectedSessionId(data[0].id);
        }
      } catch (err) {
        console.error(err);
      }
    };
    fetchSessions();
  }, []);

  useEffect(() => {
    if (!selectedSessionId) return;
    const fetchRecords = async () => {
      setLoading(true);
      try {
        const data = await attendanceService.getRecords({ session_id: Number(selectedSessionId) });
        setRecords(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchRecords();
  }, [selectedSessionId]);

  const selectedSession = sessions.find((s) => s.id === Number(selectedSessionId));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 tracking-tight">Automated Attendance Reporting</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Export institutional compliance reports in PDF, Microsoft Excel, and standard CSV formats
          </p>
        </div>

        {selectedSessionId && (
          <div className="flex items-center space-x-2">
            <button
              onClick={() => handleDownload('pdf')}
              disabled={exportingFormat !== null}
              className="inline-flex items-center px-3 py-2 rounded-xl text-xs font-semibold bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200 transition disabled:opacity-50"
            >
              <FileText className={`w-3.5 h-3.5 mr-1.5 text-rose-600 ${exportingFormat === 'pdf' ? 'animate-pulse' : ''}`} />
              {exportingFormat === 'pdf' ? 'Generating PDF...' : 'Download PDF'}
            </button>
            <button
              onClick={() => handleDownload('excel')}
              disabled={exportingFormat !== null}
              className="inline-flex items-center px-3 py-2 rounded-xl text-xs font-semibold bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 transition disabled:opacity-50"
            >
              <FileSpreadsheet className={`w-3.5 h-3.5 mr-1.5 text-emerald-600 ${exportingFormat === 'excel' ? 'animate-pulse' : ''}`} />
              {exportingFormat === 'excel' ? 'Generating Excel...' : 'Download Excel'}
            </button>
            <button
              onClick={() => handleDownload('csv')}
              disabled={exportingFormat !== null}
              className="inline-flex items-center px-3 py-2 rounded-xl text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-300 transition disabled:opacity-50"
            >
              <FileDown className={`w-3.5 h-3.5 mr-1.5 text-slate-600 ${exportingFormat === 'csv' ? 'animate-pulse' : ''}`} />
              {exportingFormat === 'csv' ? 'Generating CSV...' : 'Download CSV'}
            </button>
          </div>
        )}
      </div>

      {exportError && (
        <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-center justify-between">
          <span>{exportError}</span>
          <button onClick={() => setExportError(null)} className="font-bold ml-2 text-red-900">&times;</button>
        </div>
      )}

      {/* Session Selector Card */}
      <div className="bg-white rounded-xl border border-slate-200/80 p-4 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <Calendar className="w-4 h-4 text-brand-600" />
          <span className="text-xs font-semibold text-slate-700">Select Academic Session:</span>
          <select
            value={selectedSessionId}
            onChange={(e) => setSelectedSessionId(Number(e.target.value))}
            className="text-xs bg-slate-50 border border-slate-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-brand-500"
          >
            {sessions.map((sess) => (
              <option key={sess.id} value={sess.id}>
                {sess.session_date} &bull; {sess.session_name} ({sess.class_name})
              </option>
            ))}
          </select>
        </div>

        {selectedSession && (
          <div className="text-xs text-slate-600 flex items-center space-x-4">
            <span>Course: <b className="text-slate-900">{selectedSession.course_name}</b></span>
            <span>Faculty: <b className="text-slate-900">{selectedSession.faculty_name || 'Dr. Alan Turing'}</b></span>
          </div>
        )}
      </div>

      {/* Records Preview Table */}
      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="px-5 py-3 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
          <h3 className="font-bold text-xs uppercase tracking-wider text-slate-600">
            Report Data Preview ({records.length} Recorded Entries)
          </h3>
          <span className="text-xs text-slate-400 font-mono">Format: IEEE-Compliant Academic Log</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider text-[10px]">
                <th className="py-2.5 px-4">#</th>
                <th className="py-2.5 px-4">Registration ID</th>
                <th className="py-2.5 px-4">Student Name</th>
                <th className="py-2.5 px-4">Attendance Status</th>
                <th className="py-2.5 px-4">Biometric Confidence</th>
                <th className="py-2.5 px-4">Liveness Metric</th>
                <th className="py-2.5 px-4">Marked At</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {records.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-400">
                    No attendance records for the selected session.
                  </td>
                </tr>
              ) : (
                records.map((r, idx) => (
                  <tr key={r.id} className="hover:bg-slate-50/60 transition">
                    <td className="py-2.5 px-4 text-slate-400">{idx + 1}</td>
                    <td className="py-2.5 px-4 font-mono font-medium text-slate-900">{r.registration_id}</td>
                    <td className="py-2.5 px-4 font-semibold text-slate-900">{r.student_name}</td>
                    <td className="py-2.5 px-4">
                      <AttendanceStatusBadge status={r.status} size="sm" />
                    </td>
                    <td className="py-2.5 px-4 font-mono text-[11px] text-slate-700">
                      {Math.round(r.verification_score * 100)}%
                    </td>
                    <td className="py-2.5 px-4 font-mono text-[11px] text-slate-700">
                      {Math.round(r.liveness_score * 100)}%
                    </td>
                    <td className="py-2.5 px-4 text-slate-500 font-mono text-[11px]">
                      {new Date(r.timestamp).toLocaleTimeString()}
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

