from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    auth, departments, courses, classes, students, faculty,
    faces, recognition, attendance, analytics, reports, notifications
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(departments.router, prefix="/departments", tags=["Departments"])
api_router.include_router(courses.router, prefix="/courses", tags=["Courses"])
api_router.include_router(classes.router, prefix="/classes", tags=["Classes"])
api_router.include_router(students.router, prefix="/students", tags=["Students"])
api_router.include_router(faculty.router, prefix="/faculty", tags=["Faculty"])
api_router.include_router(faces.router, prefix="/faces", tags=["Face Enrollment & Biometrics"])
api_router.include_router(recognition.router, prefix="/recognition", tags=["Real-Time Recognition & Anti-Spoofing"])
api_router.include_router(attendance.router, prefix="/attendance", tags=["Attendance Management"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Intelligent Analytics"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(notifications.router, tags=["Notifications & Audit"])

