from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models
from ..dependencies import get_db
from ..auth import get_current_user
from ..schemas import CourseCreate, CourseResponse, GradeCreate, GradeResponse
from ..cache import invalidate_cached_overall_gpa

router = APIRouter()


# PUT /courses/{course_id} → update course name
@router.put("/courses/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    course_db = (
        db.query(models.Course)
        .filter(
            models.Course.id == course_id,
            models.Course.user_id == current_user.id,
        )
        .first()
    )
    if not course_db:
        raise HTTPException(status_code=404, detail="Course not found")

    course_db.name = course.name
    db.commit()
    db.refresh(course_db)
    return course_db


# PUT /grades/{grade_id} → update grade_type, percentage, value
@router.put("/grades/{grade_id}", response_model=GradeResponse)
def update_grade(
    grade_id: int,
    grade: GradeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    grade_db = (
        db.query(models.Grade)
        .join(models.Course)
        .filter(
            models.Grade.id == grade_id,
            models.Course.user_id == current_user.id,
        )
        .first()
    )
    if not grade_db:
        raise HTTPException(status_code=404, detail="Grade not found")

    grade_db.grade_type = grade.grade_type
    grade_db.percentage = grade.percentage
    grade_db.value = grade.value

    db.commit()
    db.refresh(grade_db)

    invalidate_cached_overall_gpa(current_user.id)

    return grade_db
