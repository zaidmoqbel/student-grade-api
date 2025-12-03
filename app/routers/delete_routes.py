from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models
from ..dependencies import get_db
from ..auth import get_current_user
from ..cache import invalidate_cached_overall_gpa

router = APIRouter()


# DELETE /courses/{course_id}
@router.delete("/courses/{course_id}")
def delete_course(
    course_id: int,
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

    db.delete(course_db)
    db.commit()

    invalidate_cached_overall_gpa(current_user.id)

    return {"message": "Course deleted"}


# DELETE /grades/{grade_id}
@router.delete("/grades/{grade_id}")
def delete_grade(
    grade_id: int,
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

    db.delete(grade_db)
    db.commit()

    invalidate_cached_overall_gpa(current_user.id)

    return {"message": "Grade deleted"}
