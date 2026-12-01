from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.models import ClassGroup, Course, Department, User
from backend.app.schemas.schemas import ClassGroupCreate, ClassGroupUpdate, ClassGroupResponse
from backend.app.api.deps import require_faculty_or_admin, log_audit

router = APIRouter()

@router.get("", response_model=List[ClassGroupResponse])
@router.get("/", response_model=List[ClassGroupResponse], include_in_schema=False)
def get_classes(department_id: int = None, course_id: int = None, db: Session = Depends(get_db)):
    query = db.query(ClassGroup)
    if department_id:
        query = query.filter(ClassGroup.department_id == department_id)
    if course_id:
        query = query.filter(ClassGroup.course_id == course_id)
    classes = query.all()

    results = []
    for cl in classes:
        res = ClassGroupResponse.model_validate(cl)
        res.course_name = cl.course.name if cl.course else None
        res.department_name = cl.department.name if cl.department else None
        results.append(res)
    return results

@router.post("", response_model=ClassGroupResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=ClassGroupResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_class_group(
    cl_in: ClassGroupCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    cl = ClassGroup(
        name=cl_in.name,
        batch_year=cl_in.batch_year,
        section=cl_in.section,
        course_id=cl_in.course_id,
        department_id=cl_in.department_id
    )
    db.add(cl)
    db.commit()
    db.refresh(cl)
    log_audit(db, "CREATE_CLASS", user_id=current_user.id, entity_type="ClassGroup", entity_id=str(cl.id))

    res = ClassGroupResponse.model_validate(cl)
    res.course_name = cl.course.name if cl.course else None
    res.department_name = cl.department.name if cl.department else None
    return res

@router.delete("/{id}")
def delete_class_group(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    cl = db.query(ClassGroup).filter(ClassGroup.id == id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Class not found")
    db.delete(cl)
    db.commit()
    return {"message": "Class deleted"}

