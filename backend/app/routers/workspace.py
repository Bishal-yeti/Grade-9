import io
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as pdf_canvas
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..engines.solution_inspector import inspect_solution
from ..models import (
    AppSetting,
    AttemptRecord,
    CorrectionAnnotation,
    MistakeEntry,
    Question,
    SolutionRevision,
    SolutionWorkspace,
    StudyActivity,
)
from ..schemas import (
    AnnotationUpdateRequest,
    InspectWorkspaceRequest,
    WorkspaceCreateRequest,
    WorkspaceUpdateRequest,
)
from .questions import serialize_question

router = APIRouter(prefix="/api/workspaces", tags=["workspaces"])


def _default_pages() -> list[dict]:
    return [{"page_id": "page-1", "name": "Page 1", "paper_style": "grid", "strokes": [], "objects": []}]


def serialize_workspace(ws: SolutionWorkspace, db: Session) -> dict:
    q_dict = None
    if ws.question_id:
        q = db.get(Question, ws.question_id)
        if q:
            q_dict = serialize_question(q)

    return {
        "id": ws.id,
        "title": ws.title,
        "question_id": ws.question_id,
        "chapter_id": ws.chapter_id,
        "canvas_pages": ws.canvas_pages or _default_pages(),
        "typed_steps": ws.typed_steps or [],
        "ocr_transcription": ws.ocr_transcription or [],
        "final_answer": ws.final_answer or "",
        "last_inspection": ws.last_inspection,
        "status": ws.status,
        "created_at": ws.created_at,
        "updated_at": ws.updated_at,
        "annotations": [
            {
                "id": a.id,
                "workspace_id": a.workspace_id,
                "target_type": a.target_type,
                "target_id": a.target_id,
                "severity": a.severity,
                "error_category": a.error_category,
                "original_expression": a.original_expression,
                "suggested_expression": a.suggested_expression,
                "comment": a.comment,
                "bbox": a.bbox,
                "status": a.status,
                "student_edited_expression": a.student_edited_expression,
                "created_at": a.created_at,
            }
            for a in ws.annotations
        ],
        "revisions": [
            {
                "id": r.id,
                "revision_number": r.revision_number,
                "snapshot_type": r.snapshot_type,
                "typed_steps_snapshot": r.typed_steps_snapshot,
                "final_answer_snapshot": r.final_answer_snapshot,
                "inspection_snapshot": r.inspection_snapshot,
                "created_at": r.created_at,
            }
            for r in ws.revisions[:20]
        ],
        "question": q_dict,
    }


def _create_revision(db: Session, ws: SolutionWorkspace, snapshot_type: str) -> SolutionRevision:
    next_rev = (max((r.revision_number for r in ws.revisions), default=0)) + 1
    rev = SolutionRevision(
        id=f"rev-{uuid.uuid4().hex[:10]}",
        workspace_id=ws.id,
        revision_number=next_rev,
        snapshot_type=snapshot_type,
        typed_steps_snapshot=list(ws.typed_steps or []),
        canvas_pages_snapshot=list(ws.canvas_pages or []),
        final_answer_snapshot=ws.final_answer or "",
        inspection_snapshot=ws.last_inspection,
    )
    db.add(rev)
    return rev


@router.get("")
def list_workspaces(db: Session = Depends(get_db)):
    stmt = select(SolutionWorkspace).order_by(SolutionWorkspace.updated_at.desc())
    items = db.scalars(stmt).all()
    return [
        {
            "id": w.id,
            "title": w.title,
            "question_id": w.question_id,
            "chapter_id": w.chapter_id,
            "status": w.status,
            "page_count": len(w.canvas_pages or []),
            "step_count": len(w.typed_steps or []),
            "final_answer": w.final_answer,
            "updated_at": w.updated_at,
            "created_at": w.created_at,
        }
        for w in items
    ]


@router.post("")
def create_workspace(req: WorkspaceCreateRequest, db: Session = Depends(get_db)):
    title = req.title or "Untitled Mathematics Notebook"
    chapter_id = req.chapter_id
    if req.question_id:
        q = db.get(Question, req.question_id)
        if q:
            title = req.title or f"Solution: {q.subtopic[:60]}"
            chapter_id = chapter_id or q.chapter_id

    ws = SolutionWorkspace(
        id=f"ws-{uuid.uuid4().hex[:10]}",
        title=title,
        question_id=req.question_id,
        chapter_id=chapter_id,
        canvas_pages=_default_pages(),
        typed_steps=[],
        ocr_transcription=[],
        final_answer="",
        status="in_progress",
    )
    db.add(ws)
    db.commit()
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == ws.id)
    ).first()
    return serialize_workspace(ws, db)


