from collections import Counter
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CurriculumChapter, MistakeEntry

router = APIRouter(prefix="/api/mistakes", tags=["mistakes"])


@router.get("")
def list_mistakes(
    chapter_id: str | None = None,
    error_category: str | None = None,
    include_resolved: bool = True,
    db: Session = Depends(get_db),
):
    stmt = select(MistakeEntry).order_by(MistakeEntry.updated_at.desc())
    if chapter_id:
        stmt = stmt.where(MistakeEntry.chapter_id == chapter_id)
    if error_category:
        stmt = stmt.where(MistakeEntry.error_category == error_category)
    if not include_resolved:
        stmt = stmt.where(MistakeEntry.resolved == False)  # noqa: E712

    rows = db.scalars(stmt).all()
    chapters = {c.id: c for c in db.scalars(select(CurriculumChapter)).all()}

    # Recurring error detection
    open_rows = [r for r in rows if not r.resolved]
    category_counts = Counter(r.error_category for r in open_rows)
    chapter_counts = Counter(r.chapter_id for r in open_rows)

    recurring_alerts = []
    for cat, cnt in category_counts.most_common(3):
        if cnt >= 2:
            recurring_alerts.append({
                "type": "error_category",
                "label": cat,
                "count": cnt,
                "recommendation": f"Recurring '{cat}' detected ({cnt} open mistakes). Launch Weakness Practice to target this pattern.",
            })
    for ch_id, cnt in chapter_counts.most_common(3):
        if cnt >= 2:
            ch = chapters.get(ch_id)
            recurring_alerts.append({
                "type": "chapter",
                "chapter_id": ch_id,
                "label": f"{ch.chapter_code} {ch.title_en}" if ch else ch_id,
                "count": cnt,
                "recommendation": f"Multiple mistakes in {ch.title_en if ch else ch_id}. Review its worked examples and practice 5 targeted problems.",
            })

    return {
        "total_open": len(open_rows),
        "total_all": len(rows),
        "category_breakdown": dict(category_counts),
        "recurring_alerts": recurring_alerts,
        "entries": [
            {
                "id": m.id,
                "question_id": m.question_id,
                "workspace_id": m.workspace_id,
                "chapter_id": m.chapter_id,
                "chapter_title": f"{chapters[m.chapter_id].chapter_code} {chapters[m.chapter_id].title_en}" if m.chapter_id in chapters else m.chapter_id,
                "subtopic": m.subtopic,
                "original_question": m.original_question,
                "student_answer": m.student_answer,
                "incorrect_working": m.incorrect_working,
                "correct_working": m.correct_working,
                "explanation": m.explanation,
                "error_category": m.error_category,
                "previous_attempts": m.previous_attempts,
                "resolved": m.resolved,
                "created_at": m.created_at,
                "updated_at": m.updated_at,
            }
            for m in rows
        ],
    }


@router.patch("/{mistake_id}/resolve")
def toggle_mistake_resolved(mistake_id: str, payload: dict, db: Session = Depends(get_db)):
    m = db.get(MistakeEntry, mistake_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mistake entry not found")
    m.resolved = bool(payload.get("resolved", True))
    m.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"id": m.id, "resolved": m.resolved}
