from typing import List

from . import models


def compute_course_gpa(grades: List[models.Grade]) -> float:
    if not grades:
        return 0.0

    total_percentage = sum(g.percentage for g in grades)
    if total_percentage == 0:
        return 0.0

    weighted_sum = sum(g.value * (g.percentage / total_percentage) for g in grades)
    return round(weighted_sum, 2)
