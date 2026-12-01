from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, EmailStr, Field

# ----------------- Auth & Token Schemas -----------------
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_id: int
    full_name: str
    email: str

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = None
    type: Optional[str] = None
    exp: Optional[int] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    reset_token: str
    new_password: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

# ----------------- User Schemas -----------------
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    role_id: int
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class RoleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    role_id: int
    role: Optional[RoleResponse] = None
    is_active: bool
    is_verified: bool
    last_login_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

# ----------------- Department & Course Schemas -----------------
class DepartmentBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None

class DepartmentResponse(DepartmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class CourseBase(BaseModel):
    name: str
    code: str
    department_id: int
    description: Optional[str] = None

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    department_id: Optional[int] = None
    description: Optional[str] = None

class CourseResponse(CourseBase):
    id: int
    created_at: datetime
    department_name: Optional[str] = None

    class Config:
        from_attributes = True

# ----------------- Class Group Schemas -----------------
class ClassGroupBase(BaseModel):
    name: str
    batch_year: int
    section: str
    course_id: int
    department_id: int

class ClassGroupCreate(ClassGroupBase):
    pass

class ClassGroupUpdate(BaseModel):
    name: Optional[str] = None
    batch_year: Optional[int] = None
    section: Optional[str] = None
    course_id: Optional[int] = None
    department_id: Optional[int] = None

class ClassGroupResponse(ClassGroupBase):
    id: int
    created_at: datetime
    course_name: Optional[str] = None
    department_name: Optional[str] = None

    class Config:
        from_attributes = True

# ----------------- Student Schemas -----------------
class StudentBase(BaseModel):
    registration_id: str
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    department_id: int
    class_id: int
    enrollment_year: int
    biometric_consent: bool = False

class StudentCreate(StudentBase):
    password: Optional[str] = "Student@123"

class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None
    class_id: Optional[int] = None
    status: Optional[str] = None
    biometric_consent: Optional[bool] = None

class StudentResponse(BaseModel):
    id: int
    registration_id: str
    user_id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    department_id: int
    class_id: int
    enrollment_year: int
    profile_photo_url: Optional[str] = None
    status: str
    biometric_consent: bool
    consent_date: Optional[datetime] = None
    department_name: Optional[str] = None
    class_name: Optional[str] = None
    has_face_enrolled: bool = False
    created_at: datetime

    class Config:
        from_attributes = True

# ----------------- Faculty Schemas -----------------
class FacultyBase(BaseModel):
    employee_id: str
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    department_id: int
    designation: str

class FacultyCreate(FacultyBase):
    password: Optional[str] = "Faculty@123"

class FacultyUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None
    designation: Optional[str] = None

class FacultyResponse(FacultyBase):
    id: int
    user_id: int
    created_at: datetime
    department_name: Optional[str] = None

    class Config:
        from_attributes = True

# ----------------- Biometrics & Face Recognition -----------------
class FaceEnrollSample(BaseModel):
    image_base64: str # Base64 encoded JPEG or PNG
    pose_label: Optional[str] = "frontal"

class FaceEnrollRequest(BaseModel):
    student_id: int
    images: List[FaceEnrollSample] # Multi-angle samples (e.g. 3-5 images)
    biometric_consent: bool

class FaceEnrollResponse(BaseModel):
    success: bool
    student_id: int
    registration_id: str
    samples_enrolled: int
    average_quality: float
    message: str

class BoundingBox(BaseModel):
    x: int
    y: int
    width: int
    height: int

class DetectedFace(BaseModel):
    bbox: BoundingBox
    confidence: float
    is_aligned: bool
    quality_score: float
    sharpness_laplacian: float
    brightness: float

class FaceRecognitionFrameRequest(BaseModel):
    image_base64: str
    session_id: Optional[int] = None
    require_liveness: bool = True

class RecognitionMatch(BaseModel):
    student_id: int
    registration_id: str
    full_name: str
    similarity: float
    confidence_percentage: float
    is_match: bool
    bbox: BoundingBox
    liveness_score: float
    is_live: bool
    attendance_status: Optional[str] = None # 'marked_present', 'already_marked', 'late', etc.

class RecognitionFrameResponse(BaseModel):
    timestamp: datetime
    faces_detected: int
    matches: List[RecognitionMatch]
    unknown_faces: int
    processing_time_ms: float
    warning: Optional[str] = None

class LivenessCheckRequest(BaseModel):
    image_base64: str
    challenge_type: str = "passive_texture" # passive_texture, blink, head_turn

class LivenessCheckResponse(BaseModel):
    is_live: bool
    liveness_score: float
    laplacian_variance: float
    high_freq_ratio: float
    attack_type_detected: Optional[str] = None # 'print_photo', 'screen_replay', 'none'
    message: str

# ----------------- Attendance Session Schemas -----------------
class AttendanceSessionCreate(BaseModel):
    session_name: str
    course_id: int
    department_id: int
    class_id: int
    session_date: str # YYYY-MM-DD
    start_time: str # HH:MM:SS
    end_time: str # HH:MM:SS
    allowed_late_minutes: int = 15

class AttendanceSessionUpdate(BaseModel):
    session_name: Optional[str] = None
    status: Optional[str] = None # active, paused, completed, cancelled
    end_time: Optional[str] = None
    allowed_late_minutes: Optional[int] = None

class AttendanceSessionResponse(BaseModel):
    id: int
    session_name: str
    course_id: int
    department_id: int
    class_id: int
    faculty_id: int
    session_date: str
    start_time: str
    end_time: str
    allowed_late_minutes: int
    status: str
    course_name: Optional[str] = None
    department_name: Optional[str] = None
    class_name: Optional[str] = None
    faculty_name: Optional[str] = None
    total_enrolled_students: Optional[int] = 0
    present_count: Optional[int] = 0
    late_count: Optional[int] = 0
    absent_count: Optional[int] = 0
    created_at: datetime

    class Config:
        from_attributes = True

# ----------------- Attendance Records -----------------
class AttendanceMarkRequest(BaseModel):
    session_id: int
    student_id: int
    verification_score: float = 1.0
    liveness_score: float = 1.0
    marked_by: str = "face_recognition"
    notes: Optional[str] = None

class ManualAttendanceCorrectionRequest(BaseModel):
    attendance_record_id: int
    new_status: str # present, late, absent, excused
    reason: str

class ReviewAttendanceCorrectionRequest(BaseModel):
    status: str # approved, rejected

class AttendanceRecordResponse(BaseModel):
    id: int
    session_id: int
    student_id: int
    student_name: Optional[str] = None
    registration_id: Optional[str] = None
    status: str
    timestamp: datetime
    verification_score: float
    liveness_score: float
    marked_by: str
    is_manual_override: bool
    notes: Optional[str] = None
    session_name: Optional[str] = None
    course_name: Optional[str] = None

    class Config:
        from_attributes = True

# ----------------- Analytics & Reports -----------------
class DashboardStats(BaseModel):
    total_students: int
    total_faculty: int
    total_departments: int
    total_active_sessions: int
    today_present: int
    today_absent: int
    today_late: int
    average_attendance_percentage: float
    recognition_success_rate: float
    failed_verification_attempts: int

class TrendPoint(BaseModel):
    date: str
    present: int
    late: int
    absent: int
    percentage: float

class DepartmentAttendanceStat(BaseModel):
    department_id: int
    department_name: str
    department_code: str
    total_students: int
    attendance_percentage: float

class LowAttendanceAlert(BaseModel):
    student_id: int
    registration_id: str
    student_name: str
    department_name: str
    class_name: str
    attendance_percentage: float
    attended_sessions: int
    total_sessions: int
    status_tier: str # 'low' (<75%), 'critical' (<65%)

class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    ip_address: Optional[str] = None
    details: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