@router.post("/for-question/{question_id}")
def get_or_create_question_workspace(question_id: str, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    existing = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.question_id == question_id)
        .order_by(SolutionWorkspace.updated_at.desc())
    ).first()
    if existing:
        return serialize_workspace(existing, db)

    ws = SolutionWorkspace(
        id=f"ws-{uuid.uuid4().hex[:10]}",
        title=f"{q.subtopic[:55]} ({q.marks}m)",
        question_id=q.id,
        chapter_id=q.chapter_id,
        canvas_pages=_default_pages(),
        typed_steps=[],
        ocr_transcription=[],
        final_answer="",
        status="in_progress",
    )
    db.add(ws)
    db.commit()
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == ws.id)
    ).first()
    return serialize_workspace(ws, db)


@router.get("/{workspace_id}")
def get_workspace(workspace_id: str, db: Session = Depends(get_db)):
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return serialize_workspace(ws, db)


@router.put("/{workspace_id}")
def update_workspace(workspace_id: str, req: WorkspaceUpdateRequest, db: Session = Depends(get_db)):
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")

    if req.title is not None:
        ws.title = req.title
    if req.canvas_pages is not None:
        ws.canvas_pages = req.canvas_pages
    if req.typed_steps is not None:
        ws.typed_steps = req.typed_steps
    if req.ocr_transcription is not None:
        ws.ocr_transcription = req.ocr_transcription
    if req.final_answer is not None:
        ws.final_answer = req.final_answer
    ws.updated_at = datetime.now(timezone.utc)

    if req.create_revision:
        _create_revision(db, ws, "save")

    db.commit()
    db.expire_all()
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    return serialize_workspace(ws, db)


@router.delete("/{workspace_id}")
def delete_workspace(workspace_id: str, db: Session = Depends(get_db)):
    ws = db.get(SolutionWorkspace, workspace_id)
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")
    db.delete(ws)
    db.commit()
    return {"deleted": True, "id": workspace_id}


