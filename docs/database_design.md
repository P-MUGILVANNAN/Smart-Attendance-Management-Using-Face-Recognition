# Database Design & Relational Schema

## 1. Overview
The database layer is architected on PostgreSQL (with dual SQLite compatibility for zero-friction local development) via SQLAlchemy 2.0 ORM. It comprises 17 normalized relational tables enforcing referential integrity, cascading rules, and a strict database-level unique constraint to eliminate duplicate attendance.

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : "assigned to"
    USERS ||--o| STUDENTS : "profile"
    USERS ||--o| FACULTY : "profile"
    USERS ||--o{ NOTIFICATIONS : "receives"
    USERS ||--o{ AUDIT_LOGS : "triggers"
    DEPARTMENTS ||--o{ COURSES : "offers"
    DEPARTMENTS ||--o{ CLASSES : "manages"
    DEPARTMENTS ||--o{ STUDENTS : "belongs to"
    DEPARTMENTS ||--o{ FACULTY : "staffs"
    COURSES ||--o{ CLASSES : "curriculum for"
    CLASSES ||--o{ STUDENTS : "enrolled in"
    STUDENTS ||--o| FACE_PROFILES : "owns"
    FACE_PROFILES ||--o{ FACE_TEMPLATES : "contains"
    FACULTY ||--o{ ATTENDANCE_SESSIONS : "proctors"
    COURSES ||--o{ ATTENDANCE_SESSIONS : "session of"
    CLASSES ||--o{ ATTENDANCE_SESSIONS : "conducted for"
    ATTENDANCE_SESSIONS ||--o{ ATTENDANCE_RECORDS : "records"
    STUDENTS ||--o{ ATTENDANCE_RECORDS : "marked for"
    ATTENDANCE_RECORDS ||--o{ ATTENDANCE_CORRECTIONS : "disputed by"

    ROLES {
        int id PK
        string name UK
        string description
    }

    USERS {
        int id PK
        string email UK
        string hashed_password
        string full_name
        int role_id FK
        boolean is_active
        datetime last_login_at
    }

    STUDENTS {
        int id PK
        string registration_id UK
        int user_id FK,UK
        int department_id FK
        int class_id FK
        string full_name
        string email UK
        boolean biometric_consent
        datetime consent_date
    }

    FACE_PROFILES {
        int id PK
        int student_id FK,UK
        int total_samples
        float quality_score
        boolean is_active
        datetime enrolled_at
    }

    FACE_TEMPLATES {
        int id PK
        int face_profile_id FK
        int student_id FK
        text embedding_encrypted
        string model_version
        string pose_label
        float quality_metric
    }

    ATTENDANCE_SESSIONS {
        int id PK
        string session_name
        int course_id FK
        int department_id FK
        int class_id FK
        int faculty_id FK
        string session_date
        string start_time
        string end_time
        int allowed_late_minutes
        string status
    }

    ATTENDANCE_RECORDS {
        int id PK
        int session_id FK
        int student_id FK
        string status
        datetime timestamp
        float verification_score
        float liveness_score
        string marked_by
        boolean is_manual_override
    }
```

---

## 3. Duplicate Attendance Prevention Mechanism
In high-throughput academic environments, duplicate attendance marking is prevented at both the application level and the database engine level:

1. **Database Constraint:**
   `CONSTRAINT uq_session_student_attendance UNIQUE (session_id, student_id)`
   Ensures that no concurrent thread or race condition can insert more than one attendance record for a student in a specific session.
2. **Composite Index:**
   `CREATE INDEX idx_att_session_student ON attendance_records (session_id, student_id);`
   Provides sub-millisecond query lookups during real-time video verification.
3. **Application Duplicate Suppression:**
   When a student is recognized a second time within an ongoing session, the API detects the existing record and returns `duplicate_attempt = true` with status `ALREADY MARKED`, without triggering duplicate notifications or database writes.

