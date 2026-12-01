import React, { useState, useEffect, useRef } from 'react';
import { WebcamFeed } from '../components/WebcamFeed';
import { AttendanceStatusBadge } from '../components/AttendanceStatusBadge';
import { recognitionService, attendanceService } from '../services/api';
import { AttendanceSession, RecognitionMatch } from '../types';
import {
  Camera,
  Play,
  Square,
  ShieldCheck,
  ShieldAlert,
  Users,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Zap,
} from 'lucide-react';

export const LiveRecognitionPage: React.FC = () => {
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessions, setSessions] = useState<AttendanceSession[]>([]);
  const [selectedSessionId, setSelectedSessionId] = useState<number | undefined>(undefined);
  const [requireLiveness, setRequireLiveness] = useState(true);

  const [matches, setMatches] = useState<RecognitionMatch[]>([]);
  const [processingTime, setProcessingTime] = useState<number>(0);
  const [unknownFaces, setUnknownFaces] = useState<number>(0);
  const [warningMessage, setWarningMessage] = useState<string | null>(null);

  const [recentAttendance, setRecentAttendance] = useState<any[]>([]);

  // Load active sessions
  useEffect(() => {
    const fetchSessions = async () => {
      try {
        const data = await attendanceService.getSessions({ status_filter: 'active' });
        setSessions(data);
        if (data.length > 0) {
          setSelectedSessionId(data[0].id);
        }
      } catch (err) {
        console.error('Failed to load active sessions:', err);
      }
    };
    fetchSessions();
  }, []);

  // Frame processing handler
  const handleFrameCapture = async (base64Image: string) => {
    try {
      const res = await recognitionService.verifyFrame(
        base64Image,
        selectedSessionId,
        requireLiveness
      );

      setMatches(res.matches || []);
      setProcessingTime(res.processing_time_ms || 0);
      setUnknownFaces(res.unknown_faces || 0);
      setWarningMessage(res.warning || null);

      // Add successful or duplicate marks to live feed
      if (res.matches && res.matches.length > 0) {
        res.matches.forEach((m: RecognitionMatch) => {
          if (m.is_match && m.attendance_status) {
            setRecentAttendance((prev) => {
              // Avoid duplicate logs within 10 seconds for the same student
              const exists = prev.slice(0, 5).some((p) => p.registration_id === m.registration_id);
              if (exists) return prev;
              return [
                {
                  student_id: m.student_id,
                  full_name: m.full_name,
                  registration_id: m.registration_id,
                  status: m.attendance_status,
                  confidence: m.confidence_percentage,
                  is_live: m.is_live,
                  timestamp: new Date().toLocaleTimeString(),
                },
                ...prev.slice(0, 19),
              ];
            });
          }
        });
      }
    } catch (err) {
      console.error('Frame recognition error:', err);
    }
  };

  const selectedSession = sessions.find((s) => s.id === selectedSessionId);

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 tracking-tight">Real-Time Facial Recognition</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Automated student attendance marking with live Presentation Attack Detection (PAD)
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setIsStreaming(!isStreaming)}
            className={`inline-flex items-center px-4 py-2 rounded-xl text-xs font-semibold shadow-sm transition ${
              isStreaming
                ? 'bg-rose-600 hover:bg-rose-700 text-white'
                : 'bg-brand-600 hover:bg-brand-700 text-white shadow-brand-500/20'
            }`}
          >
            {isStreaming ? (
              <>
                <Square className="w-4 h-4 mr-2" />
                Stop Camera Feed
              </>
            ) : (
              <>
                <Play className="w-4 h-4 mr-2" />
                Start Camera Recognition
              </>
            )}
          </button>
        </div>
      </div>

      {/* Control Bar: Session Selector and Liveness Toggle */}
      <div className="bg-white rounded-xl border border-slate-200/80 p-4 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <span className="text-xs font-semibold text-slate-700">Active Session:</span>
          <select
            value={selectedSessionId || ''}
            onChange={(e) => setSelectedSessionId(Number(e.target.value))}
            className="text-xs font-medium bg-slate-50 border border-slate-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-brand-500"
          >
            {sessions.map((sess) => (
              <option key={sess.id} value={sess.id}>
                {sess.session_name} ({sess.course_name})
              </option>
            ))}
            {sessions.length === 0 && <option value="">No Active Session Found</option>}
          </select>
          {selectedSession && (
            <span className="text-[11px] font-mono text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              Session Live &bull; Late Window: {selectedSession.allowed_late_minutes}m
            </span>
          )}
        </div>

        <div className="flex items-center space-x-2">
          <label className="flex items-center cursor-pointer text-xs font-medium text-slate-700 select-none">
            <input
              type="checkbox"
              checked={requireLiveness}
              onChange={(e) => setRequireLiveness(e.target.checked)}
              className="sr-only peer"
            />
            <div className="w-9 h-5 bg-slate-300 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-emerald-600 relative"></div>
            <span className="ml-2.5 flex items-center">
              <ShieldCheck className="w-3.5 h-3.5 mr-1 text-emerald-600" />
              Anti-Spoofing (Liveness Check)
            </span>
          </label>
        </div>
      </div>

      {/* Main Grid: Video Stream vs Live Feed */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Camera Feed Column */}
        <div className="lg:col-span-2 space-y-4">
          <div className="relative">
            <WebcamFeed
              isStreaming={isStreaming}
              onFrameCapture={handleFrameCapture}
              captureIntervalMs={700}
              overlayChildren={
                matches.length > 0 && (
                  <div className="absolute inset-0 pointer-events-none p-4 flex flex-col justify-between">
                    {/* Top Detection Alert */}
                    <div className="flex justify-between items-start">
                      <div className="bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-lg border border-slate-700 text-white text-xs flex items-center space-x-2">
                        <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
                        <span>Detected: {matches.length} face(s)</span>
                      </div>
                      <div className="bg-slate-900/80 backdrop-blur-md px-2.5 py-1 rounded text-[11px] font-mono text-cyan-300 border border-slate-700">
                        {processingTime} ms
                      </div>
                    </div>

                    {/* Bottom Face Recognition Tags */}
                    <div className="flex flex-wrap gap-2">
                      {matches.map((m, idx) => (
                        <div
                          key={idx}
                          className={`backdrop-blur-md px-3 py-2 rounded-xl border text-xs shadow-lg flex items-center space-x-2 ${
                            !m.is_match
                              ? 'bg-slate-900/90 border-slate-700 text-slate-300'
                              : !m.is_live
                              ? 'bg-rose-950/90 border-rose-600 text-rose-200'
                              : m.attendance_status === 'already_marked'
                              ? 'bg-amber-950/90 border-amber-600 text-amber-200'
                              : 'bg-emerald-950/90 border-emerald-500 text-emerald-100'
                          }`}
                        >
                          <div className="w-2 h-2 rounded-full bg-current" />
                          <div>
                            <p className="font-bold leading-tight">{m.full_name}</p>
                            <p className="text-[10px] opacity-80 font-mono">
                              {m.registration_id} &bull; {m.confidence_percentage}% match
                            </p>
                            {!m.is_live && (
                              <p className="text-[10px] text-rose-400 font-bold mt-0.5">
                                ⚠ SPOOF ATTEMPT REJECTED
                              </p>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )
              }
            />
          </div>

          {/* Warning banner if multiple faces or spoof detected */}
          {warningMessage && (
            <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 text-xs flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 shrink-0 text-amber-600" />
              <span>{warningMessage} - Ensure individual face presentation for accurate logging.</span>
            </div>
          )}

          {/* Quick Metrics Bar */}
          <div className="grid grid-cols-4 gap-3">
            <div className="bg-white p-3 rounded-xl border border-slate-200/80 shadow-sm text-center">
              <p className="text-[10px] font-semibold text-slate-400 uppercase">Faces in Frame</p>
              <p className="text-xl font-bold text-slate-900 mt-0.5">{matches.length}</p>
            </div>
            <div className="bg-white p-3 rounded-xl border border-slate-200/80 shadow-sm text-center">
              <p className="text-[10px] font-semibold text-slate-400 uppercase">Inference Time</p>
              <p className="text-xl font-bold text-slate-900 mt-0.5">{processingTime}ms</p>
            </div>
            <div className="bg-white p-3 rounded-xl border border-slate-200/80 shadow-sm text-center">
              <p className="text-[10px] font-semibold text-slate-400 uppercase">Unknown Faces</p>
              <p className="text-xl font-bold text-slate-900 mt-0.5">{unknownFaces}</p>
            </div>
            <div className="bg-white p-3 rounded-xl border border-slate-200/80 shadow-sm text-center">
              <p className="text-[10px] font-semibold text-slate-400 uppercase">Liveness Engine</p>
              <p className="text-xs font-bold text-emerald-600 mt-1.5 flex items-center justify-center">
                <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> ACTIVE
              </p>
            </div>
          </div>
        </div>

        {/* Live Attendance Stream Column */}
        <div className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-sm flex flex-col h-[520px]">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div>
              <h3 className="font-bold text-sm text-slate-900">Live Attendance Stream</h3>
              <p className="text-[11px] text-slate-500">Real-time verification log</p>
            </div>
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-slate-100 mt-2">
            {recentAttendance.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center p-6 text-slate-400">
                <Camera className="w-8 h-8 mb-2 stroke-[1.5]" />
                <p className="text-xs font-medium">Camera recognition is idle.</p>
                <p className="text-[11px] text-slate-400 mt-1">
                  Start the camera to begin automated attendance logging.
                </p>
              </div>
            ) : (
              recentAttendance.map((item, idx) => (
                <div key={idx} className="py-2.5 flex items-center justify-between">
                  <div className="min-w-0 pr-2">
                    <p className="text-xs font-semibold text-slate-900 truncate">{item.full_name}</p>
                    <p className="text-[10px] font-mono text-slate-500">
                      {item.registration_id} &bull; {item.timestamp}
                    </p>
                  </div>
                  <div className="shrink-0 flex items-center space-x-2">
                    <span className="text-[10px] font-mono text-slate-400">{item.confidence}%</span>
                    <AttendanceStatusBadge status={item.status} size="sm" />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

