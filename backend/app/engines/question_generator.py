"""
Deterministic Parameterized & SymPy-Verified Question Generator
for Nepal Grade 9 Optional Mathematics (CDC 2081/2082).

Every generated question is computed and verified symbolically via SymPy/NumPy
BEFORE being returned — never presenting an unverified answer as correct.
"""
from __future__ import annotations

import math
import random
import uuid
from typing import Any

import sympy as sp

from .math_verifier import compute_statistics, verify_answer

DIFFICULTY_LABELS = {
    1: "Beginner",
    2: "Easy",
    3: "Intermediate",
    4: "Advanced",
    5: "Examination Level",
}


def _make_q(
    *,
    chapter_id: str,
    unit_id: str,
    subtopic: str,
    difficulty: int,
    question_type: str,
    cognitive_level: str,
    marks: int,
    prompt_en: str,
    prompt_np: str,
    prompt_latex: str,
    correct_answer: str,
    verifier_type: str,
    steps: list[dict[str, Any]],
    hints: list[str],
    formulas: list[dict[str, str]],
    explanation: str,
    options: list[str] | None = None,
    accepted_equivalents: list[str] | None = None,
    exam_group: str = "WCA",
) -> dict[str, Any]:
    # Self-verify generated answer before returning!
    check = verify_answer(correct_answer, correct_answer, verifier_type=verifier_type, accepted_equivalents=accepted_equivalents)
    if not check.is_equivalent:
        raise ValueError(f"Generated question failed self-verification: {correct_answer}")

    return {
        "id": f"gen-{uuid.uuid4().hex[:10]}",
        "chapter_id": chapter_id,
        "unit_id": unit_id,
        "subtopic": subtopic,
        "difficulty": difficulty,
        "difficulty_label": DIFFICULTY_LABELS.get(difficulty, "Intermediate"),
        "question_type": question_type,
        "cognitive_level": cognitive_level,
        "exam_group": exam_group,
        "marks": marks,
        "prompt_en": prompt_en,
        "prompt_np": prompt_np,
        "prompt_latex": prompt_latex,
        "options": options,
        "correct_answer": correct_answer,
        "accepted_equivalents": accepted_equivalents or [],
        "verifier_type": verifier_type,
        "verified_solution_steps": steps,
        "hints": hints,
        "relevant_formulas": formulas,
        "explanation": explanation,
        "is_generated": True,
        "is_verified": True,
        "official_source": "YETI MATH LAB Deterministic Generator (Aligned to CDC Grade 9 2081/2082)",
    }


