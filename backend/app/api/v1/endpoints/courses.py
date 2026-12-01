from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.models import Course, Department, User
from backend.app.schemas.schemas import CourseCreate, CourseUpdate, CourseResponse
from backend.app.api.deps import require_faculty_or_admin, log_audit

router = APIRouter()

@router.get("", response_model=List[CourseResponse])
@router.get("/", response_model=List[CourseResponse], include_in_schema=False)
def get_courses(department_id: int = None, db: Session = Depends(get_db)):
    query = db.query(Course)
    if department_id:
        query = query.filter(Course.department_id == department_id)
    courses = query.all()
    results = []
    for c in courses:
        res = CourseResponse.model_validate(c)
        res.department_name = c.department.name if c.department else None
        results.append(res)
    return results

@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_course(
    course_in: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    dept = db.query(Department).filter(Department.id == course_in.department_id).first()
    if not dept:
        raise HTTPException(status_code=400, detail="Invalid department ID")

    existing = db.query(Course).filter(Course.code == course_in.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Course code already exists")

    course = Course(
        name=course_in.name,
        code=course_in.code,
        department_id=course_in.department_id,
        description=course_in.description
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    log_audit(db, "CREATE_COURSE", user_id=current_user.id, entity_type="Course", entity_id=str(course.id))

    res = CourseResponse.model_validate(course)
    res.department_name = dept.name
    return res

@router.delete("/{id}")
def delete_course(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    course = db.query(Course).filter(Course.id == id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    db.delete(course)
    db.commit()
    return {"message": "Course deleted"}

