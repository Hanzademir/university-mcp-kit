"""Universal configurable GPA/CGPA calculator (supports US +/-, Turkish AA/BA/BB, and custom 4.00 scales)."""

from __future__ import annotations

from typing import Any

GRADE_SCALES: dict[str, dict[str, float]] = {
    "tr_4": {
        "AA": 4.0,
        "BA": 3.5,
        "BB": 3.0,
        "CB": 2.5,
        "CC": 2.0,
        "DC": 1.5,
        "DD": 1.0,
        "FD": 0.5,
        "FF": 0.0,
        "NA": 0.0,
    },
    "us_4": {
        "A+": 4.0,
        "A": 4.0,
        "A-": 3.7,
        "B+": 3.3,
        "B": 3.0,
        "B-": 2.7,
        "C+": 2.3,
        "C": 2.0,
        "C-": 1.7,
        "D+": 1.3,
        "D": 1.0,
        "D-": 0.7,
        "F": 0.0,
    },
}

NON_GPA_GRADES: frozenset[str] = frozenset({"S", "U", "P", "NP", "W", "EX", "I", "CR", "NC"})


def calculate_universal_gpa(
    courses: list[dict[str, Any]],
    *,
    scale: str = "us_4",
    previous_cgpa: float | None = None,
    previous_credits: float = 0.0,
    target_cgpa: float | None = None,
    planned_next_credits: float | None = None,
) -> dict[str, Any]:
    """Calculate semester GPA, cumulative CGPA (with repeat replacement), and target CGPA plan."""
    if scale not in GRADE_SCALES:
        raise ValueError(f"Unknown scale {scale!r}. Choose from: {', '.join(GRADE_SCALES.keys())}")
    if not courses:
        raise ValueError("courses list cannot be empty.")

    table = GRADE_SCALES[scale]
    sem_points = 0.0
    sem_credits = 0.0
    repeat_old_points = 0.0
    repeat_credits = 0.0

    for idx, item in enumerate(courses, start=1):
        label = str(item.get("code") or item.get("name") or f"Course {idx}")
        credits = float(item.get("credits", 0))
        if credits <= 0:
            raise ValueError(f"{label}: credits must be positive.")
        grade = str(item.get("grade", "")).strip().upper()
        if grade in NON_GPA_GRADES:
            continue
        if grade not in table:
            raise ValueError(f"{label}: invalid grade {grade!r} for scale {scale!r}.")

        gp = table[grade]
        sem_points += gp * credits
        sem_credits += credits

        prev_g = str(item.get("previous_grade") or "").strip().upper()
        if prev_g and prev_g in table:
            repeat_old_points += table[prev_g] * credits
            repeat_credits += credits

    sem_gpa = round(sem_points / sem_credits, 2) if sem_credits > 0 else 0.0
    out: dict[str, Any] = {
        "scale": scale,
        "semester_credits": round(sem_credits, 2),
        "semester_gpa": sem_gpa,
    }

    if previous_cgpa is not None and previous_credits > 0:
        cum_credits = previous_credits + sem_credits - repeat_credits
        cum_points = (previous_cgpa * previous_credits) - repeat_old_points + sem_points
        new_cgpa = round(cum_points / cum_credits, 2) if cum_credits > 0 else sem_gpa
        out["cumulative"] = {
            "total_credits": round(cum_credits, 2),
            "new_cgpa": new_cgpa,
        }
        base_cgpa, base_credits = new_cgpa, cum_credits
    else:
        base_cgpa, base_credits = sem_gpa, sem_credits

    if target_cgpa is not None and planned_next_credits and planned_next_credits > 0:
        needed = (
            target_cgpa * (base_credits + planned_next_credits) - base_cgpa * base_credits
        ) / planned_next_credits
        out["target_plan"] = {
            "target_cgpa": round(target_cgpa, 2),
            "required_next_semester_gpa": round(needed, 2),
            "achievable": 0.0 <= needed <= 4.0,
        }

    return out
