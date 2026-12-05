from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..config import ROOT_DIR
from ..database import get_db
from ..models import CurriculumChapter, CurriculumUnit, Lesson, LessonProgress, StudyActivity
from ..schemas import LessonCompleteRequest
from ..seed.curriculum_data import SPECIFICATION_GRID_2082

router = APIRouter(prefix="/api/curriculum", tags=["curriculum"])


@router.get("/units")
def list_units(category: str | None = None, db: Session = Depends(get_db)):
    stmt = (
        select(CurriculumUnit)
        .options(selectinload(CurriculumUnit.chapters).selectinload(CurriculumChapter.lessons))
        .order_by(CurriculumUnit.unit_number)
    )
    if category:
        stmt = stmt.where(CurriculumUnit.category == category)
    units = db.scalars(stmt).all()

    progress_rows = db.scalars(select(LessonProgress)).all()
    completed_ids = {p.lesson_id for p in progress_rows if p.completed}

    result = []
    for u in units:
        chapters_out = []
        for ch in u.chapters:
            les_ids = [l.id for l in ch.lessons]
            done = sum(1 for lid in les_ids if lid in completed_ids)
            chapters_out.append({
                "id": ch.id,
                "unit_id": ch.unit_id,
                "order_index": ch.order_index,
                "chapter_code": ch.chapter_code,
                "title_en": ch.title_en,
                "title_np": ch.title_np,
                "category": ch.category,
                "subtopics": ch.subtopics,
                "learning_objectives": ch.learning_objectives,
                "prerequisites": ch.prerequisites,
                "assessment_categories": ch.assessment_categories,
                "official_source": ch.official_source,
                "source_year": ch.source_year,
                "summary": ch.summary,
                "lesson_count": len(les_ids),
                "completed_lessons": done,
                "lesson_ids": les_ids,
            })
        result.append({
            "id": u.id,
            "grade": u.grade,
            "category": u.category,
            "subject": u.subject,
            "unit_number": u.unit_number,
            "title_en": u.title_en,
            "title_np": u.title_np,
            "working_hours": u.working_hours,
            "exam_marks_total": u.exam_marks_total,
            "exam_marks_obj": u.exam_marks_obj,
            "exam_marks_wca": u.exam_marks_wca,
            "exam_marks_cca": u.exam_marks_cca,
            "textbook_start_page": u.textbook_start_page,
            "official_source": u.official_source,
            "source_year": u.source_year,
            "description": u.description,
            "chapters": chapters_out,
        })
    return result


@router.get("/spec-grid")
def get_specification_grid():
    return SPECIFICATION_GRID_2082


@router.get("/report")
def get_curriculum_research_report():
    report_path = ROOT_DIR / "CURRICULUM_SOURCES.md"
    markdown_text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    return {
        "spec_grid": SPECIFICATION_GRID_2082,
        "report_markdown": markdown_text,
    }


@router.get("/chapters/{chapter_id}")
def get_chapter(chapter_id: str, db: Session = Depends(get_db)):
    stmt = (
        select(CurriculumChapter)
        .options(selectinload(CurriculumChapter.lessons), selectinload(CurriculumChapter.unit))
        .where(CurriculumChapter.id == chapter_id)
    )
    ch = db.scalars(stmt).first()
    if not ch:
        raise HTTPException(status_code=404, detail="Chapter not found")

    prog_map = {
        p.lesson_id: p
        for p in db.scalars(select(LessonProgress).where(LessonProgress.chapter_id == chapter_id)).all()
    }
    return {
        "id": ch.id,
        "unit_id": ch.unit_id,
        "unit_title_en": ch.unit.title_en if ch.unit else "",
        "unit_title_np": ch.unit.title_np if ch.unit else "",
        "chapter_code": ch.chapter_code,
        "title_en": ch.title_en,
        "title_np": ch.title_np,
        "category": ch.category,
        "subtopics": ch.subtopics,
        "learning_objectives": ch.learning_objectives,
        "prerequisites": ch.prerequisites,
        "assessment_categories": ch.assessment_categories,
        "official_source": ch.official_source,
        "source_year": ch.source_year,
        "summary": ch.summary,
        "lessons": [
            {
                "id": l.id,
                "order_index": l.order_index,
                "subtopic_name": l.subtopic_name,
                "title_en": l.title_en,
                "title_np": l.title_np,
                "completed": bool(prog_map.get(l.id) and prog_map[l.id].completed),
                "time_spent_seconds": prog_map[l.id].time_spent_seconds if l.id in prog_map else 0,
            }
            for l in ch.lessons
        ],
    }


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: str, db: Session = Depends(get_db)):
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    chapter = db.get(CurriculumChapter, lesson.chapter_id)
    prog = db.get(LessonProgress, lesson_id)
    now = datetime.now(timezone.utc)
    if not prog:
        prog = LessonProgress(lesson_id=lesson_id, chapter_id=lesson.chapter_id, completed=False, last_visited_at=now)
        db.add(prog)
    else:
        prog.last_visited_at = now
    db.commit()

    return {
        "id": lesson.id,
        "chapter_id": lesson.chapter_id,
        "chapter_code": chapter.chapter_code if chapter else "",
        "chapter_title_en": chapter.title_en if chapter else "",
        "chapter_title_np": chapter.title_np if chapter else "",
        "order_index": lesson.order_index,
        "subtopic_name": lesson.subtopic_name,
        "title_en": lesson.title_en,
        "title_np": lesson.title_np,
        "introduction": lesson.introduction,
        "learning_objectives": lesson.learning_objectives,
        "prerequisites": lesson.prerequisites,
        "basics_explanation": lesson.basics_explanation,
        "definitions": lesson.definitions,
        "formulas": lesson.formulas,
        "worked_examples": lesson.worked_examples,
        "visual_config": lesson.visual_config,
        "common_mistakes": lesson.common_mistakes,
        "practice_questions": lesson.practice_questions,
        "revision_summary": lesson.revision_summary,
        "nepali_glossary": lesson.nepali_glossary,
        "official_source": lesson.official_source,
        "source_year": lesson.source_year,
        "completed": prog.completed,
        "time_spent_seconds": prog.time_spent_seconds,
    }


@router.post("/lessons/{lesson_id}/complete")
def mark_lesson_complete(lesson_id: str, payload: LessonCompleteRequest, db: Session = Depends(get_db)):
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    now = datetime.now(timezone.utc)
    prog = db.get(LessonProgress, lesson_id)
    if not prog:
        prog = LessonProgress(
            lesson_id=lesson_id,
            chapter_id=lesson.chapter_id,
            completed=payload.completed,
            time_spent_seconds=max(0, payload.time_spent_seconds),
            last_visited_at=now,
            completed_at=now if payload.completed else None,
        )
        db.add(prog)
    else:
        prog.completed = payload.completed
        prog.time_spent_seconds += max(0, payload.time_spent_seconds)
        prog.last_visited_at = now
        prog.completed_at = now if payload.completed else None

    if payload.completed:
        db.add(
            StudyActivity(
                activity_date=now.strftime("%Y-%m-%d"),
                activity_type="lesson",
                chapter_id=lesson.chapter_id,
                duration_seconds=max(60, payload.time_spent_seconds),
                questions_count=0,
                correct_count=0,
            )
        )
    db.commit()
    return {
        "lesson_id": lesson_id,
        "completed": prog.completed,
        "time_spent_seconds": prog.time_spent_seconds,
        "completed_at": prog.completed_at,
    }
