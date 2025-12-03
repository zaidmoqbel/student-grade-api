from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models
from ..dependencies import get_db
from ..auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)
from ..schemas import CourseCreate, CourseResponse, GradeCreate, GradeResponse
from ..cache import invalidate_cached_overall_gpa

router = APIRouter()


# POST /auth/register → register a new user
@router.post("/auth/register")
def register(
    username: str,
    password: str,
    db: Session = Depends(get_db),
):
    existing_user = (
        db.query(models.User).filter(models.User.username == username).first()
    )
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    user = models.User(username=username, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "User registered successfully"}


# POST /auth/login → get JWT token
@router.post("/auth/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = (
        db.query(models.User)
        .filter(models.User.username == form_data.username)
        .first()
    )
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect username or password")

    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


# POST /courses → create a course
@router.post("/courses", response_model=CourseResponse)
def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_course = models.Course(name=course.name, user_id=current_user.id)
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course


# POST /courses/{course_id}/grades → add a grade to a course
@router.post("/courses/{course_id}/grades", response_model=GradeResponse)
def add_grade_to_course(
    course_id: int,
    grade: GradeCreate,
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

    new_grade = models.Grade(
        course_id=course.id,
        grade_type=grade.grade_type,
        percentage=grade.percentage,
        value=grade.value,
    )

    db.add(new_grade)
    db.commit()
    db.refresh(new_grade)

    invalidate_cached_overall_gpa(current_user.id)

    return new_grade
