# Smart Attendance Management System Using Face Recognition with Anti-Spoofing and Intelligent Attendance Analytics

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.14-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2-blue.svg)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.2-blue.svg)](https://www.typescriptlang.org)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-3.4-38bdf8.svg)](https://tailwindcss.com)
[![OpenCV](https://img.shields.io/badge/OpenCV-5.0+-red.svg)](https://opencv.org)
[![License](https://img.shields.io/badge/License-Academic%20Research-purple.svg)]()

A complete, production-grade, web-based Smart Attendance Management System that automates student and employee attendance using deep facial biometrics, Presentation Attack Detection (anti-spoofing), strict duplicate attendance prevention, and intelligent institutional analytics.

---

## 🌟 Key Features

- **Real-Time Facial Recognition**: Sub-50ms inference utilizing 512-dimensional ArcFace/ResNet L2-normalized embeddings and cosine similarity identity matching.
- **Presentation Attack Detection (PAD)**: Multi-spectral anti-spoofing combining Laplacian surface texture micro-variance, 2D Fourier spectrum high-frequency ratio, and YCrCb chrominance dispersion to detect printed photos and digital screen replays.
- **Strict Duplicate Attendance Prevention**: Guaranteed by both an application-level suppression pipeline and an underlying database constraint: `UNIQUE(session_id, student_id)`.
- **Privacy-Preserving Biometrics**: Face templates are encrypted at rest with Fernet AES-256; explicit biometric consent tracking with one-click GDPR/DPDP consent withdrawal and template deletion.
- **Role-Based Access Control (RBAC)**:
  - **Super Admin**: System configuration, institution departments, global audit logs, early warning monitoring.
  - **Faculty / Proctor**: Class & course management, live attendance session controls, manual corrections with audit reasoning, report generation.
  - **Student / Employee**: Personal attendance records, percentage tracking, monthly logs, and correction dispute submission.
- **Intelligent Attendance Analytics**:
  - Live KPI statistics (Present, Late, Absent, Average Attendance Rate, Recognition Accuracy).
  - Daily & weekly attendance area charts (Recharts).
  - Departmental percentage comparison bar charts.
  - Automated early warnings identifying students falling below $75\%$ or $65\%$ attendance.
- **Automated Multi-Format Reporting**:
  - Publication-ready PDF attendance reports via ReportLab.
  - Formatted Microsoft Excel spreadsheets with status highlighting via OpenPyXL.
  - Standard CSV exports.

---

## 🏗️ System Architecture

```
smart-attendance-system/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/    # REST API endpoints (auth, students, faces, recognition, attendance, analytics, reports)
│   │   ├── core/                # Config, database engine, security (Argon2/Bcrypt & Fernet encryption)
│   │   ├── models/              # SQLAlchemy ORM models (17 normalized tables)
│   │   ├── schemas/             # Pydantic validation schemas
│   │   ├── face_recognition/   # Detector, 512-D ArcFace embedder, matcher, anti-spoofing
│   │   ├── attendance/          # Session management & duplicate prevention engine
│   │   ├── analytics/           # Early warning heuristics & institutional aggregation
│   │   ├── reports/             # PDF (ReportLab) & Excel (OpenPyXL) generators
│   │   └── main.py              # FastAPI application & WebSocket server
│   ├── tests/                   # Automated unit & integration tests
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/          # WebcamFeed, StatsCard, AttendanceChart, StatusBadge
│   │   ├── contexts/            # AuthContext (JWT state & roles)
│   │   ├── layouts/             # DashboardLayout with responsive sidebar & navbar
│   │   ├── pages/               # Login, Live Recognition, Enrollment, Student Directory, Sessions, Reports, Audit Logs
│   │   └── services/            # Axios API client
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.ts
├── ml_models/
│   ├── face_detection/          # Face detector models
│   ├── face_recognition/        # ArcFace ONNX weights & feature extractors
│   ├── anti_spoofing/           # Liveness verification benchmarks
│   └── evaluation/              # IEEE ROC, FAR, FRR, EER evaluation scripts
├── database/
│   ├── schema.sql               # PostgreSQL DDL schema with indexes & constraints
│   └── seed.py                  # Initial seed script (roles, admins, faculty, 10 students, encrypted biometrics, sessions)
├── docs/                        # Architecture, API docs, ER design, IEEE research methodology, testing report
├── docker-compose.yml           # Multi-container orchestration (FastAPI + React + PostgreSQL)
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.11, 3.12, 3.14)
- Node.js 18+ and npm
- (Optional) PostgreSQL 15+ (SQLite is supported out-of-the-box for local testing)

### 2. Backend Setup

```bash
# Navigate to project root
cd "d:/PROJECTS/Smart Attendance Management Using Face Recognition"

# (Optional) Create virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install backend dependencies
pip install -r backend/requirements.txt

# Run initial database migrations and seeding
python database/seed.py
```

### 3. Start Backend Server
```bash
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- Interactive Swagger API Documentation: [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)
- Health Check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 4. Frontend Setup & Launch
```bash
# In a new terminal
cd frontend
npm install
npm run dev
```
Open your browser at: [http://localhost:5173](http://localhost:5173)

---

## 🔑 Pre-Seeded Demonstration Accounts

| Role | Email Address | Password | Permissions |
| :--- | :--- | :--- | :--- |
| **Super Admin** | `superadmin@smartattendance.edu` | `AdminPassword@123` | Institutional management, audit logs, global settings |
| **Faculty Proctor** | `faculty@smartattendance.edu` | `FacultyPassword@123` | Live recognition, sessions, enrollment, reports |
| **Student** | `alex.johnson@smartattendance.edu` | `StudentPassword@123` | Attendance history, personal rate, dispute requests |

*(Quick-login buttons are also available directly on the login screen for one-click testing!)*

---

## 🧪 Running Automated Tests & ML Benchmarks

### Backend Unit & Integration Tests:
```bash
python -m pytest backend/tests/ -v
```

### IEEE Biometric Evaluation (FAR, FRR, EER, ROC):
```bash
python ml_models/evaluation/evaluate_recognition.py
```

### Presentation Attack Detection (ISO/IEC 30107-3):
```bash
python ml_models/evaluation/evaluate_anti_spoofing.py
```

### Environmental Sensitivity Benchmark (Illumination, Pose, Occlusion):
```bash
python ml_models/evaluation/evaluate_environmental_robustness.py
```

---

## 🐳 Docker Deployment

To spin up the entire production stack (PostgreSQL + FastAPI Backend + React Nginx Frontend):
```bash
docker-compose up --build -d
```
Access the application at:
- Frontend: `http://localhost`
- Backend API: `http://localhost:8000/api/v1/docs`

---

## 📜 Compliance & Privacy Note
This system adheres to international biometric standards (ISO/IEC 30107-3 for presentation attack detection) and data privacy frameworks (GDPR Article 17 Right to Erasure & DPDP guidelines). Raw biometric templates are never exposed publicly and can be permanently revoked at any time by the user or institutional administrator.

