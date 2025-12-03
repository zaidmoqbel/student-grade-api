from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models
from ..schemas import (
    CourseResponse,
    GradeResponse,
    CourseGPAResponse,
    OverallGPAResponse,
)
from ..dependencies import get_db
from ..auth import get_current_user
from ..cache import get_cached_overall_gpa, set_cached_overall_gpa
from ..utils import compute_course_gpa

router = APIRouter()


# GET /courses  → list user's courses
@router.get("/courses", response_model=list[CourseResponse])
def list_courses(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    courses = (
        db.query(models.Course)
        .filter(models.Course.user_id == current_user.id)
        .all()
    )
    return courses


# GET /courses/{course_id}/grades → list grades of a course
@router.get("/courses/{course_id}/grades", response_model=list[GradeResponse])
def list_grades(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    course = (
        db.query(models.Course)
        .filter(
            models.Course.id == course_id,
            models.Course.user_id == current_user.id,
        )
        .first()
    )
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    grades = db.query(models.Grade).filter(models.Grade.course_id == course.id).all()
    return grades


# GET /courses/{course_id}/gpa → GPA for one course
@router.get("/courses/{course_id}/gpa", response_model=CourseGPAResponse)
def get_course_gpa(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    course = (
        db.query(models.Course)
        .filter(
            models.Course.id == course_id,
            models.Course.user_id == current_user.id,
        )
        .first()
    )
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    grades = db.query(models.Grade).filter(models.Grade.course_id == course.id).all()
    gpa = compute_course_gpa(grades)

    return CourseGPAResponse(
        course_id=course.id,
        course_name=course.name,
        gpa=gpa,
    )


# GET /summary/gpa → overall GPA (with Redis caching)
@router.get("/summary/gpa", response_model=OverallGPAResponse)
def get_overall_gpa(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Try cache first
    cached = get_cached_overall_gpa(current_user.id)
    if cached:
        print("[GPA] Returning OVERALL GPA from CACHE")
        return OverallGPAResponse(**cached)

    print("[GPA] CACHE MISS, computing OVERALL GPA from DATABASE")

    courses = (
        db.query(models.Course)
        .filter(models.Course.user_id == current_user.id)
        .all()
    )

    course_gpas: list[CourseGPAResponse] = []

    for course in courses:
        grades = db.query(models.Grade).filter(models.Grade.course_id == course.id).all()
        gpa = compute_course_gpa(grades)
        course_gpas.append(
            CourseGPAResponse(course_id=course.id, course_name=course.name, gpa=gpa)
        )

    if course_gpas:
        overall_gpa = sum(c.gpa for c in course_gpas) / len(course_gpas)
    else:
        overall_gpa = 0.0

    result = OverallGPAResponse(
        overall_gpa=round(overall_gpa, 2),
        courses=course_gpas,
    )

    print("[GPA] Computed OVERALL GPA, saving to CACHE")
    # Save in cache
    set_cached_overall_gpa(current_user.id, result.dict())

    return result