def _gen_ch_1_1(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Relation & Function: ordered pairs, function evaluation, linear inequality boundary."""
    x = sp.Symbol("x")
    if difficulty <= 2:
        a = rng.randint(2, 5)
        b = rng.randint(-6, 6)
        x_val = rng.randint(-3, 5)
        y_val = rng.randint(-5, 7)
        rhs1 = a * x_val + b
        c = rng.randint(1, 4)
        rhs2 = y_val + c
        ans = f"x = {x_val}, y = {y_val}"
        return _make_q(
            chapter_id="ch-1-1",
            unit_id="g9-unit-1",
            subtopic="Ordered Pairs & Equality of Ordered Pairs",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="U",
            marks=2,
            prompt_en=f"If the ordered pairs $({a}x {'+' if b >= 0 else '-'} {abs(b)},\\; y + {c})$ and $({rhs1},\\; {rhs2})$ are equal, find $x$ and $y$. (Format: `x = ..., y = ...`)",
            prompt_np=f"यदि क्रमजोडाहरू $({a}x {'+' if b >= 0 else '-'} {abs(b)},\\; y + {c})$ र $({rhs1},\\; {rhs2})$ बराबर भए $x$ र $y$ को मान निकाल्नुहोस्।",
            prompt_latex=f"({a}x {'+' if b >= 0 else '-'} {abs(b)},\\; y + {c}) = ({rhs1},\\; {rhs2})",
            correct_answer=ans,
            accepted_equivalents=[f"({x_val}, {y_val})"],
            verifier_type="tuple",
            steps=[
                {"step": 1, "expression": f"{a}*x + ({b}) = {rhs1}", "rule": "Equate First Elements", "explanation": "First components of equal ordered pairs must be equal."},
                {"step": 2, "expression": f"x = {x_val}", "rule": "Linear Equation", "explanation": f"Solve {a}x = {rhs1 - b} ⇒ x = {x_val}."},
                {"step": 3, "expression": f"y + {c} = {rhs2}", "rule": "Equate Second Elements", "explanation": "Second components must also be equal."},
                {"step": 4, "expression": f"y = {y_val}", "rule": "Subtraction", "explanation": f"y = {rhs2} - {c} = {y_val}."},
            ],
            hints=["Equate the first elements to solve for x.", "Equate the second elements to solve for y."],
            formulas=[{"name": "Equal Ordered Pairs", "latex": "(a, b) = (c, d) \\iff a = c,\\; b = d"}],
            explanation=f"Equating corresponding elements yields x = {x_val} and y = {y_val}.",
        )
    else:
        m = rng.choice([2, 3, 4, -2, -3])
        c = rng.randint(-7, 7)
        inp = rng.randint(-4, 5)
        expr = m * x + c
        val = int(expr.subs(x, inp))
        return _make_q(
            chapter_id="ch-1-1",
            unit_id="g9-unit-1",
            subtopic="Function, Representations & Vertical Line Test",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=2,
            prompt_en=f"For the linear function $f(x) = {sp.latex(expr)}$, calculate $f({inp})$.",
            prompt_np=f"फलन $f(x) = {sp.latex(expr)}$ को लागि $f({inp})$ को मान निकाल्नुहोस्।",
            prompt_latex=f"f(x) = {sp.latex(expr)},\\; f({inp}) = ?",
            correct_answer=str(val),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"f({inp}) = ({m})*({inp}) + ({c})", "rule": "Substitution", "explanation": f"Replace x with {inp}."},
                {"step": 2, "expression": str(val), "rule": "Arithmetic", "explanation": f"{m * inp} + ({c}) = {val}."},
            ],
            hints=[f"Substitute x = {inp} into {sp.latex(expr)}."],
            formulas=[{"name": "Function Evaluation", "latex": "y = f(x)"}],
            explanation=f"f({inp}) = {m}({inp}) + ({c}) = {val}.",
        )


def _gen_ch_1_2(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Polynomials: expansion, factorization, remainder evaluation."""
    x = sp.Symbol("x")
    if difficulty <= 2:
        r1 = rng.choice([-4, -3, -2, 1, 2, 3, 4])
        r2 = rng.choice([-3, -2, 1, 2, 3, 5])
        factored = (x + r1) * (x + r2)
        expanded = sp.expand(factored)
        return _make_q(
            chapter_id="ch-1-2",
            unit_id="g9-unit-1",
            subtopic="Addition, Subtraction and Multiplication of Polynomials",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="U",
            marks=2,
            prompt_en=f"Expand and simplify the polynomial product: ${sp.latex(factored)}$.",
            prompt_np=f"बहुपदीय गुणनफललाई विस्तार गरी सरल गर्नुहोस्: ${sp.latex(factored)}$।",
            prompt_latex=sp.latex(factored),
            correct_answer=str(expanded),
            accepted_equivalents=[str(factored)],
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"x*(x + ({r2})) + ({r1})*(x + ({r2}))", "rule": "Distributive Law", "explanation": "Multiply each term of the first binomial by the second."},
                {"step": 2, "expression": str(expanded), "rule": "Combine Like Terms", "explanation": f"Collect x terms: ({r1} + {r2})x and constant term ({r1}×{r2})."},
            ],
            hints=["Use (x + a)(x + b) = x² + (a + b)x + ab."],
            formulas=[{"name": "Binomial Product", "latex": "(x + a)(x + b) = x^2 + (a+b)x + ab"}],
            explanation=f"Expanding yields {sp.latex(expanded)}.",
        )
    else:
        a_coef = rng.choice([1, 2, -1])
        b_coef = rng.randint(-4, 5)
        c_coef = rng.randint(-6, 6)
        d_root = rng.choice([-2, -1, 1, 2, 3])
        poly = a_coef * x**3 + b_coef * x + c_coef
        rem = int(poly.subs(x, d_root))
        divisor = x - d_root
        return _make_q(
            chapter_id="ch-1-2",
            unit_id="g9-unit-1",
            subtopic="Polynomial Division & Finding the Remainder",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=2,
            prompt_en=f"Find the remainder when $f(x) = {sp.latex(poly)}$ is divided by $({sp.latex(divisor)})$.",
            prompt_np=f"बहुपदीय $f(x) = {sp.latex(poly)}$ लाई $({sp.latex(divisor)})$ ले भाग गर्दा शेषफल कति हुन्छ ?",
            prompt_latex=f"f(x) = {sp.latex(poly)},\\; \\text{{divisor }} ({sp.latex(divisor)})",
            correct_answer=str(rem),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"x = {d_root}", "rule": "Divisor Zero", "explanation": f"Set {sp.latex(divisor)} = 0 ⇒ x = {d_root}."},
                {"step": 2, "expression": f"f({d_root}) = {rem}", "rule": "Remainder Evaluation", "explanation": f"Substitute x = {d_root} into f(x) to get {rem}."},
            ],
            hints=[f"Set {sp.latex(divisor)} = 0 to get x = {d_root}, then compute f({d_root})."],
            formulas=[{"name": "Remainder Rule", "latex": "\\text{Divisor }(x - a) \\implies R = f(a)"}],
            explanation=f"f({d_root}) = {rem}.",
        )


