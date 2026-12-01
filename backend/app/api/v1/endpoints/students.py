import csv
import io
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Response
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_password_hash
from backend.app.models.models import Student, User, Role, Department, ClassGroup, FaceProfile
from backend.app.schemas.schemas import StudentCreate, StudentUpdate, StudentResponse
from backend.app.api.deps import require_faculty_or_admin, require_any_authenticated, log_audit

router = APIRouter()

def _format_student_response(student: Student) -> StudentResponse:
    res = StudentResponse.model_validate(student)
    res.department_name = student.department.name if student.department else None
    res.class_name = student.class_group.name if student.class_group else None
    res.has_face_enrolled = (
        student.face_profile is not None and 
        student.face_profile.is_active and 
        student.face_profile.total_samples > 0
    )
    return res

@router.get("", response_model=List[StudentResponse])
@router.get("/", response_model=List[StudentResponse], include_in_schema=False)
def get_students(
    department_id: Optional[int] = None,
    class_id: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    query = db.query(Student)
    if department_id:
        query = query.filter(Student.department_id == department_id)
    if class_id:
        query = query.filter(Student.class_id == class_id)
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Student.full_name.ilike(search_filter)) | 
            (Student.registration_id.ilike(search_filter)) |
            (Student.email.ilike(search_filter))
        )
    students = query.offset(skip).limit(limit).all()
    return [_format_student_response(s) for s in students]

@router.get("/export-csv")
@router.get("/export/csv", include_in_schema=False)
def export_students_csv(
    department_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    query = db.query(Student)
    if department_id:
        query = query.filter(Student.department_id == department_id)
    students = query.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "registration_id", "full_name", "email", "phone", 
        "department_name", "class_name", "enrollment_year", "status"
    ])
    for s in students:
        writer.writerow([
            s.registration_id,
            s.full_name,
            s.email,
            s.phone or "",
            s.department.name if s.department else "",
            s.class_group.name if s.class_group else "",
            s.enrollment_year,
            s.status
        ])

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=students_export.csv"}
    )

@router.get("/{id}", response_model=StudentResponse)
def get_student_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_authenticated)
):
    student = db.query(Student).filter(Student.id == id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # If student role, ensure they only view their own profile
    if current_user.role.name == "student" and current_user.id != student.user_id:
        raise HTTPException(status_code=403, detail="Forbidden: access limited to your own profile")

    return _format_student_response(student)

@router.post("", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_student(
    student_in: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    # Check registration_id uniqueness
    existing_reg = db.query(Student).filter(Student.registration_id == student_in.registration_id).first()
    if existing_reg:
        raise HTTPException(status_code=400, detail=f"Registration ID '{student_in.registration_id}' already in use.")

    # Check email uniqueness
    existing_email = db.query(User).filter(User.email == student_in.email).first()
    if existing_email:
        raise HTTPException(status_code=400, detail=f"Email '{student_in.email}' already registered.")

    student_role = db.query(Role).filter(Role.name == "student").first()
    if not student_role:
        student_role = Role(name="student", description="Student User")
        db.add(student_role)
        db.commit()
        db.refresh(student_role)

    # Create User account
    user = User(
        email=student_in.email,
        hashed_password=get_password_hash(student_in.password or "Student@123"),
        full_name=student_in.full_name,
        phone=student_in.phone,
        role_id=student_role.id,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Create Student profile
    student = Student(
        registration_id=student_in.registration_id,
        user_id=user.id,
        department_id=student_in.department_id,
        class_id=student_in.class_id,
        full_name=student_in.full_name,
        email=student_in.email,
        phone=student_in.phone,
        enrollment_year=student_in.enrollment_year,
        biometric_consent=student_in.biometric_consent,
        consent_date=datetime.utcnow() if student_in.biometric_consent else None,
        status="active"
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    log_audit(
        db, action="CREATE_STUDENT", user_id=current_user.id,
        entity_type="Student", entity_id=str(student.id),
        details=f"Created student {student.registration_id} ({student.full_name})"
    )

    return _format_student_response(student)

@router.put("/{id}", response_model=StudentResponse)
def update_student(
    id: int,
    student_in: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    student = db.query(Student).filter(Student.id == id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if student_in.full_name:
        student.full_name = student_in.full_name
        if student.user:
            student.user.full_name = student_in.full_name
    if student_in.email:
        student.email = student_in.email
        if student.user:
            student.user.email = student_in.email
    if student_in.phone is not None:
        student.phone = student_in.phone
        if student.user:
            student.user.phone = student_in.phone
    if student_in.department_id:
        student.department_id = student_in.department_id
    if student_in.class_id:
        student.class_id = student_in.class_id
    if student_in.status:
        student.status = student_in.status
    if student_in.biometric_consent is not None:
        student.biometric_consent = student_in.biometric_consent
        if student_in.biometric_consent and not student.consent_date:
            student.consent_date = datetime.utcnow()

    db.commit()
    db.refresh(student)
    return _format_student_response(student)

@router.delete("/{id}")
def delete_student(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    student = db.query(Student).filter(Student.id == id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    user = student.user
    db.delete(student)
    if user:
        db.delete(user)
    db.commit()
    log_audit(db, action="DELETE_STUDENT", user_id=current_user.id, entity_type="Student", entity_id=str(id))
    return {"message": "Student record deleted successfully"}

@router.post("/import-csv")
async def import_students_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    content = await file.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))
    imported_count = 0
    errors = []

    student_role = db.query(Role).filter(Role.name == "student").first()

    for idx, row in enumerate(reader, start=2):
        try:
            reg_id = row.get("registration_id")
            name = row.get("full_name")
            email = row.get("email")
            dept_id = int(row.get("department_id", 1))
            cls_id = int(row.get("class_id", 1))
            year = int(row.get("enrollment_year", datetime.utcnow().year))

            if not reg_id or not name or not email:
                errors.append(f"Row {idx}: missing required fields")
                continue

            if db.query(Student).filter(Student.registration_id == reg_id).first():
                errors.append(f"Row {idx}: registration_id {reg_id} already exists")
                continue

            user = User(
                email=email,
                hashed_password=get_password_hash("Student@123"),
                full_name=name,
                role_id=student_role.id
            )
            db.add(user)
            db.flush()

            student = Student(
                registration_id=reg_id,
                user_id=user.id,
                department_id=dept_id,
                class_id=cls_id,
                full_name=name,
                email=email,
                enrollment_year=year,
                biometric_consent=True,
                consent_date=datetime.utcnow()
            )
            db.add(student)
            imported_count += 1
        except Exception as e:
            errors.append(f"Row {idx}: {str(e)}")

    db.commit()
    return {"imported": imported_count, "errors": errors}