@router.post("/{workspace_id}/inspect")
async def inspect_workspace_solution(
    workspace_id: str,
    req: InspectWorkspaceRequest,
    db: Session = Depends(get_db),
):
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")

    question_obj = db.get(Question, ws.question_id) if ws.question_id else None
    question_dict = serialize_question(question_obj) if question_obj else None

    prefs = db.get(AppSetting, "preferences")
    provider_override = (prefs.value or {}).get("ai_provider_override") if prefs else None

    inspection = await inspect_solution(
        question=question_dict,
        typed_steps=ws.typed_steps or [],
        final_answer=ws.final_answer or "",
        canvas_pages=ws.canvas_pages or [],
        ocr_transcription=ws.ocr_transcription or [],
        provider_override=provider_override,
    )

    # Clear old pending annotations and persist new direct annotations
    for old in list(ws.annotations):
        db.delete(old)
    db.flush()

    for ann in inspection.get("annotations", []):
        db.add(
            CorrectionAnnotation(
                id=ann["id"],
                workspace_id=ws.id,
                target_type=ann["target_type"],
                target_id=ann["target_id"],
                severity=ann["severity"],
                error_category=ann.get("error_category", ""),
                original_expression=ann.get("original_expression", ""),
                suggested_expression=ann.get("suggested_expression", ""),
                comment=ann["comment"],
                bbox=ann.get("bbox"),
                status="pending",
            )
        )

    ws.last_inspection = inspection
    ws.ocr_transcription = inspection.get("ocr_review", ws.ocr_transcription or [])
    ws.status = "mastered" if inspection.get("is_correct") else "checked"
    ws.updated_at = datetime.now(timezone.utc)
    _create_revision(db, ws, "check")

    # Record attempt & mistake entry if linked to a question
    if question_obj and req.record_attempt:
        now = datetime.now(timezone.utc)
        attempt = AttemptRecord(
            id=f"att-{uuid.uuid4().hex[:10]}",
            question_id=question_obj.id,
            workspace_id=ws.id,
            chapter_id=question_obj.chapter_id,
            subtopic=question_obj.subtopic,
            student_answer=ws.final_answer or "",
            is_correct=bool(inspection["is_correct"]),
            reasoning_status=inspection["reasoning_status"],
            marks_awarded=float(inspection["marks_awarded"]),
            max_marks=float(inspection["max_marks"]),
            time_taken_seconds=max(0, req.time_taken_seconds),
            error_categories=inspection.get("error_categories", []),
        )
        db.add(attempt)
        db.add(
            StudyActivity(
                activity_date=now.strftime("%Y-%m-%d"),
                activity_type="workspace",
                chapter_id=question_obj.chapter_id,
                duration_seconds=max(30, req.time_taken_seconds),
                questions_count=1,
                correct_count=1 if inspection["is_correct"] else 0,
            )
        )

        if not inspection["is_correct"]:
            existing_mistake = db.scalars(
                select(MistakeEntry).where(
                    MistakeEntry.question_id == question_obj.id,
                    MistakeEntry.resolved == False,  # noqa: E712
                )
            ).first()
            primary_cat = (inspection.get("error_categories") or ["Calculation errors"])[0]
            if existing_mistake:
                existing_mistake.previous_attempts += 1
                existing_mistake.student_answer = ws.final_answer or ""
                existing_mistake.incorrect_working = ws.typed_steps or []
                existing_mistake.error_category = primary_cat
                existing_mistake.explanation = inspection["overall_assessment"]
                existing_mistake.updated_at = now
            else:
                db.add(
                    MistakeEntry(
                        id=f"mst-{uuid.uuid4().hex[:10]}",
                        question_id=question_obj.id,
                        workspace_id=ws.id,
                        chapter_id=question_obj.chapter_id,
                        subtopic=question_obj.subtopic,
                        original_question=question_obj.prompt_en,
                        student_answer=ws.final_answer or "(blank)",
                        incorrect_working=ws.typed_steps or [],
                        correct_working=question_obj.verified_solution_steps,
                        explanation=inspection["overall_assessment"],
                        error_category=primary_cat,
                        previous_attempts=1,
                        resolved=False,
                    )
                )
        else:
            # Resolve open mistakes on this question when solved completely correctly
            open_mistakes = db.scalars(
                select(MistakeEntry).where(
                    MistakeEntry.question_id == question_obj.id,
                    MistakeEntry.resolved == False,  # noqa: E712
                )
            ).all()
            for m in open_mistakes:
                m.resolved = True
                m.updated_at = now

    db.commit()
    db.expire_all()
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    return serialize_workspace(ws, db)


@router.patch("/{workspace_id}/annotations/{annotation_id}")
def update_annotation(
    workspace_id: str,
    annotation_id: str,
    req: AnnotationUpdateRequest,
    db: Session = Depends(get_db),
):
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")

    ann = next((a for a in ws.annotations if a.id == annotation_id), None)
    if not ann:
        raise HTTPException(status_code=404, detail="Annotation not found")

    ann.status = req.status
    if req.student_edited_expression is not None:
        ann.student_edited_expression = req.student_edited_expression

    # If accepted, preserve original in revision history before updating the step / final answer
    if req.status == "accepted":
        _create_revision(db, ws, "accept_correction")
        replacement = (req.student_edited_expression or ann.suggested_expression or "").strip()
        if replacement:
            updated_steps = []
            matched_step = False
            for step in (ws.typed_steps or []):
                step_copy = dict(step)
                if step_copy.get("id") == ann.target_id:
                    step_copy["expression"] = replacement
                    step_copy["equation_latex"] = replacement
                    matched_step = True
                updated_steps.append(step_copy)
            if matched_step:
                ws.typed_steps = updated_steps
            if ann.target_id == "final_answer":
                ws.final_answer = replacement
        ws.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.expire_all()
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations), selectinload(SolutionWorkspace.revisions))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    return serialize_workspace(ws, db)