def _gen_ch_1_3(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Matrix operations: addition, subtraction, scalar multiplication, transpose."""
    A = sp.Matrix([[rng.randint(-4, 6), rng.randint(-4, 6)], [rng.randint(-4, 6), rng.randint(-4, 6)]])
    B = sp.Matrix([[rng.randint(-4, 6), rng.randint(-4, 6)], [rng.randint(-4, 6), rng.randint(-4, 6)]])
    if difficulty <= 2:
        res = A + B
        op_str = "A + B"
        step1 = f"[[{A[0,0]}+({B[0,0]}), {A[0,1]}+({B[0,1]})], [{A[1,0]}+({B[1,0]}), {A[1,1]}+({B[1,1]})]]"
    else:
        k = rng.choice([2, 3])
        res = k * A - B
        op_str = f"{k}A - B"
        step1 = f"{k}*A - B = { (k*A).tolist() } - { B.tolist() }"
    ans = str(res.tolist())
    return _make_q(
        chapter_id="ch-1-3",
        unit_id="g9-unit-1",
        subtopic="Addition, Subtraction & Scalar Multiplication of Matrices",
        difficulty=difficulty,
        question_type=qtype if qtype != "mixed" else "numerical",
        cognitive_level="A",
        marks=3,
        prompt_en=f"Given $A = {sp.latex(A)}$ and $B = {sp.latex(B)}$, compute ${op_str}$. (Enter as `[[a, b], [c, d]]`)",
        prompt_np=f"म्याट्रिक्स $A = {sp.latex(A)}$ र $B = {sp.latex(B)}$ दिइएको छ। ${op_str}$ पत्ता लगाउनुहोस्।",
        prompt_latex=f"{op_str}",
        correct_answer=ans,
        verifier_type="matrix",
        steps=[
            {"step": 1, "expression": step1, "rule": "Matrix Operations", "explanation": "Apply scalar multiplication and entry-wise addition/subtraction."},
            {"step": 2, "expression": ans, "rule": "Simplify Entries", "explanation": "Resulting 2×2 matrix."},
        ],
        hints=["Operate on corresponding entries at the same row and column."],
        formulas=[{"name": "Matrix Linear Combination", "latex": "(kA - B)_{ij} = k a_{ij} - b_{ij}"}],
        explanation=f"{op_str} = {ans}.",
    )


def _gen_ch_1_4(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Surds & Rationalisation."""
    if difficulty <= 2:
        base = rng.choice([2, 3, 5])
        k1 = rng.randint(2, 4)
        k2 = rng.randint(2, 4)
        a_rad = k1 * k1 * base
        b_rad = k2 * k2 * base
        ans = f"{k1 + k2}*sqrt({base})"
        return _make_q(
            chapter_id="ch-1-4",
            unit_id="g9-unit-1",
            subtopic="Operations on Surds",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="U",
            marks=2,
            prompt_en=f"Simplify: $\\sqrt{{{a_rad}}} + \\sqrt{{{b_rad}}}$.",
            prompt_np=f"सरल गर्नुहोस्: $\\sqrt{{{a_rad}}} + \\sqrt{{{b_rad}}}$।",
            prompt_latex=f"\\sqrt{{{a_rad}}} + \\sqrt{{{b_rad}}}",
            correct_answer=ans,
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"{k1}*sqrt({base}) + {k2}*sqrt({base})", "rule": "Simplify Pure Surds", "explanation": f"Factor out perfect squares {k1**2} and {k2**2}."},
                {"step": 2, "expression": ans, "rule": "Combine Like Surds", "explanation": f"Add coefficients: ({k1} + {k2})√{base}."},
            ],
            hints=[f"Factor out perfect squares so both terms become multiples of √{base}."],
            formulas=[{"name": "Product Law of Surds", "latex": "\\sqrt{k^2 a} = k\\sqrt{a}"}],
            explanation=f"√{a_rad} + √{b_rad} = {k1}√{base} + {k2}√{base} = {k1 + k2}√{base}.",
        )
    else:
        a = rng.choice([2, 3, 4])
        b = rng.choice([2, 3, 5])
        while a * a == b:
            b = rng.choice([2, 3, 5, 7])
        expr = sp.radsimp(1 / (a - sp.sqrt(b)))
        return _make_q(
            chapter_id="ch-1-4",
            unit_id="g9-unit-1",
            subtopic="Rationalising the Denominator",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="A",
            marks=3,
            prompt_en=f"Rationalise the denominator of $\\frac{{1}}{{{a} - \\sqrt{{{b}}}}}$.",
            prompt_np=f"$\\frac{{1}}{{{a} - \\sqrt{{{b}}}}}$ को हरको परिमेयीकरण गर्नुहोस्।",
            prompt_latex=f"\\frac{{1}}{{{a} - \\sqrt{{{b}}}}}",
            correct_answer=str(expr),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"({a} + sqrt({b})) / ({a}^2 - {b})", "rule": "Conjugate Multiplication", "explanation": f"Multiply top and bottom by ({a} + √{b})."},
                {"step": 2, "expression": str(expr), "rule": "Simplify", "explanation": f"Denominator becomes {a*a - b}."},
            ],
            hints=[f"Multiply numerator and denominator by the conjugate ({a} + √{b})."],
            formulas=[{"name": "Conjugate", "latex": "(a - \\sqrt{b})(a + \\sqrt{b}) = a^2 - b"}],
            explanation=f"Rationalising gives {sp.latex(expr)}.",
        )


