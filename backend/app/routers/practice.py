import uuid
from collections import Counter
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..engines.math_verifier import verify_answer
from ..engines.question_generator import generate_questions
from ..engines.solution_inspector import inspect_solution
from ..models import (
    AppSetting,
    AttemptRecord,
    ExamAttempt,
    LessonProgress,
    MistakeEntry,
    PracticeSession,
    Question,
    StudyActivity,
)
from ..schemas import ExamSubmitRequest, PracticeStartRequest, PracticeSubmitRequest
from .questions import serialize_question

router = APIRouter(tags=["practice_and_exams"])


@router.post("/api/practice/start")
def start_practice_session(req: PracticeStartRequest, db: Session = Depends(get_db)):
    mode = req.mode
    selected_questions: list[Question] = []

    if mode == "weakness":
        # Pick chapters with the most unresolved mistakes
        open_mistakes = db.scalars(
            select(MistakeEntry).where(MistakeEntry.resolved == False)  # noqa: E712
        ).all()
        if open_mistakes:
            weak_chapters = [ch for ch, _ in Counter(m.chapter_id for m in open_mistakes).most_common(3)]
            for idx in range(req.count):
                ch = weak_chapters[idx % len(weak_chapters)]
                gen = generate_questions(chapter_id=ch, difficulty=req.difficulty or 3, count=1, question_type=req.question_type)
                q = Question(**gen[0])
                db.add(q)
                selected_questions.append(q)
        else:
            # Fallback if no mistakes yet: generate balanced diagnostic set
            gen = generate_questions(chapter_id=req.chapter_id, difficulty=req.difficulty or 2, count=req.count, question_type=req.question_type)
            for item in gen:
                q = Question(**item)
                db.add(q)
                selected_questions.append(q)
    elif mode == "revision":
        # Pick from chapters the student has actually studied (completed lessons or prior attempts)
        studied_ch = set(
            db.scalars(select(LessonProgress.chapter_id).where(LessonProgress.completed == True)).all()  # noqa: E712
        )
        studied_ch.update(db.scalars(select(AttemptRecord.chapter_id)).all())
        studied_list = [c for c in studied_ch if c.startswith("ch-")]
        if studied_list:
            for idx in range(req.count):
                ch = studied_list[idx % len(studied_list)]
                gen = generate_questions(chapter_id=ch, difficulty=req.difficulty or 3, count=1, question_type=req.question_type)
                q = Question(**gen[0])
                db.add(q)
                selected_questions.append(q)
        else:
            gen = generate_questions(chapter_id=req.chapter_id, difficulty=req.difficulty or 2, count=req.count, question_type=req.question_type)
            for item in gen:
                q = Question(**item)
                db.add(q)
                selected_questions.append(q)
    else:
        # Guided, Independent, Step-by-Step, Timed: mix curated matching questions + freshly generated verified questions
        stmt = select(Question)
        if req.chapter_id:
            stmt = stmt.where(Question.chapter_id == req.chapter_id)
        if req.difficulty is not None:
            stmt = stmt.where(Question.difficulty == req.difficulty)
        if req.question_type and req.question_type != "mixed":
            stmt = stmt.where(Question.question_type == req.question_type)
        existing = db.scalars(stmt.limit(req.count)).all()
        selected_questions.extend(existing)

        remaining = req.count - len(selected_questions)
        if remaining > 0:
            gen = generate_questions(
                chapter_id=req.chapter_id,
                difficulty=req.difficulty,
                count=remaining,
                question_type=req.question_type,
            )
            for item in gen:
                q = Question(**item)
                db.add(q)
                selected_questions.append(q)

    db.flush()
    max_marks = sum(q.marks for q in selected_questions)
    time_limit = req.time_limit_seconds if req.time_limit_seconds is not None else (req.count * 180 if mode == "timed" else None)

    session = PracticeSession(
        id=f"prac-{uuid.uuid4().hex[:10]}",
        mode=mode,
        chapter_id=req.chapter_id,
        subtopic=req.subtopic,
        difficulty=req.difficulty,
        question_ids=[q.id for q in selected_questions],
        total_questions=len(selected_questions),
        correct_count=0,
        score_marks=0.0,
        max_marks=float(max_marks),
        time_limit_seconds=time_limit,
        elapsed_seconds=0,
        status="active",
    )
    db.add(session)
    db.commit()

    return {
        "session_id": session.id,
        "mode": session.mode,
        "total_questions": session.total_questions,
        "max_marks": session.max_marks,
        "time_limit_seconds": session.time_limit_seconds,
        "questions": [serialize_question(q) for q in selected_questions],
    }


