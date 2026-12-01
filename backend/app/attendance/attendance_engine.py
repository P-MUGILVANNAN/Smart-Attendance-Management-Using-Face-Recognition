from datetime import datetime, time, timedelta
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.models import (
    AttendanceSession, AttendanceRecord, Student, RecognitionLog, Notification, AuditLog
)

class AttendanceEngine:
    @staticmethod
    def calculate_status(session: AttendanceSession, mark_time: datetime) -> str:
        """Calculate whether arrival is 'present' or 'late' based on session start and tolerance."""
        try:
            # Parse session start time HH:MM:SS
            start_parts = [int(p) for p in session.start_time.split(":")]
            session_start_dt = datetime.strptime(session.session_date, "%Y-%m-%d").replace(
                hour=start_parts[0], minute=start_parts[1], second=start_parts[2] if len(start_parts) > 2 else 0
            )
            late_cutoff = session_start_dt + timedelta(minutes=session.allowed_late_minutes)

            if mark_time > late_cutoff:
                return "late"
            return "present"
        except Exception:
            return "present"

    def mark_attendance(
        self,
        db: Session,
        session_id: int,
        student_id: int,
        verification_score: float,
        liveness_score: float,
        marked_by: str = "face_recognition",
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Record attendance with strict duplicate checks, session validation,
        and late-arrival computation.
        """
        # 1. Validate session existence and active status
        session = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
        if not session:
            return {
                "success": False,
                "status": "session_not_found",
                "message": f"Attendance session #{session_id} not found."
            }

        if session.status != "active":
            return {
                "success": False,
                "status": "session_inactive",
                "message": f"Session '{session.session_name}' is currently {session.status}. Attendance marking is disallowed."
            }

        # 2. Validate student enrollment
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            return {
                "success": False,
                "status": "student_not_found",
                "message": f"Student #{student_id} not found."
            }

        if student.status != "active":
            return {
                "success": False,
                "status": "student_inactive",
                "message": f"Student {student.full_name} is inactive/suspended."
            }

        # 3. Check duplicate attendance
        existing_record = db.query(AttendanceRecord).filter(
            AttendanceRecord.session_id == session_id,
            AttendanceRecord.student_id == student_id
        ).first()

        if existing_record:
            return {
                "success": True,
                "is_duplicate": True,
                "status": existing_record.status,
                "student_name": student.full_name,
                "registration_id": student.registration_id,
                "marked_at": existing_record.timestamp.isoformat(),
                "message": f"Attendance already recorded for {student.full_name} ({existing_record.status.upper()})."
            }

        # 4. Compute status: present vs late
        now = datetime.utcnow()
        status_assigned = self.calculate_status(session, now)

        try:
            new_record = AttendanceRecord(
                session_id=session_id,
                student_id=student_id,
                status=status_assigned,
                timestamp=now,
                verification_score=verification_score,
                liveness_score=liveness_score,
                marked_by=marked_by,
                is_manual_override=(marked_by != "face_recognition"),
                notes=notes
            )
            db.add(new_record)

            # Send in-app notification to student
            notification_msg = (
                f"Your attendance for session '{session.session_name}' has been marked as {status_assigned.upper()}."
            )
            student_notification = Notification(
                user_id=student.user_id,
                title="Attendance Marked",
                message=notification_msg,
                type="success" if status_assigned == "present" else "warning"
            )
            db.add(student_notification)

            db.commit()
            db.refresh(new_record)

            return {
                "success": True,
                "is_duplicate": False,
                "record_id": new_record.id,
                "status": status_assigned,
                "student_name": student.full_name,
                "registration_id": student.registration_id,
                "marked_at": new_record.timestamp.isoformat(),
                "message": f"Successfully marked {status_assigned.upper()} for {student.full_name}."
            }
        except IntegrityError:
            db.rollback()
            # Double safety against race conditions caught by database unique constraint
            record = db.query(AttendanceRecord).filter(
                AttendanceRecord.session_id == session_id,
                AttendanceRecord.student_id == student_id
            ).first()
            return {
                "success": True,
                "is_duplicate": True,
                "status": record.status if record else "present",
                "student_name": student.full_name,
                "registration_id": student.registration_id,
                "message": f"Attendance duplicate prevented: already recorded."
            }
        except Exception as e:
            db.rollback()
            return {
                "success": False,
                "status": "error",
                "message": f"Database error during attendance recording: {str(e)}"
            }

attendance_engine = AttendanceEngine()