@router.get("/{workspace_id}/export-pdf")
def export_workspace_pdf(workspace_id: str, db: Session = Depends(get_db)):
    ws = db.scalars(
        select(SolutionWorkspace)
        .options(selectinload(SolutionWorkspace.annotations))
        .where(SolutionWorkspace.id == workspace_id)
    ).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")

    question_obj = db.get(Question, ws.question_id) if ws.question_id else None
    buf = io.BytesIO()
    c = pdf_canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Header
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 15)
    c.drawString(40, height - 45, "YETI MATH LAB - Nepal Grade 9 Optional Mathematics")
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(40, height - 62, f"Workspace: {ws.title[:80]}  |  Exported: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    c.line(40, height - 70, width - 40, height - 70)

    y = height - 95

    # Question Section
    if question_obj:
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(colors.HexColor("#0f766e"))
        c.drawString(40, y, f"Question ({question_obj.marks} Marks - {question_obj.subtopic[:60]}):")
        y -= 18
        c.setFont("Helvetica", 10)
        c.setFillColor(colors.black)
        prompt_text = question_obj.prompt_en.replace("$", "")
        for chunk_start in range(0, len(prompt_text), 88):
            c.drawString(45, y, prompt_text[chunk_start:chunk_start + 88])
            y -= 14
        y -= 8

    # Typed Solution Steps
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.drawString(40, y, "Typed Solution Steps:")
    y -= 18
    c.setFont("Helvetica", 10)
    steps = ws.typed_steps or []
    if not steps:
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawString(48, y, "(No typed steps recorded)")
        y -= 16
    else:
        for idx, step in enumerate(steps, 1):
            expr = step.get("equation_latex") or step.get("expression") or ""
            expl = step.get("explanation") or ""
            c.setFillColor(colors.black)
            c.drawString(48, y, f"Step {idx}: {expr[:75]}")
            y -= 14
            if expl:
                c.setFillColor(colors.HexColor("#475569"))
                c.drawString(62, y, f"Note: {expl[:80]}")
                y -= 14
            if y < 120:
                c.showPage()
                y = height - 50

    # Final Answer & Inspection
    y -= 6
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor("#0f766e"))
    c.drawString(40, y, f"Final Answer: {ws.final_answer or '(none)'}")
    y -= 20

    if ws.last_inspection:
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.drawString(40, y, f"Inspection Verdict ({ws.last_inspection.get('reasoning_status', '')}):")
        y -= 14
        c.setFont("Helvetica", 9)
        summary = (ws.last_inspection.get("overall_assessment") or "")[:240]
        for chunk_start in range(0, len(summary), 95):
            c.drawString(48, y, summary[chunk_start:chunk_start + 95])
            y -= 13

    # Render each handwritten canvas page onto its own PDF page
    for page in (ws.canvas_pages or []):
        strokes = page.get("strokes", [])
        objects = page.get("objects", [])
        if not strokes and not objects:
            continue
        c.showPage()
        c.setFont("Helvetica-Bold", 12)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.drawString(40, height - 45, f"Handwritten Canvas - {page.get('name', page.get('page_id', 'Page'))}")
        # Draw canvas frame
        frame_x, frame_y, frame_w, frame_h = 40, 80, width - 80, height - 150
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.rect(frame_x, frame_y, frame_w, frame_h)

        # Map 900x600 virtual canvas coordinates into PDF frame
        sx = frame_w / 900.0
        sy = frame_h / 600.0
        for st in strokes:
            if st.get("tool") == "eraser":
                continue
            pts = st.get("points", [])
            if len(pts) < 4:
                continue
            try:
                c.setStrokeColor(colors.HexColor(st.get("color", "#0f172a")))
            except Exception:
                c.setStrokeColor(colors.black)
            c.setLineWidth(max(0.8, float(st.get("strokeWidth", 2)) * 0.6))
            path = c.beginPath()
            path.moveTo(frame_x + pts[0] * sx, frame_y + frame_h - pts[1] * sy)
            for k in range(2, len(pts) - 1, 2):
                path.lineTo(frame_x + pts[k] * sx, frame_y + frame_h - pts[k + 1] * sy)
            c.drawPath(path, stroke=1, fill=0)

        for obj in objects:
            if obj.get("type") == "text" and obj.get("text"):
                c.setFillColor(colors.HexColor(obj.get("color", "#0f172a")))
                c.setFont("Helvetica", 10)
                c.drawString(frame_x + float(obj.get("x", 20)) * sx, frame_y + frame_h - float(obj.get("y", 20)) * sy, str(obj["text"]))

    c.save()
    buf.seek(0)
    filename = f"yeti-math-workspace-{workspace_id}.pdf"
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
