export type UserRole = 'super_admin' | 'faculty' | 'student';

export interface User {
  id: number;
  email: string;
  full_name: string;
  phone?: string;
  role_id: number;
  role?: {
    id: number;
    name: UserRole;
    description?: string;
  };
  is_active: boolean;
  is_verified: boolean;
  last_login_at?: string;
  created_at: string;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  role: UserRole | null;
  isAuthenticated: boolean;
}

export interface Department {
  id: number;
  name: string;
  code: string;
  description?: string;
  created_at: string;
}

export interface Course {
  id: number;
  name: string;
  code: string;
  department_id: number;
  department_name?: string;
  description?: string;
  created_at: string;
}

export interface ClassGroup {
  id: number;
  name: string;
  batch_year: number;
  section: string;
  course_id: number;
  department_id: number;
  course_name?: string;
  department_name?: string;
  created_at: string;
}

export interface Student {
  id: number;
  registration_id: string;
  user_id: number;
  department_id: number;
  class_id: number;
  full_name: string;
  email: string;
  phone?: string;
  enrollment_year: number;
  profile_photo_url?: string;
  status: 'active' | 'inactive' | 'suspended';
  biometric_consent: boolean;
  consent_date?: string;
  department_name?: string;
  class_name?: string;
  has_face_enrolled: boolean;
  created_at: string;
}

export interface AttendanceSession {
  id: number;
  session_name: string;
  course_id: number;
  department_id: number;
  class_id: number;
  faculty_id: number;
  session_date: string;
  start_time: string;
  end_time: string;
  allowed_late_minutes: number;
  status: 'scheduled' | 'active' | 'paused' | 'completed' | 'cancelled';
  course_name?: string;
  department_name?: string;
  class_name?: string;
  faculty_name?: string;
  total_enrolled_students?: number;
  present_count?: number;
  late_count?: number;
  absent_count?: number;
  created_at: string;
}

export interface AttendanceRecord {
  id: number;
  session_id: number;
  student_id: number;
  student_name?: string;
  registration_id?: string;
  status: 'present' | 'late' | 'absent' | 'excused' | 'pending_verification';
  timestamp: string;
  verification_score: number;
  liveness_score: number;
  marked_by: string;
  is_manual_override: boolean;
  notes?: string;
  session_name?: string;
  course_name?: string;
}

export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface RecognitionMatch {
  student_id: number;
  registration_id: string;
  full_name: string;
  similarity: number;
  confidence_percentage: number;
  is_match: boolean;
  bbox: BoundingBox;
  liveness_score: number;
  is_live: boolean;
  attendance_status?: string;
}

export interface RecognitionFrameResponse {
  timestamp: string;
  faces_detected: number;
  matches: RecognitionMatch[];
  unknown_faces: number;
  processing_time_ms: number;
  warning?: string;
}

export interface DashboardStats {
  total_students: number;
  total_faculty: number;
  total_departments: number;
  total_active_sessions: number;
  today_present: number;
  today_absent: number;
  today_late: number;
  average_attendance_percentage: number;
  recognition_success_rate: number;
  failed_verification_attempts: number;
}

export interface TrendPoint {
  date: string;
  present: number;
  late: number;
  absent: number;
  percentage: number;
}

export interface DepartmentAttendanceStat {
  department_id: number;
  department_name: string;
  department_code: string;
  total_students: number;
  attendance_percentage: number;
}

export interface LowAttendanceAlert {
  student_id: number;
  registration_id: string;
  student_name: string;
  department_name: string;
  class_name: string;
  attendance_percentage: number;
  attended_sessions: number;
  total_sessions: number;
  status_tier: 'warning' | 'critical';
}

export interface AuditLog {
  id: number;
  user_id?: number;
  user_email?: string;
  action: string;
  entity_type?: string;
  entity_id?: string;
  ip_address?: string;
  details?: string;
  timestamp: string;
}