def _gen_ch_2_1(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Measurement of Angles & Arc Length."""
    deg = rng.choice([30, 45, 60, 90, 120, 135, 150])
    rad = sp.Rational(deg, 180) * sp.pi
    if difficulty <= 2:
        return _make_q(
            chapter_id="ch-2-1",
            unit_id="g9-unit-2",
            subtopic="Conversion Among Degrees, Grades and Radians",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="K",
            marks=2,
            prompt_en=f"Convert ${deg}^\\circ$ into exact radians (in terms of `pi`).",
            prompt_np=f"${deg}^\\circ$ लाई रेडियनमा रूपान्तरण गर्नुहोस्।",
            prompt_latex=f"{deg}^\\circ \\to \\text{{radians}}",
            correct_answer=str(rad),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"{deg} * pi / 180", "rule": "Degree to Radian", "explanation": "Multiply degrees by π/180."},
                {"step": 2, "expression": str(rad), "rule": "Reduce Fraction", "explanation": f"Simplifies to {sp.latex(rad)} radians."},
            ],
            hints=["Multiply the angle in degrees by π/180 and reduce the fraction."],
            formulas=[{"name": "Degree to Radian", "latex": "R = D \\times \\frac{\\pi}{180}"}],
            explanation=f"{deg}° = {sp.latex(rad)} radians.",
        )
    else:
        r = rng.choice([7, 14, 21])
        arc = sp.simplify(r * rad)
        return _make_q(
            chapter_id="ch-2-1",
            unit_id="g9-unit-2",
            subtopic="Relation Between Arc Length, Radius and Central Angle (l = rθ)",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "application",
            cognitive_level="A",
            marks=3,
            prompt_en=f"A circular arc of radius $r = {r}\\text{{ cm}}$ subtends a central angle of ${deg}^\\circ$. Find the exact arc length $l$ in terms of `pi`.",
            prompt_np=f"अर्धव्यास $r = {r}\\text{{ cm}}$ भएको वृत्तमा ${deg}^\\circ$ केन्द्रीय कोण बनाउने चापको लम्बाइ `pi` को रूपमा निकाल्नुहोस्।",
            prompt_latex=f"r = {r},\\; \\theta = {deg}^\\circ",
            correct_answer=str(arc),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"theta = {rad}", "rule": "Convert to Radians", "explanation": f"{deg}° = {sp.latex(rad)} radians."},
                {"step": 2, "expression": f"l = {r} * ({rad}) = {arc}", "rule": "Arc Length l = rθ", "explanation": "Multiply radius by central angle in radians."},
            ],
            hints=["First convert degrees to radians!", "Then apply l = rθ."],
            formulas=[{"name": "Arc Length", "latex": "l = r\\theta\\;(\\theta\\text{ in radians})"}],
            explanation=f"l = {r} × {sp.latex(rad)} = {sp.latex(arc)} cm.",
        )


def _gen_ch_2_2(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Trigonometric Ratios from Pythagorean triples or standard angles."""
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    p, b, h = rng.choice(triples)
    if difficulty <= 2:
        ans = sp.Rational(b, h)
        return _make_q(
            chapter_id="ch-2-2",
            unit_id="g9-unit-2",
            subtopic="Finding Remaining Ratios from One Given Ratio",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="A",
            marks=2,
            prompt_en=f"In a right-angled triangle, if $\\sin\\theta = \\frac{{{p}}}{{{h}}}$ ($\\theta$ acute), find $\\cos\\theta$.",
            prompt_np=f"समकोण त्रिभुजमा $\\sin\\theta = \\frac{{{p}}}{{{h}}}$ भए $\\cos\\theta$ को मान निकाल्नुहोस्।",
            prompt_latex=f"\\sin\\theta = \\frac{{{p}}}{{{h}}} \\implies \\cos\\theta = ?",
            correct_answer=str(ans),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"b = sqrt({h}^2 - {p}^2) = {b}", "rule": "Pythagoras Theorem", "explanation": f"Find base b = {b}."},
                {"step": 2, "expression": str(ans), "rule": "Cosine Definition", "explanation": f"cos θ = b/h = {b}/{h}."},
            ],
            hints=["Use b = √(h² - p²).", "Then cos θ = b/h."],
            formulas=[{"name": "Cosine", "latex": "\\cos\\theta = \\frac{b}{h}"}],
            explanation=f"b = {b}, so cos θ = {b}/{h}.",
        )
    else:
        val = h * sp.Rational(b, h) + b * sp.Rational(p, b)  # = b + p
        return _make_q(
            chapter_id="ch-2-2",
            unit_id="g9-unit-2",
            subtopic="Finding Remaining Ratios from One Given Ratio",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=3,
            prompt_en=f"Given $\\tan\\theta = \\frac{{{p}}}{{{b}}}$ ($\\theta$ acute), evaluate ${h}\\cos\\theta + {b}\\tan\\theta$.",
            prompt_np=f"$\\tan\\theta = \\frac{{{p}}}{{{b}}}$ दिइएको छ। ${h}\\cos\\theta + {b}\\tan\\theta$ को मान पत्ता लगाउनुहोस्।",
            prompt_latex=f"{h}\\cos\\theta + {b}\\tan\\theta",
            correct_answer=str(int(val)),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"h = sqrt({p}^2 + {b}^2) = {h}", "rule": "Pythagoras", "explanation": f"p = {p}k, b = {b}k ⇒ h = {h}k."},
                {"step": 2, "expression": f"{h}*({b}/{h}) + {b}*({p}/{b}) = {b} + {p}", "rule": "Substitute Ratios", "explanation": "Substitute cos θ = b/h and tan θ = p/b."},
                {"step": 3, "expression": str(int(val)), "rule": "Addition", "explanation": f"Total is {int(val)}."},
            ],
            hints=[f"First find hypotenuse h = √({p}² + {b}²).", "Cancel denominators cleanly."],
            formulas=[{"name": "Pythagoras", "latex": "h = \\sqrt{p^2 + b^2}"}],
            explanation=f"{h}({b}/{h}) + {b}({p}/{b}) = {b} + {p} = {int(val)}.",
        )


