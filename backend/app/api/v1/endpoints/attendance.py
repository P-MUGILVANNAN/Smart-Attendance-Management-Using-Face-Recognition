from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.models import (
    AttendanceSession, AttendanceRecord, Student, Course, Department, ClassGroup,
    Faculty, User, AttendanceCorrection
)
from backend.app.schemas.schemas import (
    AttendanceSessionCreate, AttendanceSessionUpdate, AttendanceSessionResponse,
    AttendanceMarkRequest, AttendanceRecordResponse, ManualAttendanceCorrectionRequest,
    ReviewAttendanceCorrectionRequest
)
from backend.app.attendance.attendance_engine import attendance_engine
from backend.app.api.deps import require_faculty_or_admin, require_any_authenticated, log_audit

router = APIRouter()

def _format_session_response(s: AttendanceSession, db: Session) -> AttendanceSessionResponse:
    res = AttendanceSessionResponse.model_validate(s)
    res.course_name = s.course.name if s.course else None
    res.department_name = s.department.name if s.department else None
    res.class_name = s.class_group.name if s.class_group else None
    res.faculty_name = s.faculty.full_name if s.faculty else None

    # Aggregate counts
    enrolled_count = db.query(Student).filter(
        Student.class_id == s.class_id, Student.status == "active"
    ).count()
    res.total_enrolled_students = enrolled_count

    records = db.query(AttendanceRecord).filter(AttendanceRecord.session_id == s.id).all()
    res.present_count = sum(1 for r in records if r.status == "present")
    res.late_count = sum(1 for r in records if r.status == "late")
    res.absent_count = max(0, enrolled_count - (res.present_count + res.late_count))
    return res

@router.get("/sessions", response_model=List[AttendanceSessionResponse])
def get_sessions(
    department_id: Optional[int] = None,
    course_id: Optional[int] = None,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_authenticated)
):
    query = db.query(AttendanceSession)
    if department_id:
        query = query.filter(AttendanceSession.department_id == department_id)
    if course_id:
        query = query.filter(AttendanceSession.course_id == course_id)
    if status_filter:
        query = query.filter(AttendanceSession.status == status_filter)

    sessions = query.order_by(AttendanceSession.created_at.desc()).all()
    return [_format_session_response(s, db) for s in sessions]

