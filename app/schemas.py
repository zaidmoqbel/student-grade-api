from pydantic import BaseModel


# ---------- Courses ----------
class CourseCreate(BaseModel):
    name: str


class CourseResponse(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True


# ---------- Grades ----------
class GradeCreate(BaseModel):
    grade_type: str
    percentage: int
    value: float


class GradeResponse(BaseModel):
    id: int
    grade_type: str
    percentage: int
    value: float

    class Config:
        orm_mode = True


# ---------- GPA ----------
class CourseGPAResponse(BaseModel):
    course_id: int
    course_name: str
    gpa: float

    class Config:
        orm_mode = True


class OverallGPAResponse(BaseModel):
    overall_gpa: float
    courses: list[CourseGPAResponse]
