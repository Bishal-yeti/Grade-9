"""Idempotent database seeder for verified CDC Grade 9 curriculum and curated question bank."""
from __future__ import annotations

from sqlalchemy.orm import Session

from ..models import AppSetting, CurriculumChapter, CurriculumUnit, Lesson, Question
from .curriculum_data import CHAPTERS_SEED, LESSONS_SEED, UNITS_SEED
from .question_bank import CURATED_QUESTIONS_SEED


def seed_database(db: Session) -> dict[str, int]:
    counts = {"units": 0, "chapters": 0, "lessons": 0, "questions": 0}

    for u in UNITS_SEED:
        existing = db.get(CurriculumUnit, u["id"])
        if not existing:
            db.add(CurriculumUnit(**u))
            counts["units"] += 1

    db.flush()

    for ch in CHAPTERS_SEED:
        existing = db.get(CurriculumChapter, ch["id"])
        if not existing:
            db.add(CurriculumChapter(**ch))
            counts["chapters"] += 1

    db.flush()

    for les in LESSONS_SEED:
        existing = db.get(Lesson, les["id"])
        if not existing:
            db.add(Lesson(**les))
            counts["lessons"] += 1

    for q in CURATED_QUESTIONS_SEED:
        existing = db.get(Question, q["id"])
        if not existing:
            db.add(Question(**q))
            counts["questions"] += 1

    if not db.get(AppSetting, "preferences"):
        db.add(
            AppSetting(
                key="preferences",
                value={
                    "theme": "light",
                    "show_nepali_terms": True,
                    "autosave_interval_ms": 2000,
                    "default_paper_style": "grid",
                    "ai_provider_override": None,
                },
            )
        )

    db.commit()
    return counts
