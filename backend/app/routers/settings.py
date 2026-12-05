from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..engines.ai_provider import AIProviderService
from ..models import (
    AppSetting,
    AttemptRecord,
    CorrectionAnnotation,
    ExamAttempt,
    LessonProgress,
    MistakeEntry,
    PracticeSession,
    SolutionRevision,
    SolutionWorkspace,
    StudyActivity,
)
from ..schemas import SettingsUpdateRequest

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("")
def get_settings_and_status(db: Session = Depends(get_db)):
    row = db.get(AppSetting, "preferences")
    prefs = row.value if row else {
        "theme": "light",
        "show_nepali_terms": True,
        "autosave_interval_ms": 2000,
        "default_paper_style": "grid",
        "ai_provider_override": None,
    }
    ai_status = AIProviderService(provider_override=prefs.get("ai_provider_override")).get_status()
    return {
        "preferences": prefs,
        "ai_provider": {
            "active_provider": ai_status.active_provider,
            "mode": ai_status.mode,
            "configured": ai_status.configured,
            "model": ai_status.model,
            "vision_ocr_available": ai_status.vision_ocr_available,
            "notice": ai_status.notice,
        },
        "privacy_notice": "All handwritten workspaces, solution revisions, progress, and mistakes are stored strictly locally in your database. No data leaves your device unless you explicitly configure an external AI provider in .env.",
    }


@router.put("")
def update_settings(req: SettingsUpdateRequest, db: Session = Depends(get_db)):
    row = db.get(AppSetting, "preferences")
    prefs = dict(row.value) if row else {
        "theme": "light",
        "show_nepali_terms": True,
        "autosave_interval_ms": 2000,
        "default_paper_style": "grid",
        "ai_provider_override": None,
    }
    if req.theme is not None:
        prefs["theme"] = req.theme
    if req.show_nepali_terms is not None:
        prefs["show_nepali_terms"] = req.show_nepali_terms
    if req.autosave_interval_ms is not None:
        prefs["autosave_interval_ms"] = req.autosave_interval_ms
    if req.default_paper_style is not None:
        prefs["default_paper_style"] = req.default_paper_style
    if req.ai_provider_override is not None:
        prefs["ai_provider_override"] = req.ai_provider_override or None

    if not row:
        row = AppSetting(key="preferences", value=prefs)
        db.add(row)
    else:
        row.value = prefs
        row.updated_at = datetime.now(timezone.utc)
    db.commit()
    return get_settings_and_status(db)


@router.get("/export-data")
def export_personal_study_data(db: Session = Depends(get_db)):
    """Exports all personal study data as a portable JSON backup."""
    workspaces = db.scalars(select(SolutionWorkspace)).all()
    lesson_progress = db.scalars(select(LessonProgress)).all()
    attempts = db.scalars(select(AttemptRecord)).all()
    mistakes = db.scalars(select(MistakeEntry)).all()
    exams = db.scalars(select(ExamAttempt)).all()
    prefs = db.get(AppSetting, "preferences")

    return {
        "schema_version": "1.0",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "preferences": prefs.value if prefs else {},
        "lesson_progress": [
            {
                "lesson_id": lp.lesson_id,
                "chapter_id": lp.chapter_id,
                "completed": lp.completed,
                "time_spent_seconds": lp.time_spent_seconds,
            }
            for lp in lesson_progress
        ],
        "workspaces": [
            {
                "id": w.id,
                "title": w.title,
                "question_id": w.question_id,
                "chapter_id": w.chapter_id,
                "canvas_pages": w.canvas_pages,
                "typed_steps": w.typed_steps,
                "ocr_transcription": w.ocr_transcription,
                "final_answer": w.final_answer,
                "status": w.status,
            }
            for w in workspaces
        ],
        "attempts": [
            {
                "id": a.id,
                "question_id": a.question_id,
                "chapter_id": a.chapter_id,
                "subtopic": a.subtopic,
                "student_answer": a.student_answer,
                "is_correct": a.is_correct,
                "reasoning_status": a.reasoning_status,
                "marks_awarded": a.marks_awarded,
                "max_marks": a.max_marks,
                "time_taken_seconds": a.time_taken_seconds,
                "error_categories": a.error_categories,
            }
            for a in attempts
        ],
        "mistakes": [
            {
                "id": m.id,
                "question_id": m.question_id,
                "chapter_id": m.chapter_id,
                "subtopic": m.subtopic,
                "original_question": m.original_question,
                "student_answer": m.student_answer,
                "incorrect_working": m.incorrect_working,
                "correct_working": m.correct_working,
                "explanation": m.explanation,
                "error_category": m.error_category,
                "previous_attempts": m.previous_attempts,
                "resolved": m.resolved,
            }
            for m in mistakes
        ],
        "exams": [
            {
                "id": e.id,
                "title": e.title,
                "full_marks": e.full_marks,
                "marks_obtained": e.marks_obtained,
                "percentage": e.percentage,
                "status": e.status,
            }
            for e in exams
        ],
    }


