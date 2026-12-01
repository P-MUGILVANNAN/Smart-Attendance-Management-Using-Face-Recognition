import React, { useState, useEffect, useRef } from 'react';
import { studentService, faceService } from '../services/api';
import { Student } from '../types';
import {
  Camera,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  ShieldCheck,
  User,
  Sparkles,
  Trash2,
} from 'lucide-react';

export const FaceEnrollmentPage: React.FC = () => {
  const [students, setStudents] = useState<Student[]>([]);
  const [selectedStudentId, setSelectedStudentId] = useState<number | ''>('');
  const [consentGranted, setConsentGranted] = useState(false);

  const [samples, setSamples] = useState<{ image_base64: string; pose_label: string }[]>([]);
  const [currentPose, setCurrentPose] = useState<'frontal' | 'slight_left' | 'slight_right'>('frontal');
  const [isCapturing, setIsCapturing] = useState(false);

  const [loading, setLoading] = useState(false);
  const [enrollSuccess, setEnrollSuccess] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  // Load students
  useEffect(() => {
    const fetchStudents = async () => {
      try {
        const data = await studentService.getAll();
        setStudents(data);
        if (data.length > 0) {
          setSelectedStudentId(data[0].id);
        }
      } catch (err) {
        console.error('Failed to load students:', err);
      }
    };
    fetchStudents();
  }, []);

  // Initialize camera for enrollment
  useEffect(() => {
    let stream: MediaStream | null = null;
    const startCam = async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: 640, height: 480, facingMode: 'user' },
        });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      } catch (err) {
        setErrorMessage('Unable to access webcam. Please ensure camera permissions are allowed.');
      }
    };
    startCam();
    return () => {
      if (stream) stream.getTracks().forEach((t) => t.stop());
    };
  }, []);

  const captureSample = () => {
    if (!videoRef.current || !canvasRef.current) return;
    const video = videoRef.current;
    const canvas = canvasRef.current;

    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const base64 = canvas.toDataURL('image/jpeg', 0.9);

    const newSamples = [...samples, { image_base64: base64, pose_label: currentPose }];
    setSamples(newSamples);

    // Progress through poses
    if (currentPose === 'frontal') setCurrentPose('slight_left');
    else if (currentPose === 'slight_left') setCurrentPose('slight_right');
  };

  const clearSamples = () => {
    setSamples([]);
    setCurrentPose('frontal');
    setEnrollSuccess(null);
    setErrorMessage(null);
  };

  const handleEnrollment = async () => {
    if (!selectedStudentId) {
      setErrorMessage('Please select a student.');
      return;
    }
    if (!consentGranted) {
      setErrorMessage('Biometric consent must be acknowledged before storing facial templates.');
      return;
    }
    if (samples.length === 0) {
      setErrorMessage('Please capture at least 1 clear face image (3 recommended).');
      return;
    }

    setLoading(true);
    setErrorMessage(null);
    setEnrollSuccess(null);

    try {
      const res = await faceService.enroll(Number(selectedStudentId), samples, consentGranted);
      setEnrollSuccess(res.message);
      // Refresh students
      const updated = await studentService.getAll();
      setStudents(updated);
    } catch (err: any) {
      setErrorMessage(err.response?.data?.detail || 'Face enrollment failed. Ensure face is clearly visible.');
    } finally {
      setLoading(false);
    }
  };

  const selectedStudent = students.find((s) => s.id === Number(selectedStudentId));

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight">Biometric Face Enrollment</h2>
        <p className="text-xs text-slate-500 mt-0.5">
          Capture high-fidelity facial templates with privacy-compliant consent tracking & ArcFace encryption
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Camera Capture Feed */}
        <div className="lg:col-span-2 space-y-4">
          <div className="relative aspect-video bg-slate-900 rounded-2xl overflow-hidden shadow-inner border border-slate-800">
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover transform -scale-x-100"
            />
            <canvas ref={canvasRef} className="hidden" />

            {/* Pose Guidance Indicator */}
            <div className="absolute top-4 left-4 bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-xl border border-slate-700 text-white text-xs flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-brand-400" />
              <span>
                Target Angle: <b className="text-brand-300 uppercase">{currentPose.replace('_', ' ')}</b>
              </span>
            </div>

            {/* Oval Face Guide Overlay */}
            <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
              <div className="w-52 h-64 rounded-[50%] border-2 border-dashed border-cyan-400/60 shadow-[0_0_20px_rgba(34,211,238,0.2)]" />
            </div>
          </div>

          {/* Capture Controls */}
          <div className="flex items-center justify-between bg-white p-4 rounded-xl border border-slate-200/80 shadow-sm">
            <div className="flex items-center space-x-2">
              <button
                type="button"
                onClick={captureSample}
                disabled={samples.length >= 5}
                className="inline-flex items-center px-4 py-2 rounded-xl text-xs font-semibold bg-brand-600 hover:bg-brand-700 text-white shadow-sm transition disabled:opacity-50"
              >
                <Camera className="w-4 h-4 mr-2" />
                Capture Frame ({samples.length}/3)
              </button>
              {samples.length > 0 && (
                <button
                  type="button"
                  onClick={clearSamples}
                  className="inline-flex items-center px-3 py-2 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 transition"
                >
                  <RefreshCw className="w-3.5 h-3.5 mr-1" /> Reset
                </button>
              )}
            </div>

            <p className="text-xs text-slate-500">
              {samples.length === 0 ? 'No samples captured' : `${samples.length} valid frame(s) staged`}
            </p>
          </div>

          {/* Captured Sample Thumbnails */}
          {samples.length > 0 && (
            <div className="grid grid-cols-5 gap-3">
              {samples.map((s, idx) => (
                <div key={idx} className="relative rounded-lg overflow-hidden border border-slate-300 shadow-sm aspect-square bg-slate-100">
                  <img src={s.image_base64} alt={`Sample ${idx}`} className="w-full h-full object-cover" />
                  <span className="absolute bottom-1 left-1 bg-black/70 text-[9px] font-mono text-white px-1 rounded">
                    {s.pose_label}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right Column: Student Information & Consent */}
        <div className="space-y-4">
          <div className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-sm space-y-4">
            <h3 className="font-bold text-sm text-slate-900 flex items-center">
              <User className="w-4 h-4 mr-2 text-brand-600" />
              Enrollment Candidate
            </h3>

            {/* Select Student */}
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1.5">Select Student</label>
              <select
                value={selectedStudentId}
                onChange={(e) => setSelectedStudentId(Number(e.target.value))}
                className="w-full text-xs bg-slate-50 border border-slate-300 rounded-lg p-2.5 focus:outline-none focus:ring-2 focus:ring-brand-500"
              >
                {students.map((st) => (
                  <option key={st.id} value={st.id}>
                    {st.registration_id} - {st.full_name} ({st.department_name})
                  </option>
                ))}
              </select>
            </div>

            {selectedStudent && (
              <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs space-y-1">
                <p><b>Name:</b> {selectedStudent.full_name}</p>
                <p><b>Registration ID:</b> {selectedStudent.registration_id}</p>
                <p><b>Department:</b> {selectedStudent.department_name}</p>
                <p><b>Class:</b> {selectedStudent.class_name}</p>
                <p className="flex items-center pt-1">
                  <b>Status:</b>{' '}
                  <span className={`ml-1 px-1.5 py-0.2 rounded text-[10px] font-semibold ${selectedStudent.has_face_enrolled ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'}`}>
                    {selectedStudent.has_face_enrolled ? 'Enrolled' : 'Not Enrolled'}
                  </span>
                </p>
              </div>
            )}

            {/* Privacy and Informed Consent Checkbox */}
            <div className="p-3 rounded-lg bg-brand-50/60 border border-brand-200/60 text-xs space-y-2">
              <div className="flex items-start space-x-2">
                <input
                  type="checkbox"
                  id="biometricConsent"
                  checked={consentGranted}
                  onChange={(e) => setConsentGranted(e.target.checked)}
                  className="mt-0.5 rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                />
                <label htmlFor="biometricConsent" className="text-slate-700 leading-snug">
                  <b>Informed Biometric Consent:</b> I confirm that the candidate has granted explicit consent for facial biometric template extraction and storage. Templates are encrypted with Fernet AES-256 and subject to GDPR/DPDP deletion rights.
                </label>
              </div>
            </div>

            {/* Notifications */}
            {errorMessage && (
              <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-start space-x-2">
                <AlertCircle className="w-4 h-4 shrink-0 text-rose-500 mt-0.5" />
                <span>{errorMessage}</span>
              </div>
            )}

            {enrollSuccess && (
              <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-start space-x-2">
                <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-600 mt-0.5" />
                <span>{enrollSuccess}</span>
              </div>
            )}

            {/* Submit Enrollment Button */}
            <button
              type="button"
              onClick={handleEnrollment}
              disabled={loading || samples.length === 0 || !consentGranted}
              className="w-full py-2.5 rounded-xl text-xs font-semibold bg-brand-600 hover:bg-brand-700 text-white shadow-sm transition disabled:opacity-50 flex items-center justify-center"
            >
              {loading ? (
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <>
                  <ShieldCheck className="w-4 h-4 mr-2" />
                  Encrypt & Save Biometric Templates
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