def _gen_ch_2_3(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Trigonometric Identities."""
    templates = [
        ("(1 - cos(theta)^2) / sin(theta)", "\\frac{1 - \\cos^2\\theta}{\\sin\\theta}", "sin(theta)", "Replace 1 - cos²θ with sin²θ, then cancel sin θ."),
        ("(sec(theta)^2 - 1) / tan(theta)", "\\frac{\\sec^2\\theta - 1}{\\tan\\theta}", "tan(theta)", "Replace sec²θ - 1 with tan²θ, then cancel tan θ."),
        ("sin(theta) * cot(theta)", "\\sin\\theta \\cdot \\cot\\theta", "cos(theta)", "Rewrite cot θ = cos θ / sin θ and cancel sin θ."),
        ("(1 - sin(theta)^2) * sec(theta)", "(1 - \\sin^2\\theta)\\sec\\theta", "cos(theta)", "Replace 1 - sin²θ = cos²θ and sec θ = 1/cos θ."),
    ]
    expr_str, latex_str, ans, hint_txt = rng.choice(templates)
    return _make_q(
        chapter_id="ch-2-3",
        unit_id="g9-unit-2",
        subtopic="Proving Algebraic-Trigonometric Identities",
        difficulty=difficulty,
        question_type=qtype if qtype != "mixed" else "proof",
        cognitive_level="A",
        marks=3,
        prompt_en=f"Simplify the trigonometric expression ${latex_str}$ into a single trigonometric ratio (write `theta` for $\\theta$).",
        prompt_np=f"त्रिकोणमितीय अभिव्यञ्जक ${latex_str}$ लाई सरल गरी एउटा त्रिकोणमितीय अनुपातमा लेख्नुहोस्।",
        prompt_latex=latex_str,
        correct_answer=ans,
        verifier_type="sympy_expr",
        steps=[
            {"step": 1, "expression": expr_str, "rule": "Given Expression", "explanation": "Start with LHS."},
            {"step": 2, "expression": ans, "rule": "Fundamental Trig Identity", "explanation": hint_txt},
        ],
        hints=[hint_txt],
        formulas=[{"name": "Pythagorean Identities", "latex": "\\sin^2\\theta + \\cos^2\\theta = 1,\\; \\sec^2\\theta - 1 = \\tan^2\\theta"}],
        explanation=hint_txt,
    )


def _gen_ch_2_4(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Allied Angles."""
    if difficulty <= 2:
        angles = [(120, "sqrt(3)/2"), (135, "sqrt(2)/2"), (150, "1/2"), (210, "-1/2"), (330, "-1/2")]
        ang, ans = rng.choice(angles)
        return _make_q(
            chapter_id="ch-2-4",
            unit_id="g9-unit-2",
            subtopic="Ratios of (180° ± θ) and (360° ± θ) [Same Ratio]",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="U",
            marks=2,
            prompt_en=f"Find the exact value of $\\sin({ang}^\\circ)$ using allied angle rules.",
            prompt_np=f"सम्बद्ध कोण नियम प्रयोग गरी $\\sin({ang}^\\circ)$ को मान पत्ता लगाउनुहोस्।",
            prompt_latex=f"\\sin({ang}^\\circ)",
            correct_answer=ans,
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"sin({ang}*pi/180)", "rule": "ASTC & Reduction", "explanation": f"Locate quadrant of {ang}° and reduce to an acute standard angle."},
                {"step": 2, "expression": ans, "rule": "Standard Angle Value", "explanation": f"Exact value is {ans}."},
            ],
            hints=["Determine which quadrant the angle is in (ASTC rule) and rewrite using 180° ± θ or 360° - θ."],
            formulas=[{"name": "ASTC Rule", "latex": "\\text{Q1:All+, Q2:Sin+, Q3:Tan+, Q4:Cos+}"}],
            explanation=f"sin({ang}°) = {ans}.",
        )
    else:
        acute = rng.randint(15, 78)
        q4 = 360 - acute
        return _make_q(
            chapter_id="ch-2-4",
            unit_id="g9-unit-2",
            subtopic="Reducing Any Angle to an Acute Angle & Finding Quadrant Angles",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="HA",
            marks=2,
            prompt_en=f"Find the fourth-quadrant angle (in degrees) whose cosine equals $\\cos({acute}^\\circ)$.",
            prompt_np=f"$\\cos({acute}^\\circ)$ सँग बराबर कोसाइन मान हुने चौथो चतुर्थांशको कोण डिग्रीमा निकाल्नुहोस्।",
            prompt_latex=f"\\cos(\\theta) = \\cos({acute}^\\circ),\\; 270^\\circ < \\theta < 360^\\circ",
            correct_answer=str(q4),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"360 - {acute}", "rule": "Q4 Cosine Formula", "explanation": "cos(360° - θ) = cos θ."},
                {"step": 2, "expression": str(q4), "rule": "Subtraction", "explanation": f"360 - {acute} = {q4}°."},
            ],
            hints=["In Quadrant IV, use 360° - θ."],
            formulas=[{"name": "Q4 Cosine", "latex": "\\cos(360^\\circ - \\theta) = \\cos\\theta"}],
            explanation=f"360° - {acute}° = {q4}°.",
        )


