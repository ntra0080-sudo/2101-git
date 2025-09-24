# BackEnd/student.py
from typing import List, Dict, Optional
from contextlib import contextmanager
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from DATABASE.database import SessionLocal
from DATABASE.schematics import (
    User, Course, Lesson, Progress,Assessment,
    user_course,  # association table (User<->Course)
    user_lesson,  # association table (User<->Lesson) used as "completion" flag
)

# Session helper 
@contextmanager
def session_scope():
    db: Session = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# Dashboard: list courses for a student 
def get_student_courses(user_id: int) -> List[Dict]:
    with session_scope() as db:
        user = db.query(User).get(user_id)
        if not user:
            return []
        courses = list(getattr(user, "courses_enrolled", [])) or list(getattr(user, "courses", []))
        rows: List[Dict] = []
        for c in courses:
            # status (Enum->str)
            status_val = getattr(c, "status", None)
            status_str = status_val.value if hasattr(status_val, "value") else str(status_val or "inactive")
            status_text = "Active" if status_str.lower() == "active" else "Inactive"

            # instructor (prefer director then creator)
            instr = None
            for attr in ("director", "creator"):
                ref = getattr(c, attr, None)
                if ref:
                    instr = getattr(ref, "name", None) or getattr(ref, "username", None)
                    if instr:
                        break

            # progress ratio 0..1
            ratio = _course_progress_ratio(db, user_id, c.id) or 0.0

            rows.append({
                "id": c.id,
                "title": c.title,
                "desc": getattr(c, "description", "") or "",
                "weeks": 12,           # add a real field later if needed
                "joined": None,        # if you want enrollment date, use an Enrollment model
                "instructor": instr,
                "status": status_text,
                "progress": ratio,
            })
        return rows

#Enrollment
def enrol_student_in_course(user_id: int, course_id: int) -> bool:
    with session_scope() as db:
        user = db.query(User).get(user_id)
        course = db.query(Course).get(course_id)
        if not user or not course:
            return False
        coll = getattr(user, "courses_enrolled", None) or getattr(user, "courses", None)
        if coll is None:
            return False
        if course not in coll:
            coll.append(course)
        return True

# Lessons
def get_course_subjects(course_id: int, published_only: bool = True) -> List[Dict]:
    with session_scope() as db:
        q = db.query(Lesson).filter(Lesson.course_id == course_id)
        if published_only and hasattr(Lesson, "status"):
            q = q.filter(func.lower(Lesson.status) == "published")
        q = q.order_by(getattr(Lesson, "id"))
        lessons = q.all()
        return [{
            "id": l.id,
            "title": getattr(l, "title", f"Lesson {l.id}"),
            "summary": getattr(l, "description", "") or "",
            "published": (str(getattr(l, "status", "published")).lower() == "published") if hasattr(Lesson, "status") else True,
        } for l in lessons]

def set_lesson_completed(user_id: int, course_id: int, lesson_id: int, completed: bool) -> float:
    """
    Tick/untick completion for a lesson:
      - uses user_lesson association as the completion signal
      - recomputes course progress = completed_published / total_published
      - upserts Progress(completion=ratio, finished=ratio>=1)
    Returns the new ratio (0..1).
    """
    with session_scope() as db:
        user = db.query(User).get(user_id)
        lesson = db.query(Lesson).get(lesson_id)
        if not user or not lesson or int(lesson.course_id) != int(course_id):
            raise ValueError("Invalid user/lesson/course")

        # toggle membership
        coll = getattr(user, "lessons_enrolled", None)
        if coll is None:
            # if relationship not configured on User, do it via association table
            # but typically User.lessons_enrolled exists in your schema
            raise RuntimeError("User.lessons_enrolled relationship not found")
        if completed and lesson not in coll:
            coll.append(lesson)
        if (not completed) and (lesson in coll):
            coll.remove(lesson)

        ratio = _course_progress_ratio(db, user_id, course_id) or 0.0
        _upsert_progress(db, user_id, course_id, ratio)
        return ratio

def get_lesson_completed(user_id: int, lesson_id: int) -> bool:
    with session_scope() as db:
        user = db.query(User).get(user_id)
        lesson = db.query(Lesson).get(lesson_id)
        if not user or not lesson:
            return False
        coll = getattr(user, "lessons_enrolled", None)
        return (coll is not None) and (lesson in coll)

def get_course_progress(user_id: int, course_id: int) -> float:
    with session_scope() as db:
        prog = db.query(Progress).filter(
            and_(Progress.user_id == user_id, Progress.course_id == course_id)
        ).one_or_none()
        if prog is not None:
            return float(getattr(prog, "completion", 0.0))
        ratio = _course_progress_ratio(db, user_id, course_id)
        return 0.0 if ratio is None else ratio

#  internal helpers
def _course_progress_ratio(db: Session, user_id: int, course_id: int) -> Optional[float]:
    # total published lessons
    total_q = db.query(func.count(Lesson.id)).filter(Lesson.course_id == course_id)
    if hasattr(Lesson, "status"):
        total_q = total_q.filter(func.lower(Lesson.status) == "published")
    total = total_q.scalar() or 0
    if total == 0:
        return None

    # completed = lessons in user_lesson for this user & course & published
    completed_q = db.query(func.count(Lesson.id)).select_from(Lesson).join(
        user_lesson, user_lesson.c.lesson_id == Lesson.id
    ).filter(
        user_lesson.c.user_id == user_id,
        Lesson.course_id == course_id,
    )
    if hasattr(Lesson, "status"):
        completed_q = completed_q.filter(func.lower(Lesson.status) == "published")
    completed = completed_q.scalar() or 0

    return max(0.0, min(1.0, completed / float(total)))

def _upsert_progress(db: Session, user_id: int, course_id: int, ratio: float) -> None:
    prog = db.query(Progress).filter(
        and_(Progress.user_id == user_id, Progress.course_id == course_id)
    ).one_or_none()
    if prog is None:
        prog = Progress(user_id=user_id, course_id=course_id, completion=ratio, finished=(ratio >= 1.0))
        db.add(prog)
    else:
        prog.completion = ratio
        prog.finished = (ratio >= 1.0)

def get_course_assessments_with_grades(user_id: int, course_id: int) -> List[Dict]:
    """
    Return all assessments for a course with this student's grade info (if any).
    """
    with session_scope() as db:
        assessments = (
            db.query(Assessment)
            .filter(Assessment.course_id == course_id)
            .order_by(Assessment.due_date)
            .all()
        )

        out: List[Dict] = []
        for a in assessments:
            # Try to get this student's submission
            sub = (
                db.query(Submission)
                .filter(
                    Submission.user_id == user_id,
                    Submission.assessment_id == a.id
                )
                .one_or_none()
            )

            value = getattr(sub, "grade_value", None) if sub else None
            out_of = getattr(sub, "grade_out_of", None) if sub else None
            percent = None
            if value is not None and out_of:
                percent = round((value / out_of) * 100, 2)

            out.append({
                "id": a.id,
                "title": a.title,
                "description": a.description,
                "due_date": _fmt_dt(a.due_date),
                "weight": a.weight,
                "submitted_at": _fmt_dt(getattr(sub, "submitted_at", None)) if sub else None,
                "grade_value": value,
                "grade_out_of": out_of,
                "grade_percent": percent,
                "feedback": getattr(sub, "feedback", None) if sub else None,
            })
        return out
