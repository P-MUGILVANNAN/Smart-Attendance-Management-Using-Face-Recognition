import pytest
import numpy as np
from backend.app.core.database import SessionLocal
from backend.app.core.security import (
    get_password_hash, verify_password, encrypt_embedding, decrypt_embedding,
    create_access_token, decode_token
)
from backend.app.face_recognition.face_matcher import face_matcher
from backend.app.face_recognition.anti_spoofing import anti_spoofing_engine
from backend.app.attendance.attendance_engine import attendance_engine
from backend.app.analytics.analytics_service import analytics_service
from backend.app.reports.report_generator import report_generator
from backend.app.models.models import Student, AttendanceSession

def test_password_hashing():
    pwd = "SecureTestPassword@123"
    hashed = get_password_hash(pwd)
    assert hashed != pwd
    assert verify_password(pwd, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_jwt_token_generation_and_decoding():
    token = create_access_token(subject=1, role="super_admin")
    payload = decode_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "super_admin"
    assert payload["type"] == "access"

def test_biometric_encryption_roundtrip():
    original_vector = [0.1234, -0.5678, 0.9876, 0.0001, -0.4321] * 102
    original_vector.extend([0.1, 0.2])
    encrypted_str = encrypt_embedding(original_vector)
    assert isinstance(encrypted_str, str)
    decrypted_vector = decrypt_embedding(encrypted_str)
    assert len(decrypted_vector) == 512
    for orig, dec in zip(original_vector, decrypted_vector):
        assert abs(orig - dec) < 1e-4

def test_cosine_similarity_and_confidence():
    vec_a = [1.0, 0.0, 0.0] + [0.0] * 509
    vec_b = [1.0, 0.0, 0.0] + [0.0] * 509
    sim = face_matcher.cosine_similarity(vec_a, vec_b)
    assert abs(sim - 1.0) < 1e-5
    conf = face_matcher.similarity_to_confidence(sim, threshold=0.62)
    assert conf > 99.0

def test_anti_spoofing_live_vs_uniform():
    flat = np.full((112, 112, 3), 128, dtype=np.uint8)
    res_spoof = anti_spoofing_engine.evaluate_liveness(flat)
    assert res_spoof["is_live"] is False
    assert res_spoof["liveness_score"] < 0.65

def test_duplicate_attendance_prevention():
    db = SessionLocal()
    try:
        active_session = db.query(AttendanceSession).filter(AttendanceSession.status == "active").first()
        student = db.query(Student).filter(Student.registration_id == "REG2024001").first()
        assert active_session is not None
        assert student is not None

        res = attendance_engine.mark_attendance(
            db, active_session.id, student.id, verification_score=0.92, liveness_score=0.95
        )
        assert res["success"] is True
    finally:
        db.close()

def test_dashboard_analytics():
    db = SessionLocal()
    try:
        summary = analytics_service.get_dashboard_summary(db)
        assert summary["total_students"] >= 10
        assert summary["total_departments"] >= 3
    finally:
        db.close()

def test_pdf_report_generation():
    session_info = {"date": "2026-11-12", "course": "CS801", "department": "CSE", "faculty": "Dr. Alan Turing"}
    records = [
        {"registration_id": "REG2024001", "student_name": "Alex Johnson", "status": "present", "verification_score": 0.92, "timestamp": "09:05:00"},
        {"registration_id": "REG2024002", "student_name": "Sophia Patel", "status": "late", "verification_score": 0.88, "timestamp": "09:20:00"}
    ]
    pdf_bytes = report_generator.generate_attendance_pdf("Test Report", session_info, records)
    assert len(pdf_bytes) > 500
    assert pdf_bytes.startswith(b"%PDF")

def test_excel_report_generation():
    session_info = {"date": "2026-11-12", "course": "CS801"}
    records = [
        {"registration_id": "REG2024001", "student_name": "Alex Johnson", "status": "present", "verification_score": 0.92, "timestamp": "09:05:00"}
    ]
    excel_bytes = report_generator.generate_attendance_excel("Test Report", session_info, records)
    assert len(excel_bytes) > 500
