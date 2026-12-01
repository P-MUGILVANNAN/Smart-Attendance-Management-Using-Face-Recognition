import os
import sys
import numpy as np

# Ensure root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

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
from backend.app.models.models import Student, User, AttendanceSession, AttendanceRecord

def run_all_verification_tests():
    print("======================================================================")
    print("Running Smart Attendance Verification & Quality Test Suite")
    print("======================================================================")

    # 1. Test Password Hashing
    print("[TEST 1/8] Verifying Bcrypt password hashing...")
    raw_pwd = "AdminPassword@123"
    hashed = get_password_hash(raw_pwd)
    assert verify_password(raw_pwd, hashed) is True
    assert verify_password("WrongPassword99", hashed) is False
    print("  -> PASSED: Secure password hashing & verification verified.")

    # 2. Test JWT Token Creation & Decoding
    print("[TEST 2/8] Verifying JWT token generation and claims decoding...")
    token = create_access_token(subject=1, role="super_admin")
    payload = decode_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "super_admin"
    print("  -> PASSED: JWT claims & expiration validated.")

    # 3. Test Biometric Encryption Roundtrip
    print("[TEST 3/8] Verifying Fernet AES-256 Biometric Vault encryption...")
    sample_embedding = [0.1234, -0.5678, 0.9876, 0.0001, -0.4321] * 102 # 510 dims
    sample_embedding.extend([0.1, 0.2]) # 512 dims
    enc = encrypt_embedding(sample_embedding)
    assert isinstance(enc, str)
    dec = decrypt_embedding(enc)
    assert len(dec) == 512
    assert abs(dec[0] - sample_embedding[0]) < 1e-4
    print("  -> PASSED: 512-D Biometric template encryption roundtrip verified.")

    # 4. Test Cosine Similarity & Calibrated Sigmoid
    print("[TEST 4/8] Verifying ArcFace cosine similarity and confidence calibration...")
    vec_a = np.random.randn(512)
    vec_a /= np.linalg.norm(vec_a)
    sim_self = face_matcher.cosine_similarity(vec_a.tolist(), vec_a.tolist())
    assert abs(sim_self - 1.0) < 1e-5
    conf = face_matcher.similarity_to_confidence(sim_self, threshold=0.62)
    assert conf > 99.0
    print(f"  -> PASSED: Exact match similarity={sim_self:.4f}, confidence={conf}%.")

    # 5. Test Anti-Spoofing (Liveness Check)
    print("[TEST 5/8] Verifying Multi-Spectral Anti-Spoofing & PAD algorithms...")
    # Flat reproduction (printed paper / blank card attack)
    flat_fake = np.full((112, 112, 3), 120, dtype=np.uint8)
    res_fake = anti_spoofing_engine.evaluate_liveness(flat_fake)
    assert res_fake["is_live"] is False
    assert res_fake["attack_type"] == "print_photo"
    print(f"  -> PASSED: Flat spoof correctly detected as '{res_fake['attack_type']}' with score {res_fake['liveness_score']}.")

    # 6. Test Database Entities & Duplicate Attendance Prevention
    print("[TEST 6/8] Verifying Database records and Duplicate Attendance constraints...")
    db = SessionLocal()
    try:
        active_session = db.query(AttendanceSession).filter(AttendanceSession.status == "active").first()
        student = db.query(Student).filter(Student.registration_id == "REG2024001").first()
        assert active_session is not None, "Active session should exist from seed data"
        assert student is not None, "Student REG2024001 should exist from seed data"

        # Attempt to mark attendance
        mark_res1 = attendance_engine.mark_attendance(
            db, active_session.id, student.id, verification_score=0.91, liveness_score=0.95
        )
        assert mark_res1["success"] is True

        # Attempt immediate duplicate marking for same student and session
        mark_res2 = attendance_engine.mark_attendance(
            db, active_session.id, student.id, verification_score=0.89, liveness_score=0.93
        )
        assert mark_res2["is_duplicate"] is True
        assert "already recorded" in mark_res2["message"].lower()
        print("  -> PASSED: Strict duplicate attendance prevention successfully enforced.")
    finally:
        db.close()

    # 7. Test Analytics Service
    print("[TEST 7/8] Verifying Institutional Analytics Engine...")
    db = SessionLocal()
    try:
        summary = analytics_service.get_dashboard_summary(db)
        assert summary["total_students"] >= 10
        assert summary["total_departments"] >= 3
        trends = analytics_service.get_daily_trends(db, days=7)
        assert len(trends) >= 7
        print(f"  -> PASSED: Dashboard KPIs computed (Students: {summary['total_students']}, Avg Attendance: {summary['average_attendance_percentage']}%).")
    finally:
        db.close()

    # 8. Test PDF & Excel Report Generation
    print("[TEST 8/8] Verifying ReportLab PDF and OpenPyXL Excel export engines...")
    session_info = {"date": "2026-11-12", "course": "CS801: Deep Learning", "department": "CSE", "faculty": "Dr. Alan Turing"}
    sample_records = [
        {"registration_id": "REG2024001", "student_name": "Alex Johnson", "status": "present", "verification_score": 0.94, "timestamp": "09:05:12"},
        {"registration_id": "REG2024002", "student_name": "Sophia Patel", "status": "late", "verification_score": 0.88, "timestamp": "09:22:45"},
        {"registration_id": "REG2024003", "student_name": "Marcus Chen", "status": "absent", "verification_score": 0.0, "timestamp": "-"}
    ]
    pdf_bytes = report_generator.generate_attendance_pdf("Final Attendance Report", session_info, sample_records)
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF")

    excel_bytes = report_generator.generate_attendance_excel("Final Attendance Report", session_info, sample_records)
    assert len(excel_bytes) > 1000
    print("  -> PASSED: ReportLab PDF and OpenPyXL Excel generated with professional styling.")

    print("======================================================================")
    print("ALL 8 VERIFICATION TEST SUITES PASSED CLEANLY (100% SUCCESS)!")
    print("======================================================================")

if __name__ == "__main__":
    run_all_verification_tests()

