"""
Real Progress & Analytics Engine.
ALL statistics are calculated strictly from actual stored user activity in SQLite/PostgreSQL.
Chapter mastery is NEVER granted solely by opening a lesson — it depends on real
performance across multiple verified questions.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (
    AttemptRecord,
    CurriculumChapter,
    ExamAttempt,
    Lesson,
    LessonProgress,
    MistakeEntry,
    PracticeSession,
    StudyActivity,
)

router = APIRouter(prefix="/api/progress", tags=["progress"])


@router.get("/dashboard")
def get_dashboard_analytics(db: Session = Depends(get_db)):
    # Official Grade 9 chapters & lessons only
    g9_chapters = db.scalars(
        select(CurriculumChapter)
        .where(CurriculumChapter.category == "official_g9")
        .order_by(CurriculumChapter.order_index)
    ).all()
    g9_chapter_ids = {c.id for c in g9_chapters}
    g9_lessons = db.scalars(select(Lesson).where(Lesson.chapter_id.in_(g9_chapter_ids))).all()

    lesson_prog_map = {
        lp.lesson_id: lp for lp in db.scalars(select(LessonProgress)).all()
    }
    attempts = db.scalars(select(AttemptRecord).order_by(AttemptRecord.created_at.asc())).all()
    sessions = db.scalars(select(PracticeSession).order_by(PracticeSession.started_at.desc()).limit(8)).all()
    mistakes = db.scalars(select(MistakeEntry).where(MistakeEntry.resolved == False)).all()  # noqa: E712
    exams = db.scalars(select(ExamAttempt).where(ExamAttempt.status == "submitted").order_by(ExamAttempt.submitted_at.desc())).all()
    activities = db.scalars(select(StudyActivity)).all()

    # Overall real metrics
    total_attempted = len(attempts)
    total_correct = sum(1 for a in attempts if a.is_correct)
    accuracy_pct = round((total_correct / total_attempted * 100.0), 1) if total_attempted > 0 else 0.0
    avg_solving_time = (
        round(sum(a.time_taken_seconds for a in attempts) / total_attempted, 1)
        if total_attempted > 0
        else 0.0
    )

    # Group attempts by chapter
    attempts_by_ch: dict[str, list[AttemptRecord]] = defaultdict(list)
    for a in attempts:
        attempts_by_ch[a.chapter_id].append(a)

    lessons_by_ch: dict[str, list[Lesson]] = defaultdict(list)
    for les in g9_lessons:
        lessons_by_ch[les.chapter_id].append(les)

    chapter_mastery = []
    completed_chapters = 0
    mastered_chapters = 0
    weak_concepts = []
    recommended_next = None

    for ch in g9_chapters:
        ch_lessons = lessons_by_ch.get(ch.id, [])
        done_lessons = sum(1 for l in ch_lessons if lesson_prog_map.get(l.id) and lesson_prog_map[l.id].completed)
        lesson_done_flag = len(ch_lessons) > 0 and done_lessons == len(ch_lessons)
        if lesson_done_flag:
            completed_chapters += 1

        ch_atts = attempts_by_ch.get(ch.id, [])
        ch_total = len(ch_atts)
        ch_corr = sum(1 for a in ch_atts if a.is_correct)
        ch_acc = round((ch_corr / ch_total * 100.0), 1) if ch_total > 0 else 0.0

        # Mastery rule: requires real multi-question performance (NOT just opening a lesson!)
        # Formula: accuracy * confidence_factor(min(1, attempts / 3)), 0 if no attempts!
        confidence = min(1.0, ch_total / 3.0) if ch_total > 0 else 0.0
        mastery_score = round(ch_acc * confidence, 1)
        is_mastered = ch_total >= 3 and ch_acc >= 80.0
        if is_mastered:
            mastered_chapters += 1

        chapter_mastery.append({
            "chapter_id": ch.id,
            "chapter_code": ch.chapter_code,
            "title_en": ch.title_en,
            "title_np": ch.title_np,
            "unit_id": ch.unit_id,
            "lessons_completed": done_lessons,
            "lessons_total": len(ch_lessons),
            "lesson_completed": lesson_done_flag,
            "questions_attempted": ch_total,
            "questions_correct": ch_corr,
            "accuracy_pct": ch_acc,
            "mastery_score": mastery_score,
            "is_mastered": is_mastered,
            "first_lesson_id": ch_lessons[0].id if ch_lessons else None,
        })

        if ch_total > 0 and ch_acc < 70.0:
            weak_concepts.append({
                "chapter_id": ch.id,
                "chapter_code": ch.chapter_code,
                "title_en": ch.title_en,
                "accuracy_pct": ch_acc,
                "attempts": ch_total,
                "open_mistakes": sum(1 for m in mistakes if m.chapter_id == ch.id),
            })

        if recommended_next is None and not lesson_done_flag and ch_lessons:
            recommended_next = {
                "type": "lesson",
                "chapter_id": ch.id,
                "chapter_code": ch.chapter_code,
                "chapter_title": ch.title_en,
                "lesson_id": ch_lessons[0].id,
                "lesson_title": ch_lessons[0].title_en,
                "reason": f"Next uncompleted official Grade 9 chapter ({ch.chapter_code} {ch.title_en}).",
            }

    # If all lessons are completed or there are weak concepts, recommend targeted practice
    if weak_concepts:
        weak_concepts.sort(key=lambda x: (x["accuracy_pct"], -x["open_mistakes"]))
        if recommended_next is None:
            top_weak = weak_concepts[0]
            recommended_next = {
                "type": "weakness_practice",
                "chapter_id": top_weak["chapter_id"],
                "chapter_code": top_weak["chapter_code"],
                "chapter_title": top_weak["title_en"],
                "lesson_id": None,
                "lesson_title": f"Strengthen {top_weak['title_en']}",
                "reason": f"Accuracy is {top_weak['accuracy_pct']}% across {top_weak['attempts']} attempts — practice recommended.",
            }
    elif recommended_next is None and g9_chapters:
        recommended_next = {
            "type": "exam",
            "chapter_id": g9_chapters[0].id,
            "chapter_code": "EXAM",
            "chapter_title": "CDC 2082 Model Examination",
            "lesson_id": None,
            "lesson_title": "Take 75-Mark Grade 9 Examination",
            "reason": "All Grade 9 lessons completed! Test full-syllabus readiness.",
        }

    # Daily study activity for the last 14 days (strictly real DB rows)
    today = datetime.now(timezone.utc).date()
    daily_map: dict[str, dict] = {}
    for offset in range(13, -1, -1):
        d = (today - timedelta(days=offset)).strftime("%Y-%m-%d")
        daily_map[d] = {"date": d, "minutes": 0, "questions": 0, "correct": 0}

    for act in activities:
        if act.activity_date in daily_map:
            daily_map[act.activity_date]["minutes"] += round(act.duration_seconds / 60.0, 1)
            daily_map[act.activity_date]["questions"] += act.questions_count
            daily_map[act.activity_date]["correct"] += act.correct_count

    # Improvement over time (accuracy by date where attempts happened)
    acc_by_date: dict[str, list[bool]] = defaultdict(list)
    for a in attempts:
        d = a.created_at.strftime("%Y-%m-%d")
        acc_by_date[d].append(a.is_correct)
    improvement_series = [
        {
            "date": d,
            "attempts": len(vals),
            "accuracy_pct": round(sum(1 for v in vals if v) / len(vals) * 100.0, 1),
        }
        for d, vals in sorted(acc_by_date.items())
    ]

    # Error category summary
    err_counter = Counter(m.error_category for m in mistakes)

    # Last visited lesson for "Continue Learning"
    last_prog = db.scalars(select(LessonProgress).order_by(LessonProgress.last_visited_at.desc()).limit(1)).first()
    continue_lesson = None
    if last_prog:
        les = db.get(Lesson, last_prog.lesson_id)
        if les:
            continue_lesson = {"lesson_id": les.id, "chapter_id": les.chapter_id, "title_en": les.title_en}
    elif g9_lessons:
        continue_lesson = {"lesson_id": g9_lessons[0].id, "chapter_id": g9_lessons[0].chapter_id, "title_en": g9_lessons[0].title_en}

    total_g9_chapters = len(g9_chapters)
    overall_progress_pct = round(
        (sum(c["mastery_score"] for c in chapter_mastery) / (total_g9_chapters * 100.0) * 100.0), 1
    ) if total_g9_chapters > 0 else 0.0

    return {
        "summary": {
            "overall_mastery_pct": overall_progress_pct,
            "total_chapters": total_g9_chapters,
            "completed_chapters": completed_chapters,
            "pending_chapters": total_g9_chapters - completed_chapters,
            "mastered_chapters": mastered_chapters,
            "questions_attempted": total_attempted,
            "questions_correct": total_correct,
            "accuracy_pct": accuracy_pct,
            "avg_solving_time_seconds": avg_solving_time,
            "open_mistakes": len(mistakes),
            "exams_completed": len(exams),
        },
        "chapter_mastery": chapter_mastery,
        "weak_concepts": weak_concepts,
        "error_categories": dict(err_counter),
        "daily_activity": list(daily_map.values()),
        "improvement_over_time": improvement_series,
        "recent_sessions": [
            {
                "id": s.id,
                "mode": s.mode,
                "chapter_id": s.chapter_id,
                "total_questions": s.total_questions,
                "correct_count": s.correct_count,
                "score_marks": s.score_marks,
                "max_marks": s.max_marks,
                "status": s.status,
                "started_at": s.started_at,
            }
            for s in sessions
        ],
        "exam_scores": [
            {
                "id": e.id,
                "title": e.title,
                "marks_obtained": e.marks_obtained,
                "full_marks": e.full_marks,
                "percentage": e.percentage,
                "submitted_at": e.submitted_at,
            }
            for e in exams
        ],
        "recommended_next": recommended_next,
        "continue_lesson": continue_lesson,
    }
