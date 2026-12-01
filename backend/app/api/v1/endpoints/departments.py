from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.models import Department, User
from backend.app.schemas.schemas import DepartmentCreate, DepartmentUpdate, DepartmentResponse
from backend.app.api.deps import get_current_user, require_faculty_or_admin, log_audit

router = APIRouter()

@router.get("", response_model=List[DepartmentResponse])
@router.get("/", response_model=List[DepartmentResponse], include_in_schema=False)
def get_departments(db: Session = Depends(get_db)):
    return db.query(Department).all()

@router.post("", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_department(
    dept_in: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    existing = db.query(Department).filter(
        (Department.code == dept_in.code) | (Department.name == dept_in.name)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Department with this code or name already exists")

    dept = Department(name=dept_in.name, code=dept_in.code, description=dept_in.description)
    db.add(dept)
    db.commit()
    db.refresh(dept)
    log_audit(db, "CREATE_DEPARTMENT", user_id=current_user.id, entity_type="Department", entity_id=str(dept.id))
    return dept

@router.put("/{id}", response_model=DepartmentResponse)
def update_department(
    id: int,
    dept_in: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    dept = db.query(Department).filter(Department.id == id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")

    if dept_in.name:
        dept.name = dept_in.name
    if dept_in.code:
        dept.code = dept_in.code
    if dept_in.description is not None:
        dept.description = dept_in.description

    db.commit()
    db.refresh(dept)
    return dept

@router.delete("/{id}")
def delete_department(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    dept = db.query(Department).filter(Department.id == id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")

    db.delete(dept)
    db.commit()
    log_audit(db, "DELETE_DEPARTMENT", user_id=current_user.id, entity_type="Department", entity_id=str(id))
    return {"message": "Department deleted"}