@router.post("/api/practice/{session_id}/submit")
async def submit_practice_answer(
    session_id: str,
    req: PracticeSubmitRequest,
    db: Session = Depends(get_db),
):
    session = db.get(PracticeSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Practice session not found")
    q = db.get(Question, req.question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")

    prefs = db.get(AppSetting, "preferences")
    provider_override = (prefs.value or {}).get("ai_provider_override") if prefs else None

    q_dict = serialize_question(q)
    if req.typed_steps:
        inspection = await inspect_solution(
            question=q_dict,
            typed_steps=req.typed_steps,
            final_answer=req.student_answer,
            canvas_pages=[],
            ocr_transcription=[],
            provider_override=provider_override,
        )
        is_correct = bool(inspection["is_correct"])
        reasoning_status = inspection["reasoning_status"]
        marks_awarded = float(inspection["marks_awarded"])
        error_categories = inspection.get("error_categories", [])
        feedback = inspection["overall_assessment"]
    else:
        v = verify_answer(
            req.student_answer,
            q.correct_answer,
            verifier_type=q.verifier_type,
            accepted_equivalents=q.accepted_equivalents,
        )
        is_correct = v.is_equivalent
        reasoning_status = "completely_correct" if is_correct else "incorrect"
        marks_awarded = float(q.marks) if is_correct else 0.0
        error_categories = [v.error_category] if (not is_correct and v.error_category) else []
        feedback = v.details
        inspection = {
            "overall_assessment": v.details,
            "final_verified_answer": q.correct_answer,
            "is_correct": is_correct,
            "reasoning_status": reasoning_status,
            "verifier_used": v.verifier_used,
            "error_categories": error_categories,
        }

    now = datetime.now(timezone.utc)
    attempt = AttemptRecord(
        id=f"att-{uuid.uuid4().hex[:10]}",
        session_id=session.id,
        question_id=q.id,
        workspace_id=req.workspace_id,
        chapter_id=q.chapter_id,
        subtopic=q.subtopic,
        student_answer=req.student_answer,
        is_correct=is_correct,
        reasoning_status=reasoning_status,
        marks_awarded=marks_awarded,
        max_marks=float(q.marks),
        time_taken_seconds=max(0, req.time_taken_seconds),
        error_categories=error_categories,
    )
    db.add(attempt)

    # Update session aggregate
    session.elapsed_seconds += max(0, req.time_taken_seconds)
    session_attempts = db.scalars(select(AttemptRecord).where(AttemptRecord.session_id == session.id)).all()
    latest_by_q = {a.question_id: a for a in session_attempts}
    latest_by_q[q.id] = attempt
    session.correct_count = sum(1 for a in latest_by_q.values() if a.is_correct)
    session.score_marks = sum(a.marks_awarded for a in latest_by_q.values())
    if len(latest_by_q) >= session.total_questions:
        session.status = "completed"
        session.completed_at = now

    db.add(
        StudyActivity(
            activity_date=now.strftime("%Y-%m-%d"),
            activity_type="practice",
            chapter_id=q.chapter_id,
            duration_seconds=max(15, req.time_taken_seconds),
            questions_count=1,
            correct_count=1 if is_correct else 0,
        )
    )

    if not is_correct:
        existing_m = db.scalars(
            select(MistakeEntry).where(MistakeEntry.question_id == q.id, MistakeEntry.resolved == False)  # noqa: E712
        ).first()
        err_cat = (error_categories or ["Calculation errors"])[0]
        if existing_m:
            existing_m.previous_attempts += 1
            existing_m.student_answer = req.student_answer
            existing_m.incorrect_working = req.typed_steps
            existing_m.error_category = err_cat
            existing_m.explanation = feedback
            existing_m.updated_at = now
        else:
            db.add(
                MistakeEntry(
                    id=f"mst-{uuid.uuid4().hex[:10]}",
                    question_id=q.id,
                    workspace_id=req.workspace_id,
                    chapter_id=q.chapter_id,
                    subtopic=q.subtopic,
                    original_question=q.prompt_en,
                    student_answer=req.student_answer or "(blank)",
                    incorrect_working=req.typed_steps,
                    correct_working=q.verified_solution_steps,
                    explanation=feedback,
                    error_category=err_cat,
                    previous_attempts=1,
                    resolved=False,
                )
            )
    else:
        for m in db.scalars(select(MistakeEntry).where(MistakeEntry.question_id == q.id, MistakeEntry.resolved == False)).all():  # noqa: E712
            m.resolved = True
            m.updated_at = now

    db.commit()
    return {
        "attempt_id": attempt.id,
        "is_correct": is_correct,
        "reasoning_status": reasoning_status,
        "marks_awarded": marks_awarded,
        "max_marks": float(q.marks),
        "correct_answer": q.correct_answer,
        "verified_solution_steps": q.verified_solution_steps,
        "inspection": inspection,
        "session_progress": {
            "answered": len(latest_by_q),
            "total": session.total_questions,
            "correct_count": session.correct_count,
            "score_marks": session.score_marks,
            "max_marks": session.max_marks,
            "status": session.status,
        },
    }


@router.get("/api/practice/sessions")
def list_practice_sessions(limit: int = 15, db: Session = Depends(get_db)):
    sessions = db.scalars(select(PracticeSession).order_by(PracticeSession.started_at.desc()).limit(limit)).all()
    return [
        {
            "id": s.id,
            "mode": s.mode,
            "chapter_id": s.chapter_id,
            "total_questions": s.total_questions,
            "correct_count": s.correct_count,
            "score_marks": s.score_marks,
            "max_marks": s.max_marks,
            "elapsed_seconds": s.elapsed_seconds,
            "status": s.status,
            "started_at": s.started_at,
            "completed_at": s.completed_at,
        }
        for s in sessions
    ]


# ==================== EXAMINATION MODE (OFFICIAL CDC 2082 75-MARK GRID) ====================

@router.post("/api/exams/start")
def start_cdc_examination(db: Session = Depends(get_db)):
    """
    Creates a full 75-mark, 3-hour Grade 9 Optional Mathematics examination strictly
    following the verified CDC 2082/04/16 Specification Grid:
      - Group A: 11 Objective MCQs (11 marks)
      - Group B: 12 Within Content Area (WCA) questions (40 marks)
      - Group C: 4 Cross Content Area (CCA) questions (24 marks)
    """
    obj_qs = db.scalars(select(Question).where(Question.exam_group == "OBJ").order_by(Question.id)).all()[:11]
    wca_qs = db.scalars(select(Question).where(Question.exam_group == "WCA").order_by(Question.id)).all()[:12]
    cca_qs = db.scalars(select(Question).where(Question.exam_group == "CCA").order_by(Question.id)).all()[:4]

    all_qs = list(obj_qs) + list(wca_qs) + list(cca_qs)
    full_marks = sum(q.marks for q in all_qs)

    payload = [
        {"group": "A", "title": "Group A: Objective Questions (11 × 1 = 11 Marks)", "questions": [serialize_question(q) for q in obj_qs]},
        {"group": "B", "title": "Group B: Within Content Area – WCA (12 Questions = 40 Marks)", "questions": [serialize_question(q) for q in wca_qs]},
        {"group": "C", "title": "Group C: Cross Content Area – CCA (4 Questions = 24 Marks)", "questions": [serialize_question(q) for q in cca_qs]},
    ]

    exam = ExamAttempt(
        id=f"exam-{uuid.uuid4().hex[:10]}",
        title="Grade 9 Optional Mathematics Examination (CDC 2082/04/16 Spec Grid)",
        spec_grid_version="CDC 2082/04/16 (75 Marks, 3 Hours)",
        full_marks=full_marks,
        time_limit_minutes=180,
        questions_payload=payload,
        responses={},
        status="in_progress",
    )
    db.add(exam)
    db.commit()

    return {
        "id": exam.id,
        "title": exam.title,
        "spec_grid_version": exam.spec_grid_version,
        "full_marks": exam.full_marks,
        "time_limit_minutes": exam.time_limit_minutes,
        "groups": exam.questions_payload,
        "status": exam.status,
        "started_at": exam.started_at,
    }


@router.get("/api/exams")
def list_exams(db: Session = Depends(get_db)):
    exams = db.scalars(select(ExamAttempt).order_by(ExamAttempt.started_at.desc()).limit(20)).all()
    return [
        {
            "id": e.id,
            "title": e.title,
            "spec_grid_version": e.spec_grid_version,
            "full_marks": e.full_marks,
            "marks_obtained": e.marks_obtained,
            "percentage": e.percentage,
            "area_breakdown": e.area_breakdown,
            "status": e.status,
            "started_at": e.started_at,
            "submitted_at": e.submitted_at,
        }
        for e in exams
    ]


@router.get("/api/exams/{exam_id}")
def get_exam(exam_id: str, db: Session = Depends(get_db)):
    e = db.get(ExamAttempt, exam_id)
    if not e:
        raise HTTPException(status_code=404, detail="Exam not found")
    return {
        "id": e.id,
        "title": e.title,
        "spec_grid_version": e.spec_grid_version,
        "full_marks": e.full_marks,
        "time_limit_minutes": e.time_limit_minutes,
        "groups": e.questions_payload,
        "responses": e.responses,
        "marks_obtained": e.marks_obtained,
        "percentage": e.percentage,
        "area_breakdown": e.area_breakdown,
        "grading_report": e.grading_report,
        "status": e.status,
        "started_at": e.started_at,
        "submitted_at": e.submitted_at,
    }


@router.post("/api/exams/{exam_id}/submit")
def submit_cdc_examination(exam_id: str, req: ExamSubmitRequest, db: Session = Depends(get_db)):
    exam = db.get(ExamAttempt, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")

    now = datetime.now(timezone.utc)
    total_obtained = 0.0
    total_possible = 0.0
    area_totals: dict[str, dict[str, float]] = {}
    grading_report: list[dict] = []
    correct_q_count = 0
    total_q_count = 0

    for group in exam.questions_payload:
        for q_data in group["questions"]:
            qid = q_data["id"]
            total_q_count += 1
            max_m = float(q_data["marks"])
            total_possible += max_m
            unit_id = q_data["unit_id"]
            area_totals.setdefault(unit_id, {"obtained": 0.0, "max": 0.0})
            area_totals[unit_id]["max"] += max_m

            resp = req.responses.get(qid, {})
            ans = (resp.get("answer") or "").strip()
            v = verify_answer(
                ans,
                q_data["correct_answer"],
                verifier_type=q_data.get("verifier_type", "sympy_expr"),
                accepted_equivalents=q_data.get("accepted_equivalents", []),
            )
            awarded = max_m if v.is_equivalent else 0.0
            total_obtained += awarded
            area_totals[unit_id]["obtained"] += awarded
            if v.is_equivalent:
                correct_q_count += 1

            grading_report.append({
                "question_id": qid,
                "group": group["group"],
                "chapter_id": q_data["chapter_id"],
                "subtopic": q_data["subtopic"],
                "student_answer": ans,
                "correct_answer": q_data["correct_answer"],
                "is_correct": v.is_equivalent,
                "marks_awarded": awarded,
                "max_marks": max_m,
                "details": v.details,
            })

            # Persist real AttemptRecord & MistakeEntry
            db.add(
                AttemptRecord(
                    id=f"att-{uuid.uuid4().hex[:10]}",
                    question_id=qid,
                    workspace_id=resp.get("workspace_id"),
                    chapter_id=q_data["chapter_id"],
                    subtopic=q_data["subtopic"],
                    student_answer=ans,
                    is_correct=v.is_equivalent,
                    reasoning_status="completely_correct" if v.is_equivalent else "incorrect",
                    marks_awarded=awarded,
                    max_marks=max_m,
                    time_taken_seconds=max(1, req.elapsed_seconds // max(1, total_q_count)),
                    error_categories=[] if v.is_equivalent else [v.error_category or "Calculation errors"],
                )
            )
            if not v.is_equivalent and ans:
                existing_m = db.scalars(
                    select(MistakeEntry).where(MistakeEntry.question_id == qid, MistakeEntry.resolved == False)  # noqa: E712
                ).first()
                if not existing_m:
                    db.add(
                        MistakeEntry(
                            id=f"mst-{uuid.uuid4().hex[:10]}",
                            question_id=qid,
                            chapter_id=q_data["chapter_id"],
                            subtopic=q_data["subtopic"],
                            original_question=q_data["prompt_en"],
                            student_answer=ans,
                            incorrect_working=[],
                            correct_working=q_data.get("verified_solution_steps", []),
                            explanation=v.details,
                            error_category=v.error_category or "Calculation errors",
                            previous_attempts=1,
                            resolved=False,
                        )
                    )

    pct = round((total_obtained / total_possible * 100.0), 1) if total_possible > 0 else 0.0
    exam.responses = req.responses
    exam.marks_obtained = total_obtained
    exam.percentage = pct
    exam.area_breakdown = area_totals
    exam.grading_report = grading_report
    exam.status = "submitted"
    exam.submitted_at = now

    db.add(
        StudyActivity(
            activity_date=now.strftime("%Y-%m-%d"),
            activity_type="exam",
            duration_seconds=max(60, req.elapsed_seconds),
            questions_count=total_q_count,
            correct_count=correct_q_count,
        )
    )
    db.commit()

    return {
        "id": exam.id,
        "marks_obtained": exam.marks_obtained,
        "full_marks": exam.full_marks,
        "percentage": exam.percentage,
        "area_breakdown": exam.area_breakdown,
        "grading_report": exam.grading_report,
        "status": exam.status,
        "submitted_at": exam.submitted_at,
    }
