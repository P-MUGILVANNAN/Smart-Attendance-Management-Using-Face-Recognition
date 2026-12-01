import io
import csv
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.models import AttendanceSession, AttendanceRecord, Student
from backend.app.reports.report_generator import report_generator
from backend.app.api.deps import require_faculty_or_admin

router = APIRouter()

def _gather_session_report_data(session_id: Optional[int], db: Session):
    sess = None
    if session_id and session_id > 0:
        sess = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
    if not sess:
        sess = db.query(AttendanceSession).order_by(AttendanceSession.id.desc()).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Attendance session not found")

    records = db.query(AttendanceRecord).filter(AttendanceRecord.session_id == sess.id).all()
    record_items = []
    for r in records:
        record_items.append({
            "registration_id": r.student.registration_id if r.student else "N/A",
            "student_name": r.student.full_name if r.student else "Unknown",
            "status": r.status,
            "verification_score": r.verification_score,
            "timestamp": r.timestamp.strftime("%H:%M:%S") if r.timestamp else "-"
        })

    session_info = {
        "date": sess.session_date,
        "course": sess.course.name if sess.course else "General",
        "department": sess.department.name if sess.department else "All",
        "faculty": sess.faculty.full_name if sess.faculty else "Proctor"
    }
    return sess, session_info, record_items

@router.get("/export/pdf")
def export_pdf_report(session_id: Optional[int] = None, db: Session = Depends(get_db), current_user = Depends(require_faculty_or_admin)):
    sess, session_info, records = _gather_session_report_data(session_id, db)
    title = f"Attendance Report: {sess.session_name}"
    pdf_bytes = report_generator.generate_attendance_pdf(title, session_info, records)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=attendance_session_{sess.id}.pdf"}
    )

@router.get("/export/excel")
def export_excel_report(session_id: Optional[int] = None, db: Session = Depends(get_db), current_user = Depends(require_faculty_or_admin)):
    sess, session_info, records = _gather_session_report_data(session_id, db)
    title = f"Session Attendance: {sess.session_name}"
    excel_bytes = report_generator.generate_attendance_excel(title, session_info, records)

    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=attendance_session_{sess.id}.xlsx"}
    )

@router.get("/export/csv")
def export_csv_report(session_id: Optional[int] = None, db: Session = Depends(get_db), current_user = Depends(require_faculty_or_admin)):
    sess, session_info, records = _gather_session_report_data(session_id, db)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["registration_id", "student_name", "status", "verification_score", "timestamp"])
    for r in records:
        writer.writerow([
            r["registration_id"],
            r["student_name"],
            r["status"],
            f"{round(r['verification_score'] * 100, 1)}%",
            r["timestamp"]
        ])

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=attendance_session_{sess.id}.csv"}
    )

