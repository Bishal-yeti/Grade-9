"""
Hybrid Solution Inspection & Direct Workspace Annotation Engine.
Combines SymPy symbolic verification, deterministic step-transition checks,
expected solution comparison, and optional external LLM enrichment.

Produces:
1. Structured 8-part pedagogical feedback.
2. Distinction between:
   - completely_correct
   - correct_alternative
   - correct_answer_wrong_reasoning
   - wrong_answer_partial_reasoning
   - incorrect
3. Editable direct workspace annotations (green/red highlights, arrows, suggested corrections).
"""
from __future__ import annotations

import uuid
from typing import Any

from .ai_provider import AIProviderService
from .math_verifier import verify_answer, verify_step_transition


def _extract_step_expr(step: dict[str, Any]) -> str:
    return (step.get("equation_latex") or step.get("expression") or "").strip()


async def inspect_solution(
    question: dict[str, Any] | None,
    typed_steps: list[dict[str, Any]],
    final_answer: str,
    canvas_pages: list[dict[str, Any]],
    ocr_transcription: list[dict[str, Any]],
    provider_override: str | None = None,
) -> dict[str, Any]:
    """
    Inspects complete student working (typed steps + reviewed canvas OCR + final answer)
    and returns structured 8-section feedback + direct workspace annotations.
    """
    ai_service = AIProviderService(provider_override=provider_override)
    ocr_review = ai_service.analyze_handwriting_pages(canvas_pages, ocr_transcription)

    # Merge any student-confirmed OCR lines into inspectable steps (preserving original canvas)
    effective_steps: list[dict[str, Any]] = list(typed_steps or [])
    for item in ocr_review:
        txt = (item.get("student_edited_text") or "").strip()
        if txt and not any(_extract_step_expr(s) == txt for s in effective_steps):
            for idx, line in enumerate(l.strip() for l in txt.splitlines() if l.strip()):
                effective_steps.append({
                    "id": f"ocr-{item['page_id']}-{idx}",
                    "order": len(effective_steps) + 1,
                    "expression": line,
                    "equation_latex": line,
                    "explanation": f"Transcribed from handwritten {item['page_id']}",
                    "from_canvas_page": item["page_id"],
                })

    # Determine effective final answer (explicit field or last step)
    effective_final = (final_answer or "").strip()
    if not effective_final and effective_steps:
        effective_final = _extract_step_expr(effective_steps[-1])

    correct_steps: list[dict[str, Any]] = []
    incorrect_steps: list[dict[str, Any]] = []
    annotations: list[dict[str, Any]] = []
    error_categories: list[str] = []

    expected_answer = question.get("correct_answer", "") if question else ""
    verifier_type = question.get("verifier_type", "sympy_expr") if question else "sympy_expr"
    accepted_equiv = question.get("accepted_equivalents", []) if question else []
    ref_steps = question.get("verified_solution_steps", []) if question else []

    # Step-by-step symbolic verification
    prev_expr: str | None = None
    has_step_errors = False
    matches_reference_path = False
    last_matched_ref_idx = -1

    for i, step in enumerate(effective_steps):
        step_id = step.get("id") or f"step-{i + 1}"
        expr = _extract_step_expr(step)
        if not expr:
            continue

        # Check if this step matches any reference solution step symbolically
        matched_ref = False
        for r_idx, rstep in enumerate(ref_steps):
            r_expr = rstep.get("expression", "")
            if r_expr:
                v_ref = verify_answer(expr, r_expr, verifier_type="equation" if "=" in r_expr else "sympy_expr")
                if v_ref.is_equivalent:
                    matched_ref = True
                    matches_reference_path = True
                    last_matched_ref_idx = max(last_matched_ref_idx, r_idx)
                    break

        if i == 0:
            # First step: check against reference step 1 or validity as algebraic expression
            if matched_ref:
                correct_steps.append({
                    "step_id": step_id,
                    "step_number": i + 1,
                    "expression": expr,
                    "note": "Correct setup / initial mathematical formulation.",
                })
                annotations.append({
                    "id": str(uuid.uuid4()),
                    "target_type": "canvas" if step.get("from_canvas_page") else "step",
                    "target_id": step.get("from_canvas_page") or step_id,
                    "severity": "correct",
                    "error_category": "",
                    "original_expression": expr,
                    "suggested_expression": expr,
                    "comment": "Good start — valid initial expression/formula.",
                    "bbox": {"x": 40, "y": 40 + i * 70, "width": 320, "height": 48, "arrow_from_x": 380, "arrow_from_y": 64 + i * 70},
                })
            else:
                # Could still be a valid alternative first step!
                correct_steps.append({
                    "step_id": step_id,
                    "step_number": i + 1,
                    "expression": expr,
                    "note": "Initial working step recorded.",
                })
                annotations.append({
                    "id": str(uuid.uuid4()),
                    "target_type": "canvas" if step.get("from_canvas_page") else "step",
                    "target_id": step.get("from_canvas_page") or step_id,
                    "severity": "correct",
                    "error_category": "",
                    "original_expression": expr,
                    "suggested_expression": expr,
                    "comment": "Initial working step recorded; subsequent transitions will be checked symbolically.",
                    "bbox": {"x": 40, "y": 40 + i * 70, "width": 320, "height": 48, "arrow_from_x": 380, "arrow_from_y": 64 + i * 70},
                })
        else:
            # Check transition from previous step
            transition = verify_step_transition(prev_expr or "", expr)
            if transition["valid"] is True or matched_ref:
                correct_steps.append({
                    "step_id": step_id,
                    "step_number": i + 1,
                    "expression": expr,
                    "note": transition.get("reason") or "Valid mathematical step.",
                })
                annotations.append({
                    "id": str(uuid.uuid4()),
                    "target_type": "canvas" if step.get("from_canvas_page") else "step",
                    "target_id": step.get("from_canvas_page") or step_id,
                    "severity": "correct",
                    "error_category": "",
                    "original_expression": expr,
                    "suggested_expression": expr,
                    "comment": "Verified valid transformation.",
                    "bbox": {"x": 40, "y": 40 + i * 70, "width": 320, "height": 48, "arrow_from_x": 380, "arrow_from_y": 64 + i * 70},
                })
            elif transition["valid"] is False:
                has_step_errors = True
                err_cat = transition.get("error_category", "Algebraic manipulation")
                error_categories.append(err_cat)
                next_ref_idx = (last_matched_ref_idx + 1) if last_matched_ref_idx >= 0 else i
                suggested = (
                    ref_steps[min(next_ref_idx, len(ref_steps) - 1)].get("expression", "")
                    if ref_steps
                    else (prev_expr or "")
                )
                incorrect_steps.append({
                    "step_id": step_id,
                    "step_number": i + 1,
                    "location": f"Step {i + 1}",
                    "original_expression": expr,
                    "error_category": err_cat,
                    "why_incorrect": transition["reason"],
                    "corrected_expression": suggested,
                })
                annotations.append({
                    "id": str(uuid.uuid4()),
                    "target_type": "canvas" if step.get("from_canvas_page") else "step",
                    "target_id": step.get("from_canvas_page") or step_id,
                    "severity": "error",
                    "error_category": err_cat,
                    "original_expression": expr,
                    "suggested_expression": suggested,
                    "comment": f"{err_cat}: {transition['reason']}",
                    "bbox": {"x": 40, "y": 40 + i * 70, "width": 340, "height": 52, "arrow_from_x": 400, "arrow_from_y": 66 + i * 70},
                })
            else:
                # Uncertain transition (e.g., prose or change of variable/formula)
                correct_steps.append({
                    "step_id": step_id,
                    "step_number": i + 1,
                    "expression": expr,
                    "note": "Step noted (symbolic equivalence with previous line could not be confirmed automatically).",
                })

        prev_expr = expr

    # Verify Final Answer against Question
    final_verification = None
    is_final_correct = False
    if question and expected_answer:
        final_verification = verify_answer(
            effective_final,
            expected_answer,
            verifier_type=verifier_type,
            accepted_equivalents=accepted_equiv,
        )
        is_final_correct = final_verification.is_equivalent
        if not is_final_correct and effective_final:
            err_cat = final_verification.error_category or "Calculation errors"
            if err_cat not in error_categories:
                error_categories.append(err_cat)
            # Only add a final-answer error annotation if last step wasn't already flagged
            last_step_id = effective_steps[-1]["id"] if effective_steps else "final_answer"
            if not any(a["target_id"] == last_step_id and a["severity"] == "error" for a in annotations):
                incorrect_steps.append({
                    "step_id": last_step_id,
                    "step_number": len(effective_steps) if effective_steps else 1,
                    "location": "Final Answer",
                    "original_expression": effective_final,
                    "error_category": err_cat,
                    "why_incorrect": final_verification.details,
                    "corrected_expression": expected_answer,
                })
                annotations.append({
                    "id": str(uuid.uuid4()),
                    "target_type": "step",
                    "target_id": last_step_id,
                    "severity": "error",
                    "error_category": err_cat,
                    "original_expression": effective_final,
                    "suggested_expression": expected_answer,
                    "comment": f"{err_cat}: {final_verification.details}",
                    "bbox": {"x": 40, "y": 40 + len(effective_steps) * 70, "width": 340, "height": 52, "arrow_from_x": 400, "arrow_from_y": 66 + len(effective_steps) * 70},
                })
        elif is_final_correct and not effective_steps:
            annotations.append({
                "id": str(uuid.uuid4()),
                "target_type": "step",
                "target_id": "final_answer",
                "severity": "warning",
                "error_category": "Missing steps",
                "original_expression": effective_final,
                "suggested_expression": ref_steps[0]["expression"] if ref_steps else effective_final,
                "comment": "Final answer is mathematically correct, but intermediate working steps are missing. In CDC Grade 9 exams, marks are awarded for method steps.",
                "bbox": {"x": 40, "y": 40, "width": 340, "height": 52, "arrow_from_x": 400, "arrow_from_y": 66},
            })

    # Determine precise reasoning status
    if not question:
        if has_step_errors:
            reasoning_status = "wrong_answer_partial_reasoning" if correct_steps else "incorrect"
            overall = "Some algebraic transitions in your scratchpad working contain errors. Review the red annotations."
        elif effective_steps:
            reasoning_status = "completely_correct"
            overall = "All verifiable mathematical transitions in your working are algebraically consistent."
        else:
            reasoning_status = "unassessed"
            overall = "Add typed steps or review your handwritten transcription to run symbolic inspection."
    else:
        if is_final_correct and not has_step_errors:
            if not effective_steps and question.get("marks", 1) > 1:
                reasoning_status = "correct_answer_wrong_reasoning"
                error_categories.append("Missing steps")
                overall = (
                    "Your final answer is mathematically correct, but no intermediate steps were shown. "
                    "Add step-by-step working to earn full marks in Grade 9 Optional Mathematics."
                )
            elif effective_steps and not matches_reference_path:
                reasoning_status = "correct_alternative"
                overall = (
                    "Excellent! Your solution uses a valid alternative mathematical method and reaches the verified correct answer."
                )
            else:
                reasoning_status = "completely_correct"
                overall = "Completely correct! Both your step-by-step working and final answer are mathematically verified."
        elif is_final_correct and has_step_errors:
            reasoning_status = "correct_answer_wrong_reasoning"
            overall = (
                "Your final answer matches the expected result, but one or more intermediate steps contain mathematical errors. "
                "Review the highlighted steps so your reasoning is completely sound."
            )
        elif not is_final_correct and correct_steps:
            reasoning_status = "wrong_answer_partial_reasoning"
            overall = (
                "You have valid partial working, but your final answer is not equivalent to the verified answer. "
                "Inspect the highlighted error step and retry from there."
            )
        else:
            reasoning_status = "incorrect"
            overall = (
                "Your current solution does not match the verified answer. Review the formula, check signs carefully, "
                "and follow the suggested next step."
            )

    # Check if there are unreviewed handwritten strokes
    uncertain_pages = [r for r in ocr_review if r.get("uncertain")]
    if uncertain_pages:
        overall += (
            f" Note: {len(uncertain_pages)} handwritten canvas page(s) have unverified strokes—confirm their "
            "transcription in the OCR Review panel so handwritten steps are never silently guessed."
        )

    # Suggested next step
    if is_final_correct and not has_step_errors and reasoning_status != "correct_answer_wrong_reasoning":
        suggested_next = "Solution complete! Try a harder difficulty or a Cross Content Area (CCA) problem next."
    elif ref_steps:
        next_idx = min(len(correct_steps), len(ref_steps) - 1)
        rs = ref_steps[next_idx]
        suggested_next = f"Apply {rs.get('rule', 'the relevant formula')}: {rs.get('explanation', '')} ({rs.get('expression', '')})"
    else:
        suggested_next = "Double-check each line's sign changes and verify by substituting your answer back into the original equation."

    # Marks estimation
    max_marks = float(question.get("marks", 2)) if question else 0.0
    if reasoning_status in ("completely_correct", "correct_alternative"):
        marks_awarded = max_marks
    elif reasoning_status == "correct_answer_wrong_reasoning":
        marks_awarded = round(max_marks * 0.6, 2)
    elif reasoning_status == "wrong_answer_partial_reasoning":
        ratio = min(0.5, len(correct_steps) / max(1, len(effective_steps) + 1))
        marks_awarded = round(max_marks * ratio, 2)
    else:
        marks_awarded = 0.0

    # Optional external LLM enrichment (never overrides SymPy)
    enrichment_note, engine_label = await ai_service.enrich_pedagogical_note(
        question.get("prompt_en", "Open Mathematics Workspace") if question else "Open Mathematics Workspace",
        effective_steps,
        overall,
    )

    return {
        "engine_used": engine_label,
        "verification_confidence": final_verification.confidence if final_verification else "verified",
        "reasoning_status": reasoning_status,
        "is_correct": is_final_correct and not has_step_errors and reasoning_status in ("completely_correct", "correct_alternative"),
        "is_final_answer_correct": is_final_correct,
        "marks_awarded": marks_awarded,
        "max_marks": max_marks,
        # Required 8-part feedback structure
        "overall_assessment": overall,
        "pedagogical_tip": enrichment_note,
        "correct_steps": correct_steps,
        "incorrect_steps": incorrect_steps,
        "error_locations": [item["location"] for item in incorrect_steps],
        "explanations": [
            {"location": item["location"], "why_incorrect": item["why_incorrect"], "error_category": item["error_category"]}
            for item in incorrect_steps
        ],
        "corrected_expressions": [
            {"location": item["location"], "original": item["original_expression"], "corrected": item["corrected_expression"]}
            for item in incorrect_steps
        ],
        "suggested_next_step": suggested_next,
        "final_verified_answer": expected_answer or (effective_final if not has_step_errors else "See corrected steps"),
        "error_categories": list(dict.fromkeys(error_categories)),
        "ocr_review": ocr_review,
        "annotations": annotations,
    }