@router.post("/sessions", response_model=AttendanceSessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    sess_in: AttendanceSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    faculty = db.query(Faculty).filter(Faculty.user_id == current_user.id).first()
    faculty_id = faculty.id if faculty else 1

    session = AttendanceSession(
        session_name=sess_in.session_name,
        course_id=sess_in.course_id,
        department_id=sess_in.department_id,
        class_id=sess_in.class_id,
        faculty_id=faculty_id,
        session_date=sess_in.session_date,
        start_time=sess_in.start_time,
        end_time=sess_in.end_time,
        allowed_late_minutes=sess_in.allowed_late_minutes,
        status="active"
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    log_audit(
        db, action="CREATE_SESSION", user_id=current_user.id,
        entity_type="AttendanceSession", entity_id=str(session.id),
        details=f"Created attendance session '{session.session_name}'"
    )

    return _format_session_response(session, db)

@router.post("/sessions/{id}/start")
def start_session(id: int, db: Session = Depends(get_db), current_user: User = Depends(require_faculty_or_admin)):
    sess = db.query(AttendanceSession).filter(AttendanceSession.id == id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    sess.status = "active"
    db.commit()
    return {"message": "Session started", "status": "active"}

@router.post("/sessions/{id}/pause")
def pause_session(id: int, db: Session = Depends(get_db), current_user: User = Depends(require_faculty_or_admin)):
    sess = db.query(AttendanceSession).filter(AttendanceSession.id == id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    sess.status = "paused"
    db.commit()
    return {"message": "Session paused", "status": "paused"}

@router.post("/sessions/{id}/stop")
def stop_session(id: int, db: Session = Depends(get_db), current_user: User = Depends(require_faculty_or_admin)):
    sess = db.query(AttendanceSession).filter(AttendanceSession.id == id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    sess.status = "completed"
    db.commit()
    return {"message": "Session completed", "status": "completed"}

@router.post("/mark")
def mark_attendance_endpoint(
    req: AttendanceMarkRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    result = attendance_engine.mark_attendance(
        db=db,
        session_id=req.session_id,
        student_id=req.student_id,
        verification_score=req.verification_score,
        liveness_score=req.liveness_score,
        marked_by=req.marked_by,
        notes=req.notes
    )
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message"))
    return result

@router.get("/records", response_model=List[AttendanceRecordResponse])
def get_attendance_records(
    session_id: Optional[int] = None,
    student_id: Optional[int] = None,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_authenticated)
):
    query = db.query(AttendanceRecord)
    if session_id:
        query = query.filter(AttendanceRecord.session_id == session_id)
    if student_id:
        query = query.filter(AttendanceRecord.student_id == student_id)
    if status_filter:
        query = query.filter(AttendanceRecord.status == status_filter)

    records = query.order_by(AttendanceRecord.timestamp.desc()).limit(200).all()
    results = []
    for r in records:
        res = AttendanceRecordResponse.model_validate(r)
        res.student_name = r.student.full_name if r.student else None
        res.registration_id = r.student.registration_id if r.student else None
        res.session_name = r.session.session_name if r.session else None
        res.course_name = r.session.course.name if r.session and r.session.course else None
        results.append(res)
    return results

@router.get("/student/{student_id}", response_model=List[AttendanceRecordResponse])
def get_student_records(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_authenticated)
):
    # Verify permission if student role
    if current_user.role.name == "student":
        student = db.query(Student).filter(Student.user_id == current_user.id).first()
        if not student or student.id != student_id:
            raise HTTPException(status_code=403, detail="Forbidden")

    records = db.query(AttendanceRecord).filter(
        AttendanceRecord.student_id == student_id
    ).order_by(AttendanceRecord.timestamp.desc()).all()

    results = []
    for r in records:
        res = AttendanceRecordResponse.model_validate(r)
        res.student_name = r.student.full_name if r.student else None
        res.registration_id = r.student.registration_id if r.student else None
        res.session_name = r.session.session_name if r.session else None
        res.course_name = r.session.course.name if r.session and r.session.course else None
        results.append(res)
    return results

@router.post("/corrections")
def request_correction(
    req: ManualAttendanceCorrectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_authenticated)
):
    record = db.query(AttendanceRecord).filter(AttendanceRecord.id == req.attendance_record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    corr = AttendanceCorrection(
        attendance_record_id=record.id,
        requested_by_user_id=current_user.id,
        previous_status=record.status,
        new_status=req.new_status,
        reason=req.reason,
        status="pending"
    )
    db.add(corr)
    db.commit()
    db.refresh(corr)
    return {"message": "Attendance correction request submitted for administrative review", "id": corr.id}

@router.put("/corrections/{id}/review")
def review_correction(
    id: int,
    req: ReviewAttendanceCorrectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    corr = db.query(AttendanceCorrection).filter(AttendanceCorrection.id == id).first()
    if not corr:
        raise HTTPException(status_code=404, detail="Correction request not found")

    corr.reviewed_by_user_id = current_user.id
    corr.status = req.status
    corr.updated_at = datetime.utcnow()

    if req.status == "approved":
        record = corr.attendance_record
        record.status = corr.new_status
        record.is_manual_override = True
        record.notes = f"Corrected via review: {corr.reason}"
        log_audit(
            db, action="ATTENDANCE_CORRECTION_APPROVED", user_id=current_user.id,
            entity_type="AttendanceRecord", entity_id=str(record.id),
            details=f"Status changed from {corr.previous_status} to {corr.new_status}"
        )

    db.commit()
    return {"message": f"Correction request {req.status}", "status": req.status}

