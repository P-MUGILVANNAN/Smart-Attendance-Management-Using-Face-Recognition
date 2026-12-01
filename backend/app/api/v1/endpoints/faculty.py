from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_password_hash
from backend.app.models.models import Faculty, User, Role, Department
from backend.app.schemas.schemas import FacultyCreate, FacultyUpdate, FacultyResponse
from backend.app.api.deps import require_super_admin, require_faculty_or_admin, log_audit

router = APIRouter()

@router.get("", response_model=List[FacultyResponse])
@router.get("/", response_model=List[FacultyResponse], include_in_schema=False)
def get_faculty_members(department_id: int = None, db: Session = Depends(get_db)):
    query = db.query(Faculty)
    if department_id:
        query = query.filter(Faculty.department_id == department_id)
    faculties = query.all()
    results = []
    for f in faculties:
        res = FacultyResponse.model_validate(f)
        res.department_name = f.department.name if f.department else None
        results.append(res)
    return results

@router.post("", response_model=FacultyResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=FacultyResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_faculty(
    faculty_in: FacultyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    if db.query(Faculty).filter(Faculty.employee_id == faculty_in.employee_id).first():
        raise HTTPException(status_code=400, detail="Employee ID already exists")

    if db.query(User).filter(User.email == faculty_in.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    faculty_role = db.query(Role).filter(Role.name == "faculty").first()
    user = User(
        email=faculty_in.email,
        hashed_password=get_password_hash(faculty_in.password or "Faculty@123"),
        full_name=faculty_in.full_name,
        phone=faculty_in.phone,
        role_id=faculty_role.id
    )
    db.add(user)
    db.flush()

    faculty = Faculty(
        employee_id=faculty_in.employee_id,
        user_id=user.id,
        department_id=faculty_in.department_id,
        designation=faculty_in.designation,
        full_name=faculty_in.full_name,
        email=faculty_in.email,
        phone=faculty_in.phone
    )
    db.add(faculty)
    db.commit()
    db.refresh(faculty)

    log_audit(db, "CREATE_FACULTY", user_id=current_user.id, entity_type="Faculty", entity_id=str(faculty.id))
    res = FacultyResponse.model_validate(faculty)
    res.department_name = faculty.department.name if faculty.department else None
    return res

@router.delete("/{id}")
def delete_faculty(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    faculty = db.query(Faculty).filter(Faculty.id == id).first()
    if not faculty:
        raise HTTPException(status_code=404, detail="Faculty not found")

    user = faculty.user
    db.delete(faculty)
    if user:
        db.delete(user)
    db.commit()
    return {"message": "Faculty deleted successfully"}

