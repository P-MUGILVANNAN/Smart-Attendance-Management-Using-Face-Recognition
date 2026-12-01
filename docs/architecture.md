# Smart Attendance Management System Architecture

## 1. Executive System Overview
The **Smart Attendance Management System Using Face Recognition with Anti-Spoofing and Intelligent Attendance Analytics** replaces antiquated manual roll-calls with an automated, contactless, biometrically secure system.

### Key Architectural Pillars:
1. **Presentation Attack Detection (PAD)**: Multi-spectral frequency and chrominance liveness verification preventing printed photo and digital screen spoofing.
2. **Deep Face Biometrics**: 512-dimensional normalized hypersphere embeddings using ArcFace/ResNet representations with cosine similarity identity matching.
3. **Zero Duplicate Attendance Guarantee**: Database-level unique constraints `UNIQUE(session_id, student_id)` combined with active session validation.
4. **Data Privacy Compliance**: All face embeddings are encrypted using AES-256 (Fernet) at rest; user biometric consent is tracked with one-click GDPR/DPDP consent withdrawal and template deletion.
5. **Intelligent Attendance Analytics**: Real-time KPI dashboards, automated early warnings for students with $<75\%$ attendance, and multi-format report exports (PDF, Excel, CSV).

---

## 2. System Architecture Diagram

```mermaid
flowchart TD
    subgraph ClientLayer ["Client Presentation Layer (React + Vite + Tailwind CSS)"]
        UI["Web Dashboard UI"]
        Cam["Webcam Stream (HTML5 Canvas)"]
        Charts["Recharts Visualizations"]
    end

    subgraph APILayer ["FastAPI Gateway & Security Layer"]
        CORS["CORS & Rate Limiting"]
        JWT["OAuth2 / JWT Authentication"]
        RBAC["Role-Based Access Control"]
        WS["WebSocket Live Stream"]
    end

    subgraph CoreAIEngine ["Computer Vision & Biometrics Pipeline"]
        FD["Face Detector & Landmark Aligner"]
        PAD["Multi-Spectral Anti-Spoofing (PAD)"]
        Embedder["ArcFace 512-D Feature Embedder"]
        Matcher["Cosine Similarity Matcher (Threshold: 0.62)"]
    end

    subgraph BusinessLogic ["Core Business Logic"]
        AttEngine["Attendance Engine & Duplicate Prevention"]
        Analytics["Analytics & Early Warning Service"]
        ReportGen["ReportLab PDF & OpenPyXL Excel Generator"]
    end

    subgraph DataStorage ["Persistence Layer"]
        DB[("PostgreSQL / SQLite ORM")]
        BioVault[("Encrypted Biometric Vault")]
        AuditStore[("Immutable Security Audit Logs")]
    end

    Cam -->|Base64 JPEG Frame| APILayer
    UI -->|REST API Requests| APILayer
    APILayer --> FD
    FD --> PAD
    PAD -->|Liveness Score >= 0.65| Embedder
    Embedder --> Matcher
    BioVault -.->|Decrypt Templates in Memory| Matcher
    Matcher -->|Identity Verified| AttEngine
    AttEngine -->|Enforce UNIQUE Constraint| DB
    AttEngine --> WS
    WS -->|Real-time Attendance Pill| UI
    AttEngine --> AuditStore
    DB --> Analytics
    Analytics --> Charts
    DB --> ReportGen
```

---

## 3. Real-Time Recognition & Verification Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Proctor as Faculty / Proctor
    participant Web as Browser UI (React)
    participant API as FastAPI Backend
    participant Vision as Face Recognition Pipeline
    participant Liveness as Anti-Spoofing Engine
    participant DB as Database (SQLAlchemy)

    Proctor->>Web: Launch Attendance Session (CS801)
    Web->>API: POST /api/v1/attendance/sessions/{id}/start
    API->>DB: Set session status = 'active'
    API-->>Web: Session Active Confirmation

    loop Every 700ms Frame
        Web->>API: POST /api/v1/recognition/verify-frame (Base64 JPEG)
        API->>Vision: Detect Faces & Align to 112x112
        API->>Liveness: Evaluate Surface Texture & 2D FFT Frequency Ratio
        alt Liveness Fails (Printed photo / Screen replay)
            Liveness-->>API: is_live = False, Spoof Attack Flagged
            API->>DB: Log Liveness Failure (outcome: 'rejected_liveness')
            API-->>Web: Return Bounding Box with 'SPOOF REJECTED'
        else Genuine Human Presentation
            Liveness-->>API: is_live = True (Score >= 0.65)
            API->>Vision: Extract 512-D ArcFace Embedding
            API->>DB: Fetch & Decrypt Registered Face Templates
            Vision->>Vision: Compute Cosine Similarity against Candidates
            alt Similarity >= 0.62
                Vision-->>API: Match Found (Student ID, Confidence %)
                API->>DB: Attempt INSERT into attendance_records
                alt Record Exists (Duplicate)
                    DB-->>API: Unique Constraint Hit (Duplicate Suppressed)
                    API-->>Web: Return 'ALREADY MARKED'
                else First Mark of Session
                    DB-->>API: Attendance Inserted (status: 'present' or 'late')
                    API->>DB: Dispatch In-App Notification to Student
                    API-->>Web: Return 'MARKED PRESENT' + Student Metadata
                end
            else Similarity < 0.62
                Vision-->>API: Unrecognized Face
                API->>DB: Log Unknown Face Event
                API-->>Web: Return 'UNKNOWN FACE'
            end
        end
    end
```

---

## 4. Role-Based Access Control (RBAC) Matrix

| Resource / Action | Super Admin | Faculty / Proctor | Student / Employee |
| :--- | :---: | :---: | :---: |
| **Manage Users & Departments** | Full Access | Read-Only | Denied |
| **Create & Supervise Attendance Sessions** | Full Access | Full Access | Denied |
| **Biometric Face Enrollment** | Full Access | Full Access | Denied |
| **Live Facial Recognition Terminal** | Full Access | Full Access | Denied |
| **Manual Attendance Correction Approval** | Full Access | Full Access | Denied |
| **Dispute / Request Attendance Correction** | Full Access | Full Access | Self Records Only |
| **Download PDF & Excel Reports** | Full Access | Full Access | Denied |
| **View Audit Logs & System Settings** | Full Access | Denied | Denied |
| **View Personal Attendance Percentage** | Full Access | Full Access | Self Profile Only |

