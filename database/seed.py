import os
import sys
from datetime import datetime, timedelta

# Ensure python finds root directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.core.database import SessionLocal, engine, Base
from backend.app.core.security import get_password_hash, encrypt_embedding
from backend.app.models.models import (
    Role, User, Department, Course, ClassGroup, Student, Faculty,
    FaceProfile, FaceTemplate, AttendanceSession, AttendanceRecord,
    SystemSetting, Notification, AuditLog
)
import numpy as np

def seed_database():
    print("Starting database schema generation and initial seeding...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Seed Roles
        roles_data = [
            ("super_admin", "Global Institutional Administrator"),
            ("faculty", "Faculty Proctor and Academic Manager"),
            ("student", "Enrolled Student / Individual")
        ]
        roles_map = {}
        for name, desc in roles_data:
            role = db.query(Role).filter(Role.name == name).first()
            if not role:
                role = Role(name=name, description=desc)
                db.add(role)
                db.flush()
            roles_map[name] = role

        # 2. Seed Super Admin Account
        admin_email = "superadmin@smartattendance.edu"
        admin_user = db.query(User).filter(User.email == admin_email).first()
        if not admin_user:
            admin_user = User(
                email=admin_email,
                hashed_password=get_password_hash("AdminPassword@123"),
                full_name="Super Administrator",
                phone="+1-555-0100",
                role_id=roles_map["super_admin"].id,
                is_active=True,
                is_verified=True
            )
            db.add(admin_user)
            db.flush()
            print(f"Created Super Admin: {admin_email} / AdminPassword@123")

        # 3. Seed Departments
        dept_data = [
            ("Computer Science & Engineering", "CSE", "Department of Computer Science and AI"),
            ("Information Technology", "IT", "Department of Information Systems"),
            ("Electronics & Communication", "ECE", "Department of Electronics and Embedded Systems"),
        ]
        dept_map = {}
        for name, code, desc in dept_data:
            dept = db.query(Department).filter(Department.code == code).first()
            if not dept:
                dept = Department(name=name, code=code, description=desc)
                db.add(dept)
                db.flush()
            dept_map[code] = dept

        # 4. Seed Courses
        course_data = [
            ("Deep Learning & Computer Vision", "CS801", dept_map["CSE"].id, "Advanced neural networks, CNNs and Face Biometrics"),
            ("Database Management Systems", "CS401", dept_map["CSE"].id, "Relational modeling, indexing, and ACID transactions"),
            ("Cloud & Distributed Systems", "IT502", dept_map["IT"].id, "Microservices and cloud infrastructure"),
        ]
        course_map = {}
        for name, code, dept_id, desc in course_data:
            c = db.query(Course).filter(Course.code == code).first()
            if not c:
                c = Course(name=name, code=code, department_id=dept_id, description=desc)
                db.add(c)
                db.flush()
            course_map[code] = c

        # 5. Seed Classes
        class_data = [
            ("CSE-2024-A", 2024, "A", course_map["CS801"].id, dept_map["CSE"].id),
            ("CSE-2024-B", 2024, "B", course_map["CS401"].id, dept_map["CSE"].id),
            ("IT-2024-A", 2024, "A", course_map["IT502"].id, dept_map["IT"].id),
        ]
        class_map = {}
        for name, year, sec, course_id, dept_id in class_data:
            cl = db.query(ClassGroup).filter(ClassGroup.name == name).first()
            if not cl:
                cl = ClassGroup(name=name, batch_year=year, section=sec, course_id=course_id, department_id=dept_id)
                db.add(cl)
                db.flush()
            class_map[name] = cl

        # 6. Seed Faculty
        faculty_email = "faculty@smartattendance.edu"
        faculty_user = db.query(User).filter(User.email == faculty_email).first()
        if not faculty_user:
            faculty_user = User(
                email=faculty_email,
                hashed_password=get_password_hash("FacultyPassword@123"),
                full_name="Dr. Alan Turing",
                phone="+1-555-0101",
                role_id=roles_map["faculty"].id
            )
            db.add(faculty_user)
            db.flush()

            faculty = Faculty(
                employee_id="FAC202401",
                user_id=faculty_user.id,
                department_id=dept_map["CSE"].id,
                designation="Professor & Head",
                full_name="Dr. Alan Turing",
                email=faculty_email,
                phone="+1-555-0101"
            )
            db.add(faculty)
            db.flush()
            print(f"Created Faculty: {faculty_email} / FacultyPassword@123")
        else:
            faculty = db.query(Faculty).filter(Faculty.user_id == faculty_user.id).first()

        # 7. Seed Students (10 Realistic Students)
        students_info = [
            ("REG2024001", "Alex Johnson", "alex.johnson@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024002", "Sophia Patel", "sophia.patel@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024003", "Marcus Chen", "marcus.chen@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024004", "Emma Davis", "emma.davis@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024005", "Liam Wilson", "liam.wilson@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024006", "Olivia Rodriguez", "olivia.rodriguez@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024007", "Noah Kim", "noah.kim@smartattendance.edu", "CSE-2024-A", "CSE"),
            ("REG2024008", "Isabella Miller", "isabella.miller@smartattendance.edu", "CSE-2024-B", "CSE"),
            ("REG2024009", "Ethan Taylor", "ethan.taylor@smartattendance.edu", "IT-2024-A", "IT"),
            ("REG2024010", "Mia Anderson", "mia.anderson@smartattendance.edu", "IT-2024-A", "IT"),
        ]

        seeded_students = []
        for idx, (reg_id, name, email, cl_name, d_code) in enumerate(students_info, start=1):
            st = db.query(Student).filter(Student.registration_id == reg_id).first()
            if not st:
                u = User(
                    email=email,
                    hashed_password=get_password_hash("StudentPassword@123"),
                    full_name=name,
                    phone=f"+1-555-01{idx:02d}",
                    role_id=roles_map["student"].id
                )
                db.add(u)
                db.flush()

                st = Student(
                    registration_id=reg_id,
                    user_id=u.id,
                    department_id=dept_map[d_code].id,
                    class_id=class_map[cl_name].id,
                    full_name=name,
                    email=email,
                    phone=u.phone,
                    enrollment_year=2024,
                    status="active",
                    biometric_consent=True,
                    consent_date=datetime.utcnow()
                )
                db.add(st)
                db.flush()

                # Seed sample face template vector with canonical feature initialization
                profile = FaceProfile(
                    student_id=st.id,
                    total_samples=3,
                    quality_score=92.4,
                    is_active=True,
                    enrolled_at=datetime.utcnow()
                )
                db.add(profile)
                db.flush()

                # Generate a reproducible unit vector embedding for this student
                np.random.seed(1000 + idx)
                vec = np.random.randn(512).astype(np.float32)
                vec = (vec / np.linalg.norm(vec)).tolist()
                enc_vec = encrypt_embedding(vec)

                template = FaceTemplate(
                    face_profile_id=profile.id,
                    student_id=st.id,
                    embedding_encrypted=enc_vec,
                    model_version="ArcFace-512D-v1",
                    pose_label="frontal",
                    quality_metric=92.4
                )
                db.add(template)
            seeded_students.append(st)

        print(f"Seeded {len(seeded_students)} students with encrypted biometric templates.")

        # 8. Seed Attendance Sessions (Today's live session + past sessions)
        today_str = datetime.utcnow().strftime("%Y-%m-%d")

        live_session = db.query(AttendanceSession).filter(
            AttendanceSession.session_name == "CS801: Deep Learning - Lecture 14"
        ).first()

        if not live_session:
            live_session = AttendanceSession(
                session_name="CS801: Deep Learning - Lecture 14",
                course_id=course_map["CS801"].id,
                department_id=dept_map["CSE"].id,
                class_id=class_map["CSE-2024-A"].id,
                faculty_id=faculty.id,
                session_date=today_str,
                start_time="09:00:00",
                end_time="10:30:00",
                allowed_late_minutes=15,
                status="active"
            )
            db.add(live_session)
            db.flush()

        # Seed historical sessions for past 7 days to populate trend graphs
        for day_offset in range(1, 8):
            hist_date = (datetime.utcnow() - timedelta(days=day_offset)).strftime("%Y-%m-%d")
            sess_name = f"CS801: Deep Learning - Lecture {14 - day_offset}"
            h_sess = db.query(AttendanceSession).filter(AttendanceSession.session_name == sess_name).first()
            if not h_sess:
                h_sess = AttendanceSession(
                    session_name=sess_name,
                    course_id=course_map["CS801"].id,
                    department_id=dept_map["CSE"].id,
                    class_id=class_map["CSE-2024-A"].id,
                    faculty_id=faculty.id,
                    session_date=hist_date,
                    start_time="09:00:00",
                    end_time="10:30:00",
                    allowed_late_minutes=15,
                    status="completed"
                )
                db.add(h_sess)
                db.flush()

                # Populate attendance records for the class students
                class_students = [s for s in seeded_students if s.class_id == class_map["CSE-2024-A"].id]
                for s_idx, st_member in enumerate(class_students):
                    # Variety: mostly present, occasionally late, one absentee
                    if s_idx == 6: # Absent student pattern for analytics
                        status = "absent"
                    elif s_idx == 4 and day_offset % 2 == 0:
                        status = "late"
                    else:
                        status = "present"

                    rec = AttendanceRecord(
                        session_id=h_sess.id,
                        student_id=st_member.id,
                        status=status,
                        timestamp=datetime.strptime(f"{hist_date} 09:{10 + s_idx:02d}:00", "%Y-%m-%d %H:%M:%S"),
                        verification_score=0.88 if status != "absent" else 0.0,
                        liveness_score=0.94 if status != "absent" else 0.0,
                        marked_by="face_recognition"
                    )
                    db.add(rec)

        # 9. Seed System Settings
        settings_data = [
            ("attendance_good_threshold", "90.0", "Threshold percentage for Good attendance tier"),
            ("attendance_satisfactory_threshold", "75.0", "Threshold percentage for Satisfactory attendance tier"),
            ("face_similarity_threshold", "0.62", "Calibrated ArcFace cosine similarity cutoff"),
            ("liveness_threshold", "0.65", "Multi-spectral anti-spoofing confidence threshold"),
            ("biometric_retention_days", "365", "GDPR/DPDP compliant biometric retention period"),
        ]
        for key, val, desc in settings_data:
            setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
            if not setting:
                setting = SystemSetting(key=key, value=val, description=desc)
                db.add(setting)

        db.commit()
        print("Database seeded successfully with roles, accounts, biometrics, sessions, and analytics data!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()