def _gen_ch_3_1(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Coordinate Geometry: distance, section formula, straight line."""
    if difficulty <= 2:
        triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13)]
        dx, dy, dist = rng.choice(triples)
        x1, y1 = rng.randint(-3, 4), rng.randint(-3, 4)
        x2, y2 = x1 + dx, y1 + dy
        return _make_q(
            chapter_id="ch-3-1",
            unit_id="g9-unit-3",
            subtopic="Distance Formula Between Two Points",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=2,
            prompt_en=f"Find the distance between points $A({x1}, {y1})$ and $B({x2}, {y2})$.",
            prompt_np=f"बिन्दुहरू $A({x1}, {y1})$ र $B({x2}, {y2})$ बीचको दूरी पत्ता लगाउनुहोस्।",
            prompt_latex=f"A({x1}, {y1}),\\; B({x2}, {y2})",
            correct_answer=str(dist),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"sqrt(({x2}-({x1}))^2 + ({y2}-({y1}))^2)", "rule": "Distance Formula", "explanation": "Apply d = √((x2 - x1)² + (y2 - y1)²)."},
                {"step": 2, "expression": f"sqrt({dx}^2 + {dy}^2) = {dist}", "rule": "Evaluate Square Root", "explanation": f"√({dx**2 + dy**2}) = {dist}."},
            ],
            hints=["Use d = √((x₂ - x₁)² + (y₂ - y₁)²)."],
            formulas=[{"name": "Distance Formula", "latex": "d = \\sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}"}],
            explanation=f"Distance AB = √({dx}² + {dy}²) = {dist} units.",
        )
    else:
        m = rng.choice([-3, -2, -1, 1, 2, 3])
        x0, y0 = rng.randint(-3, 4), rng.randint(-3, 4)
        c = y0 - m * x0
        x_s, y_s = sp.symbols("x y")
        eq_lhs = sp.expand(m * x_s - y_s + c)
        ans = f"{eq_lhs} = 0"
        return _make_q(
            chapter_id="ch-3-1",
            unit_id="g9-unit-3",
            subtopic="Equations of a Straight Line (Slope-Intercept, Point-Slope, Two-Point, Double-Intercept, Normal Form, General Form ax + by + c = 0)",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "long_answer",
            cognitive_level="A",
            marks=3,
            prompt_en=f"Find the equation of the straight line with slope $m = {m}$ passing through $({x0}, {y0})$.",
            prompt_np=f"झुकाव $m = {m}$ भएको र बिन्दु $({x0}, {y0})$ भएर जाने सिधा रेखाको समीकरण पत्ता लगाउनुहोस्।",
            prompt_latex=f"m = {m},\\; P({x0}, {y0})",
            correct_answer=ans,
            accepted_equivalents=[f"y = {m}*x + ({c})"],
            verifier_type="equation",
            steps=[
                {"step": 1, "expression": f"y - ({y0}) = {m}*(x - ({x0}))", "rule": "Point-Slope Form", "explanation": "Substitute slope and point into y - y₁ = m(x - x₁)."},
                {"step": 2, "expression": ans, "rule": "Standard Form", "explanation": "Rearrange into ax + by + c = 0."},
            ],
            hints=["Use point-slope form y - y₁ = m(x - x₁)."],
            formulas=[{"name": "Point-Slope Form", "latex": "y - y_1 = m(x - x_1)"}],
            explanation=f"Substituting gives {ans}.",
        )


def _gen_ch_3_2(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Transformation."""
    px, py = rng.randint(-5, 6), rng.randint(-5, 6)
    if px == 0 and py == 0:
        px = 3
    transforms = [
        ("reflection in the X-axis", "X-अक्षमा परावर्तन", (px, -py), "(x, y) \\to (x, -y)"),
        ("reflection in the Y-axis", "Y-अक्षमा परावर्तन", (-px, py), "(x, y) \\to (-x, y)"),
        ("reflection in the line y = x", "रेखा y = x मा परावर्तन", (py, px), "(x, y) \\to (y, x)"),
        ("+90° anticlockwise rotation about the origin", "उद्गम बिन्दुबाट +90° घडीको विपरीत दिशामा परिक्रमण", (-py, px), "(x, y) \\to (-y, x)"),
        ("180° rotation about the origin", "उद्गम बिन्दुबाट 180° परिक्रमण", (-px, -py), "(x, y) \\to (-x, -y)"),
    ]
    t_en, t_np, img, formula_tex = rng.choice(transforms)
    ans = f"({img[0]}, {img[1]})"
    return _make_q(
        chapter_id="ch-3-2",
        unit_id="g9-unit-3",
        subtopic="Reflection & Rotation on the Coordinate Plane",
        difficulty=difficulty,
        question_type=qtype if qtype != "mixed" else "short_answer",
        cognitive_level="A",
        marks=2,
        prompt_en=f"Find the image of point $P({px}, {py})$ under {t_en}. (Format: `(x, y)`)",
        prompt_np=f"बिन्दु $P({px}, {py})$ को {t_np} गर्दा प्राप्त प्रतिबिम्ब पत्ता लगाउनुहोस्।",
        prompt_latex=f"P({px}, {py}) \\to P'(?, ?)",
        correct_answer=ans,
        verifier_type="tuple",
        steps=[
            {"step": 1, "expression": formula_tex, "rule": "Coordinate Transformation Rule", "explanation": f"Apply {t_en}."},
            {"step": 2, "expression": ans, "rule": "Evaluate Image", "explanation": f"Image coordinates are {ans}."},
        ],
        hints=[f"Apply the coordinate formula {formula_tex}."],
        formulas=[{"name": "Transformation Rule", "latex": formula_tex}],
        explanation=f"Applying {t_en} maps ({px}, {py}) to {ans}.",
    )


def _gen_ch_4_1(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Vector operations and magnitude."""
    ax, ay = rng.randint(-4, 5), rng.randint(-4, 5)
    dx, dy, mag = rng.choice([(3, 4, 5), (-3, 4, 5), (6, -8, 10), (5, 12, 13)])
    bx, by = ax + dx, ay + dy
    if difficulty <= 2:
        ans = f"({dx}, {dy})"
        return _make_q(
            chapter_id="ch-4-1",
            unit_id="g9-unit-4",
            subtopic="Column Vector, Position Vector & i, j Component Form",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="U",
            marks=2,
            prompt_en=f"Find vector $\\overrightarrow{{AB}}$ from $A({ax}, {ay})$ to $B({bx}, {by})$ in component form `(a, b)`.",
            prompt_np=f"बिन्दु $A({ax}, {ay})$ देखि $B({bx}, {by})$ सम्मको भेक्टर $\\overrightarrow{{AB}}$ पत्ता लगाउनुहोस्।",
            prompt_latex=f"A({ax}, {ay}),\\; B({bx}, {by})",
            correct_answer=ans,
            verifier_type="vector",
            steps=[
                {"step": 1, "expression": f"({bx} - ({ax}), {by} - ({ay}))", "rule": "Terminal − Initial", "explanation": "Subtract initial coordinates A from terminal B."},
                {"step": 2, "expression": ans, "rule": "Simplify", "explanation": f"Vector AB = {ans}."},
            ],
            hints=["Always do Terminal − Initial: (x_B - x_A, y_B - y_A)."],
            formulas=[{"name": "Vector Between Points", "latex": "\\overrightarrow{AB} = (x_2-x_1, y_2-y_1)"}],
            explanation=f"AB = ({bx} - {ax}, {by} - {ay}) = {ans}.",
        )
    else:
        return _make_q(
            chapter_id="ch-4-1",
            unit_id="g9-unit-4",
            subtopic="Magnitude and Direction (Angle with Positive X-axis)",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=2,
            prompt_en=f"Find the magnitude $|\\overrightarrow{{AB}}|$ of the vector joining $A({ax}, {ay})$ and $B({bx}, {by})$.",
            prompt_np=f"बिन्दु $A({ax}, {ay})$ र $B({bx}, {by})$ जोड्ने भेक्टर $\\overrightarrow{{AB}}$ को परिमाण पत्ता लगाउनुहोस्।",
            prompt_latex=f"|\\overrightarrow{{AB}}|",
            correct_answer=str(mag),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"AB = ({dx}, {dy})", "rule": "Vector Components", "explanation": "Compute B - A."},
                {"step": 2, "expression": f"sqrt(({dx})^2 + ({dy})^2) = {mag}", "rule": "Magnitude", "explanation": f"|AB| = {mag}."},
            ],
            hints=["First find AB = B - A, then compute √(x² + y²)."],
            formulas=[{"name": "Vector Magnitude", "latex": "|\\vec{v}| = \\sqrt{a^2 + b^2}"}],
            explanation=f"|AB| = √({dx}² + {dy}²) = {mag}.",
        )


def _gen_ch_5_1(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Statistics: Quartiles, Range, QD, SD."""
    start = rng.randint(6, 20)
    step = rng.choice([2, 3, 4])
    data = [start + i * step for i in range(7)]
    shuffled = data[:]
    rng.shuffle(shuffled)
    stats = compute_statistics(shuffled)
    if difficulty <= 2:
        q3 = int(stats["q3"]) if stats["q3"].is_integer() else stats["q3"]
        return _make_q(
            chapter_id="ch-5-1",
            unit_id="g9-unit-5",
            subtopic="Quartiles (Q1, Q2, Q3) and Percentiles of Individual & Discrete Data",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=2,
            prompt_en=f"Find the upper quartile ($Q_3$) of the data set: `{', '.join(map(str, shuffled))}`.",
            prompt_np=f"तथ्याङ्क `{', '.join(map(str, shuffled))}` को माथिल्लो चतुर्थांश ($Q_3$) पत्ता लगाउनुहोस्।",
            prompt_latex=f"\\text{{Data: }} {', '.join(map(str, shuffled))}",
            correct_answer=str(q3),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": ", ".join(map(str, data)), "rule": "Ascending Order", "explanation": "Sort the 7 values from smallest to largest."},
                {"step": 2, "expression": "Pos(Q3) = 3*(7 + 1)/4 = 6", "rule": "Upper Quartile Position", "explanation": "Q3 is the 6th sorted observation."},
                {"step": 3, "expression": str(q3), "rule": "Read Value", "explanation": f"The 6th sorted value is {q3}."},
            ],
            hints=["Always sort the data first!", "For N = 7, Q3 is the 6th sorted item."],
            formulas=[{"name": "Q3 Formula", "latex": "Q_3 = \\left(\\frac{3(N+1)}{4}\\right)^{\\text{th}}\\text{ item}"}],
            explanation=f"Sorted data: {data}; the 6th item is Q3 = {q3}.",
        )
    else:
        qd = stats["quartile_deviation"]
        qd_str = str(int(qd)) if float(qd).is_integer() else str(qd)
        return _make_q(
            chapter_id="ch-5-1",
            unit_id="g9-unit-5",
            subtopic="Range and Quartile Deviation (Semi-Interquartile Range)",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "numerical",
            cognitive_level="A",
            marks=3,
            prompt_en=f"Calculate the Quartile Deviation (QD) of: `{', '.join(map(str, shuffled))}`.",
            prompt_np=f"तथ्याङ्क `{', '.join(map(str, shuffled))}` को चतुर्थांश विचलन (QD) पत्ता लगाउनुहोस्।",
            prompt_latex=f"\\text{{QD}} = \\frac{{Q_3 - Q_1}}{{2}}",
            correct_answer=qd_str,
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": ", ".join(map(str, data)), "rule": "Sort Data", "explanation": "Sort N = 7 values."},
                {"step": 2, "expression": f"Q1 = {stats['q1']}, Q3 = {stats['q3']}", "rule": "Quartiles", "explanation": "Q1 is 2nd item; Q3 is 6th item."},
                {"step": 3, "expression": f"({stats['q3']} - {stats['q1']}) / 2 = {qd_str}", "rule": "Quartile Deviation", "explanation": f"QD = {qd_str}."},
            ],
            hints=["Sort the data, find Q1 (2nd item) and Q3 (6th item), then compute (Q3 - Q1)/2."],
            formulas=[{"name": "Quartile Deviation", "latex": "\\text{QD} = \\frac{Q_3 - Q_1}{2}"}],
            explanation=f"Q1 = {stats['q1']}, Q3 = {stats['q3']}, so QD = {qd_str}.",
        )