@router.post("/import-data")
def import_personal_study_data(payload: dict, db: Session = Depends(get_db)):
    """Restores exported JSON study backup cleanly with validation."""
    if not isinstance(payload, dict) or "schema_version" not in payload:
        raise HTTPException(status_code=400, detail="Invalid backup file format: missing schema_version")

    imported = {"lesson_progress": 0, "workspaces": 0, "mistakes": 0}
    if isinstance(payload.get("preferences"), dict):
        row = db.get(AppSetting, "preferences")
        if row:
            row.value = payload["preferences"]
        else:
            db.add(AppSetting(key="preferences", value=payload["preferences"]))

    for lp in payload.get("lesson_progress", []):
        lid = lp.get("lesson_id")
        if not lid:
            continue
        existing = db.get(LessonProgress, lid)
        if existing:
            existing.completed = bool(lp.get("completed", False))
            existing.time_spent_seconds = int(lp.get("time_spent_seconds", 0))
        else:
            db.add(
                LessonProgress(
                    lesson_id=lid,
                    chapter_id=lp.get("chapter_id", ""),
                    completed=bool(lp.get("completed", False)),
                    time_spent_seconds=int(lp.get("time_spent_seconds", 0)),
                )
            )
        imported["lesson_progress"] += 1

    for w in payload.get("workspaces", []):
        wid = w.get("id")
        if not wid:
            continue
        existing = db.get(SolutionWorkspace, wid)
        if existing:
            existing.title = w.get("title", existing.title)
            existing.canvas_pages = w.get("canvas_pages", existing.canvas_pages)
            existing.typed_steps = w.get("typed_steps", existing.typed_steps)
            existing.final_answer = w.get("final_answer", existing.final_answer)
        else:
            db.add(
                SolutionWorkspace(
                    id=wid,
                    title=w.get("title", "Imported Workspace"),
                    question_id=None,  # keep safe against missing generated question IDs
                    chapter_id=w.get("chapter_id"),
                    canvas_pages=w.get("canvas_pages", []),
                    typed_steps=w.get("typed_steps", []),
                    ocr_transcription=w.get("ocr_transcription", []),
                    final_answer=w.get("final_answer", ""),
                    status=w.get("status", "in_progress"),
                )
            )
        imported["workspaces"] += 1

    db.commit()
    return {"restored": True, "counts": imported}


@router.delete("/personal-data")
def delete_personal_study_data(db: Session = Depends(get_db)):
    """Deletes all personal user study history while preserving the official CDC curriculum and question bank."""
    db.execute(delete(CorrectionAnnotation))
    db.execute(delete(SolutionRevision))
    db.execute(delete(AttemptRecord))
    db.execute(delete(MistakeEntry))
    db.execute(delete(PracticeSession))
    db.execute(delete(ExamAttempt))
    db.execute(delete(SolutionWorkspace))
    db.execute(delete(LessonProgress))
    db.execute(delete(StudyActivity))
    db.commit()
    return {"cleared": True, "message": "All personal study history, workspaces, and mistakes have been deleted."}
