from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..engines.math_verifier import symbolic_toolkit, verify_answer, verify_step_transition
from ..engines.question_generator import generate_questions
from ..models import Question
from ..schemas import QuestionGenerateRequest, VerifyExpressionRequest, VerifyStepRequest

router = APIRouter(prefix="/api/questions", tags=["questions"])


def serialize_question(q: Question) -> dict:
    return {
        "id": q.id,
        "chapter_id": q.chapter_id,
        "unit_id": q.unit_id,
        "subtopic": q.subtopic,
        "difficulty": q.difficulty,
        "difficulty_label": q.difficulty_label,
        "question_type": q.question_type,
        "cognitive_level": q.cognitive_level,
        "exam_group": q.exam_group,
        "marks": q.marks,
        "prompt_en": q.prompt_en,
        "prompt_np": q.prompt_np,
        "prompt_latex": q.prompt_latex,
        "options": q.options,
        "correct_answer": q.correct_answer,
        "accepted_equivalents": q.accepted_equivalents,
        "verifier_type": q.verifier_type,
        "verified_solution_steps": q.verified_solution_steps,
        "hints": q.hints,
        "relevant_formulas": q.relevant_formulas,
        "explanation": q.explanation,
        "is_generated": q.is_generated,
        "is_verified": q.is_verified,
        "official_source": q.official_source,
    }


@router.get("")
def list_questions(
    chapter_id: str | None = None,
    difficulty: int | None = None,
    question_type: str | None = None,
    exam_group: str | None = None,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    stmt = select(Question).order_by(Question.created_at.desc())
    if chapter_id:
        stmt = stmt.where(Question.chapter_id == chapter_id)
    if difficulty is not None:
        stmt = stmt.where(Question.difficulty == difficulty)
    if question_type and question_type != "mixed":
        stmt = stmt.where(Question.question_type == question_type)
    if exam_group:
        stmt = stmt.where(Question.exam_group == exam_group)
    questions = db.scalars(stmt.limit(limit)).all()
    return [serialize_question(q) for q in questions]


@router.post("/generate")
def generate_and_store_questions(req: QuestionGenerateRequest, db: Session = Depends(get_db)):
    generated = generate_questions(
        chapter_id=req.chapter_id,
        difficulty=req.difficulty,
        count=req.count,
        question_type=req.question_type,
    )
    saved = []
    for item in generated:
        q_obj = Question(**item)
        db.add(q_obj)
        saved.append(q_obj)
    db.commit()
    return [serialize_question(q) for q in saved]


@router.get("/{question_id}")
def get_question(question_id: str, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return serialize_question(q)


@router.post("/verify")
def verify_student_expression(req: VerifyExpressionRequest):
    res = verify_answer(
        req.student_expression,
        req.expected_expression,
        verifier_type=req.verifier_type,
        accepted_equivalents=req.accepted_equivalents,
    )
    return {
        "is_equivalent": res.is_equivalent,
        "confidence": res.confidence,
        "verifier_used": res.verifier_used,
        "student_normalized": res.student_normalized,
        "expected_normalized": res.expected_normalized,
        "details": res.details,
        "error_category": res.error_category,
    }


@router.post("/verify-step")
def verify_single_step(req: VerifyStepRequest, db: Session = Depends(get_db)):
    """Evaluates one step at a time for Step-by-Step Practice mode."""
    question = db.get(Question, req.question_id) if req.question_id else None
    result = {"step_index": req.step_index, "is_valid": False, "reached_final": False, "feedback": "", "error_category": ""}

    if question:
        final_check = verify_answer(
            req.current_expression,
            question.correct_answer,
            verifier_type=question.verifier_type,
            accepted_equivalents=question.accepted_equivalents,
        )
        if final_check.is_equivalent:
            result["is_valid"] = True
            result["reached_final"] = True
            result["feedback"] = "Verified! You have reached the mathematically correct final answer."
            return result

        # Check against reference solution steps
        for rstep in question.verified_solution_steps:
            r_expr = rstep.get("expression", "")
            if r_expr:
                v = verify_answer(
                    req.current_expression,
                    r_expr,
                    verifier_type="equation" if "=" in r_expr else "sympy_expr",
                )
                if v.is_equivalent:
                    result["is_valid"] = True
                    result["feedback"] = f"Correct step! Matches rule: {rstep.get('rule', 'Valid step')}. Continue to the next step."
                    return result

    if req.previous_expression:
        tr = verify_step_transition(req.previous_expression, req.current_expression)
        if tr["valid"] is True:
            result["is_valid"] = True
            result["feedback"] = tr["reason"] + " Keep going toward the final answer."
            return result
        if tr["valid"] is False:
            result["is_valid"] = False
            result["error_category"] = tr.get("error_category", "Algebraic manipulation")
            result["feedback"] = tr["reason"]
            return result

    if req.step_index == 0 and req.current_expression.strip():
        result["is_valid"] = True
        result["feedback"] = "Initial step recorded. Proceed with the next transformation."
        return result

    result["is_valid"] = False
    result["error_category"] = "Algebraic manipulation"
    result["feedback"] = "This step could not be verified as equivalent to the expected path. Check your algebraic manipulation or view a hint."
    return result


@router.post("/symbolic-toolkit")
def run_symbolic_toolkit(payload: dict):
    op = payload.get("operation", "simplify")
    expr = payload.get("expression", "")
    var = payload.get("variable", "x")
    return symbolic_toolkit(op, expr, var)