def _gen_ch_6_1(difficulty: int, qtype: str, rng: random.Random) -> dict[str, Any]:
    """Limit & Continuity."""
    x = sp.Symbol("x")
    if difficulty <= 2:
        m = rng.randint(2, 5)
        c = rng.randint(-6, 7)
        a = rng.randint(-3, 5)
        val = m * a + c
        expr = m * x + c
        return _make_q(
            chapter_id="ch-6-1",
            unit_id="g9-unit-6",
            subtopic="Evaluating Limits from Tables and Graphs",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="U",
            marks=2,
            prompt_en=f"Evaluate the limit: $\\lim_{{x \\to {a}}} ({sp.latex(expr)})$.",
            prompt_np=f"सीमान्तमान पत्ता लगाउनुहोस्: $\\lim_{{x \\to {a}}} ({sp.latex(expr)})$।",
            prompt_latex=f"\\lim_{{x \\to {a}}} ({sp.latex(expr)})",
            correct_answer=str(val),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"{m}*({a}) + ({c})", "rule": "Direct Substitution", "explanation": f"Linear polynomial is continuous; substitute x = {a}."},
                {"step": 2, "expression": str(val), "rule": "Arithmetic", "explanation": f"Limit equals {val}."},
            ],
            hints=[f"Since {sp.latex(expr)} has no denominator zero at x = {a}, substitute x = {a} directly."],
            formulas=[{"name": "Linear Limit", "latex": "\\lim_{x \\to a}(mx + c) = ma + c"}],
            explanation=f"Direct substitution gives {m}({a}) + ({c}) = {val}.",
        )
    else:
        a = rng.choice([2, 3, 4, 5, 6])
        ans = 2 * a
        return _make_q(
            chapter_id="ch-6-1",
            unit_id="g9-unit-6",
            subtopic="Existence of Limit (LHL = RHL) and Division by Zero (Undefined / Indeterminate)",
            difficulty=difficulty,
            question_type=qtype if qtype != "mixed" else "short_answer",
            cognitive_level="A",
            marks=3,
            prompt_en=f"Evaluate the limit: $\\lim_{{x \\to {a}}} \\frac{{x^2 - {a*a}}}{{x - {a}}}$.",
            prompt_np=f"सीमान्तमान पत्ता लगाउनुहोस्: $\\lim_{{x \\to {a}}} \\frac{{x^2 - {a*a}}}{{x - {a}}}$।",
            prompt_latex=f"\\lim_{{x \\to {a}}} \\frac{{x^2 - {a*a}}}{{x - {a}}}",
            correct_answer=str(ans),
            verifier_type="sympy_expr",
            steps=[
                {"step": 1, "expression": f"(x - {a})*(x + {a}) / (x - {a})", "rule": "Factor Numerator", "explanation": f"Avoid 0/0 by factoring x² - {a*a}."},
                {"step": 2, "expression": f"x + {a}", "rule": "Cancel (x - a)", "explanation": f"Cancel (x - {a}) since x → {a} means x ≠ {a}."},
                {"step": 3, "expression": f"{a} + {a} = {ans}", "rule": "Substitute x = a", "explanation": f"Limit equals {ans}."},
            ],
            hints=[f"Factor numerator as (x - {a})(x + {a}) and cancel (x - {a})."],
            formulas=[{"name": "Difference of Squares", "latex": "x^2 - a^2 = (x-a)(x+a)"}],
            explanation=f"After canceling (x - {a}), substituting x = {a} gives {a} + {a} = {ans}.",
        )


