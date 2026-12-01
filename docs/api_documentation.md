# REST API Documentation & Endpoints

All API endpoints are served under the prefix `/api/v1` and return JSON responses. Protected routes require standard HTTP Authorization headers:
`Authorization: Bearer <JWT_ACCESS_TOKEN>`

---

## 1. Authentication Endpoints

### `POST /api/v1/auth/login`
Authenticates a user and generates OAuth2 JWT access and refresh tokens.
- **Request Body:**
  ```json
  {
    "email": "superadmin@smartattendance.edu",
    "password": "AdminPassword@123"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6...",
    "token_type": "bearer",
    "role": "super_admin",
    "user_id": 1,
    "full_name": "Super Administrator",
    "email": "superadmin@smartattendance.edu"
  }
  ```

### `POST /api/v1/auth/logout`
Terminates the current user session and records an audit log.

### `GET /api/v1/auth/me`
Retrieves current authenticated profile and assigned privileges.

---

## 2. Student Management Endpoints

### `GET /api/v1/students`
Query enrolled students with optional filtering and pagination.
- **Query Parameters:** `department_id` (int), `class_id` (int), `search` (str), `skip` (int), `limit` (int).

### `POST /api/v1/students`
Registers a new student, generates their user credentials, and links their academic profile.
- **Request Body:**
  ```json
  {
    "registration_id": "REG2024045",
    "full_name": "Marcus Aurelius",
    "email": "marcus.aurelius@smartattendance.edu",
    "phone": "+1-555-0199",
    "department_id": 1,
    "class_id": 1,
    "enrollment_year": 2024,
    "biometric_consent": true
  }
  ```

### `POST /api/v1/students/import-csv`
Bulk imports students from a CSV file.

### `GET /api/v1/students/export-csv`
Exports student directory as downloadable CSV.

---

## 3. Biometric Face Enrollment & Verification

### `POST /api/v1/faces/enroll`
Registers multi-angle face images, checks illumination and sharpness quality, computes 512-D ArcFace vectors, encrypts templates, and updates student biometric profile.
- **Request Body:**
  ```json
  {
    "student_id": 1,
    "images": [
      { "image_base64": "data:image/jpeg;base64,...", "pose_label": "frontal" },
      { "image_base64": "data:image/jpeg;base64,...", "pose_label": "slight_left" },
      { "image_base64": "data:image/jpeg;base64,...", "pose_label": "slight_right" }
    ],
    "biometric_consent": true
  }
  ```

### `DELETE /api/v1/faces/{student_id}`
GDPR/DPDP Biometric Consent Revocation & Template Purge. Permanently deletes stored templates and biometric profiles.

---

## 4. Real-Time Recognition & Anti-Spoofing

### `POST /api/v1/recognition/verify-frame`
Processes a live video camera frame, runs Presentation Attack Detection (PAD), extracts ArcFace vectors, matches against enrolled templates, and records attendance if a session is active.
- **Request Body:**
  ```json
  {
    "image_base64": "data:image/jpeg;base64,...",
    "session_id": 1,
    "require_liveness": true
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "timestamp": "2026-11-12T09:45:00.123Z",
    "faces_detected": 1,
    "matches": [
      {
        "student_id": 1,
        "registration_id": "REG2024001",
        "full_name": "Alex Johnson",
        "similarity": 0.892,
        "confidence_percentage": 98.4,
        "is_match": true,
        "bbox": { "x": 140, "y": 80, "width": 180, "height": 220 },
        "liveness_score": 0.94,
        "is_live": true,
        "attendance_status": "present"
      }
    ],
    "unknown_faces": 0,
    "processing_time_ms": 34.2,
    "warning": null
  }
  ```

---

## 5. Attendance Session Management

- `POST /api/v1/attendance/sessions`: Create new attendance session.
- `GET /api/v1/attendance/sessions`: Query scheduled, active, and completed sessions.
- `POST /api/v1/attendance/sessions/{id}/start`: Activate session for live attendance.
- `POST /api/v1/attendance/sessions/{id}/pause`: Pause session.
- `POST /api/v1/attendance/sessions/{id}/stop`: Complete session.
- `POST /api/v1/attendance/mark`: Mark attendance record manually or automatically.
- `POST /api/v1/attendance/corrections`: Request attendance status dispute.

---

## 6. Intelligent Analytics & Reports

- `GET /api/v1/analytics/dashboard`: Aggregate KPI metrics.
- `GET /api/v1/analytics/daily`: Daily attendance trends.
- `GET /api/v1/analytics/departments`: Departmental percentage comparison.
- `GET /api/v1/analytics/low-attendance`: Early warning list ($< 75\%$).
- `GET /api/v1/reports/export/pdf`: Download ReportLab PDF document.
- `GET /api/v1/reports/export/excel`: Download OpenPyXL Excel spreadsheet.
- `GET /api/v1/reports/export/csv`: Download CSV export.