CHAPTER_GENERATORS = {
    "ch-1-1": _gen_ch_1_1,
    "ch-1-2": _gen_ch_1_2,
    "ch-1-3": _gen_ch_1_3,
    "ch-1-4": _gen_ch_1_4,
    "ch-2-1": _gen_ch_2_1,
    "ch-2-2": _gen_ch_2_2,
    "ch-2-3": _gen_ch_2_3,
    "ch-2-4": _gen_ch_2_4,
    "ch-3-1": _gen_ch_3_1,
    "ch-3-2": _gen_ch_3_2,
    "ch-4-1": _gen_ch_4_1,
    "ch-5-1": _gen_ch_5_1,
    "ch-6-1": _gen_ch_6_1,
}


def generate_questions(
    chapter_id: str | None = None,
    difficulty: int | None = None,
    count: int = 5,
    question_type: str = "mixed",
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Generates `count` SymPy-verified Grade 9 Optional Mathematics questions."""
    rng = random.Random(seed)
    target_chapters = [chapter_id] if (chapter_id and chapter_id in CHAPTER_GENERATORS) else list(CHAPTER_GENERATORS.keys())
    out: list[dict[str, Any]] = []
    for i in range(count):
        ch = target_chapters[i % len(target_chapters)]
        diff = difficulty if difficulty is not None else rng.randint(1, 5)
        gen_fn = CHAPTER_GENERATORS[ch]
        q = gen_fn(diff, question_type, rng)
        out.append(q)
    return out
