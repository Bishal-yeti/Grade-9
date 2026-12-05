"""
Deterministic Symbolic & Numerical Mathematical Verification Engine.
Powered by SymPy and NumPy. Recognizes algebraic, geometric, matrix, vector,
trigonometric, statistical, and equation equivalences reliably without relying on an LLM.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

# Standard symbols pre-registered for Grade 9 Optional Mathematics
KNOWN_LOCALS: dict[str, Any] = {
    "x": sp.Symbol("x", real=True),
    "y": sp.Symbol("y", real=True),
    "z": sp.Symbol("z", real=True),
    "a": sp.Symbol("a", real=True),
    "b": sp.Symbol("b", real=True),
    "c": sp.Symbol("c", real=True),
    "k": sp.Symbol("k", real=True),
    "m": sp.Symbol("m", real=True),
    "n": sp.Symbol("n", real=True),
    "p": sp.Symbol("p", real=True),
    "q": sp.Symbol("q", real=True),
    "r": sp.Symbol("r", real=True),
    "t": sp.Symbol("t", real=True),
    "theta": sp.Symbol("theta", real=True),
    "A": sp.Symbol("A", real=True),
    "B": sp.Symbol("B", real=True),
    "pi": sp.pi,
    "oo": sp.oo,
    "inf": sp.oo,
    "sqrt": sp.sqrt,
    "cbrt": lambda v: sp.cbrt(v),
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "cot": sp.cot,
    "sec": sp.sec,
    "csc": sp.csc,
    "cosec": sp.csc,
    "abs": sp.Abs,
    "Abs": sp.Abs,
}


@dataclass
class VerificationResult:
    is_equivalent: bool
    confidence: str  # "verified" | "uncertain" | "invalid_syntax"
    verifier_used: str
    student_normalized: str = ""
    expected_normalized: str = ""
    details: str = ""
    error_category: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


def _replace_latex_frac(expr: str) -> str:
    """Recursively converts \\frac{num}{den} into ((num)/(den))."""
    pattern = re.compile(r"\\d?frac\s*\{")
    while True:
        match = pattern.search(expr)
        if not match:
            break
        start = match.start()
        idx = match.end()
        depth = 1
        num_chars = []
        while idx < len(expr) and depth > 0:
            ch = expr[idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    idx += 1
                    break
            if depth > 0:
                num_chars.append(ch)
            idx += 1
        while idx < len(expr) and expr[idx].isspace():
            idx += 1
        if idx >= len(expr) or expr[idx] != "{":
            break
        idx += 1
        depth = 1
        den_chars = []
        while idx < len(expr) and depth > 0:
            ch = expr[idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    idx += 1
                    break
            if depth > 0:
                den_chars.append(ch)
            idx += 1
        replacement = f"(({''.join(num_chars)})/({''.join(den_chars)}))"
        expr = expr[:start] + replacement + expr[idx:]
    return expr


def _replace_latex_sqrt(expr: str) -> str:
    """Converts \\sqrt[n]{x} and \\sqrt{x} into SymPy-parseable form."""
    expr = re.sub(r"\\sqrt\s*\[([^\]]+)\]\s*\{([^}]+)\}", r"((\2)**(1/(\1)))", expr)
    while "\\sqrt{" in expr:
        idx = expr.index("\\sqrt{")
        pos = idx + 6
        depth = 1
        inner = []
        while pos < len(expr) and depth > 0:
            ch = expr[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    pos += 1
                    break
            if depth > 0:
                inner.append(ch)
            pos += 1
        expr = expr[:idx] + f"sqrt({''.join(inner)})" + expr[pos:]
    return expr


def normalize_math_text(raw: str) -> str:
    """Converts user math / LaTeX / Unicode input into clean SymPy syntax."""
    if not raw:
        return ""
    s = raw.strip()
    # Strip surrounding LaTeX delimiters
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace("\\(", "").replace("\\)", "").replace("\\[", "").replace("\\]", "")
    s = s.replace("\\left", "").replace("\\right", "")
    # Unicode operators & superscripts
    superscript_map = {
        "⁰": "**0", "¹": "**1", "²": "**2", "³": "**3", "⁴": "**4",
        "⁵": "**5", "⁶": "**6", "⁷": "**7", "⁸": "**8", "⁹": "**9",
    }
    for uni, rep in superscript_map.items():
        s = s.replace(uni, rep)
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    s = s.replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("π", "pi").replace("θ", "theta").replace("∞", "oo")
    s = s.replace("≤", "<=").replace("≥", ">=").replace("≠", "!=")
    s = s.replace("√", "sqrt")
    # LaTeX commands
    s = _replace_latex_frac(s)
    s = _replace_latex_sqrt(s)
    s = s.replace("\\cdot", "*").replace("\\times", "*").replace("\\div", "/")
    s = s.replace("\\pi", "pi").replace("\\theta", "theta").replace("\\infty", "oo")
    s = s.replace("\\le", "<=").replace("\\leq", "<=").replace("\\ge", ">=").replace("\\geq", ">=")
    # Trig functions in LaTeX (including \sin^2\theta)
    for fn in ["cosec", "sin", "cos", "tan", "cot", "sec", "csc"]:
        s = re.sub(rf"\\?{fn}\s*\^(\d+)\s*\(?([a-zA-Z0-9_]+)\)?", rf"({fn}(\2)**\1)", s)
        s = s.replace(f"\\{fn}", fn)
    # Degrees conversion: e.g. 30° or 30^\circ -> (30*pi/180)
    s = re.sub(r"(\d+(?:\.\d+)?)\s*(?:°|\^?\\circ|\s*deg\b)", r"(\1*pi/180)", s)
    # Remove LaTeX spacing / text wrappers
    s = re.sub(r"\\(?:text|mathrm|mathbf)\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[,;:! ]", " ", s)
    # Braces used as grouping in exponents: x^{2} -> x**(2)
    s = re.sub(r"\^\{([^}]+)\}", r"**(\1)", s)
    s = s.replace("{", "(").replace("}", ")")
    # Strip trailing units like "cm", "units", "sq. units", "rad" when standalone
    s = re.sub(r"\b(?:cm|m|units?|radians?|rad|grades?|g)\b\.?$", "", s.strip(), flags=re.IGNORECASE).strip()
    # Handle sqrt without parens: sqrt3 -> sqrt(3)
    s = re.sub(r"sqrt\s*(\d+|[a-zA-Z])", r"sqrt(\1)", s)
    # Handle trig without parens: sin theta -> sin(theta), cos x -> cos(x)
    for fn in ["cosec", "sin", "cos", "tan", "cot", "sec", "csc"]:
        s = re.sub(rf"\b{fn}\s+(theta|[a-zA-Z])\b", rf"{fn}(\1)", s)
    return s.strip()


def safe_parse_expr(raw: str) -> sp.Expr | None:
    """Safely parses a mathematical expression into a SymPy Expr."""
    norm = normalize_math_text(raw)
    if not norm:
        return None
    # Strip leading "ans =", "y =", "f(x) =" only when requested by caller; here parse pure expr
    try:
        return parse_expr(norm, local_dict=KNOWN_LOCALS, transformations=TRANSFORMATIONS, evaluate=True)
    except Exception:
        return None


def _parse_equation(raw: str) -> tuple[sp.Expr, sp.Expr] | None:
    norm = normalize_math_text(raw)
    if "=" not in norm or "<=" in norm or ">=" in norm or "!=" in norm:
        return None
    parts = norm.split("=")
    if len(parts) != 2:
        return None
    lhs = safe_parse_expr(parts[0])
    rhs = safe_parse_expr(parts[1])
    if lhs is None or rhs is None:
        return None
    return lhs, rhs


def _parse_matrix(raw: str) -> sp.Matrix | None:
    """Parses matrix from [[1,2],[3,4]] or LaTeX \\begin{pmatrix}1 & 2 \\\\ 3 & 4\\end{pmatrix}."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    # LaTeX pmatrix / bmatrix
    m = re.search(r"\\begin\{[pbvB]?matrix\}(.*?)\\end\{[pbvB]?matrix\}", s, re.DOTALL)
    if m:
        body = m.group(1).strip()
        rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
        parsed_rows = []
        for row in rows:
            cols = [safe_parse_expr(c.strip()) for c in row.split("&")]
            if any(v is None for v in cols):
                return None
            parsed_rows.append(cols)
        return sp.Matrix(parsed_rows) if parsed_rows else None

    # Bracket list [[1, 2], [3, 4]]
    if s.startswith("[") and s.endswith("]"):
        try:
            inner = s[1:-1].strip()
            if inner.startswith("["):
                row_strs = re.findall(r"\[([^\]]+)\]", inner)
                parsed_rows = []
                for r in row_strs:
                    cols = [safe_parse_expr(c.strip()) for c in r.split(",")]
                    if any(v is None for v in cols):
                        return None
                    parsed_rows.append(cols)
                return sp.Matrix(parsed_rows) if parsed_rows else None
        except Exception:
            return None
    return None


def _parse_vector(raw: str) -> tuple[sp.Expr, sp.Expr] | None:
    """Parses 2D vector from (a, b), <a, b>, [a, b], \\binom{a}{b}, or a*i + b*j."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    # LaTeX pmatrix column vector
    mat = _parse_matrix(s)
    if mat is not None and mat.shape in ((2, 1), (1, 2)):
        flat = list(mat)
        return flat[0], flat[1]
    # \binom{a}{b}
    bm = re.search(r"\\binom\{([^}]+)\}\{([^}]+)\}", s)
    if bm:
        a, b = safe_parse_expr(bm.group(1)), safe_parse_expr(bm.group(2))
        if a is not None and b is not None:
            return a, b
    # (a, b) or <a, b> or [a, b]
    pm = re.match(r"^[\(\<\[]\s*([^,]+)\s*,\s*([^,]+)\s*[\)\>\]]$", s)
    if pm:
        a, b = safe_parse_expr(pm.group(1)), safe_parse_expr(pm.group(2))
        if a is not None and b is not None:
            return a, b
    # i, j component form: e.g. 3i - 4j or 3\vec{i} + 4\vec{j}
    cleaned = re.sub(r"\\vec\{([ijxy])\}", r"\1", s)
    cleaned = re.sub(r"\\hat\{([ij])\}", r"\1", cleaned)
    if re.search(r"[ij]", cleaned):
        i_sym, j_sym = sp.Symbol("__vi"), sp.Symbol("__vj")
        tmp = re.sub(r"\bi\b", "__vi", cleaned)
        tmp = re.sub(r"\bj\b", "__vj", tmp)
        # Also support 3i -> 3*__vi
        tmp = re.sub(r"(\d)\s*i\b", r"\1*__vi", tmp)
        tmp = re.sub(r"(\d)\s*j\b", r"\1*__vj", tmp)
        try:
            expr = parse_expr(
                normalize_math_text(tmp),
                local_dict={**KNOWN_LOCALS, "__vi": i_sym, "__vj": j_sym},
                transformations=TRANSFORMATIONS,
            )
            expanded = sp.expand(expr)
            return expanded.coeff(i_sym), expanded.coeff(j_sym)
        except Exception:
            return None
    return None


def _parse_tuple_or_assignments(raw: str) -> dict[str, sp.Expr] | list[sp.Expr] | None:
    """Parses ordered pair (3, 4) or variable assignments 'x = 3, y = 4'."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    # Assignment format: x = 5, y = 4 or x=5 and y=4
    if "=" in s and ("," in s or " and " in s.lower() or ";" in s):
        parts = re.split(r"[,;]|\band\b", s, flags=re.IGNORECASE)
        assigns: dict[str, sp.Expr] = {}
        for part in parts:
            if "=" not in part:
                return None
            k, v = part.split("=", 1)
            val = safe_parse_expr(v)
            if val is None:
                return None
            assigns[k.strip().lower()] = val
        return assigns if assigns else None
    # Ordered pair (a, b)
    pm = re.match(r"^\(\s*(.+)\s*\)$", s)
    if pm and "," in pm.group(1):
        items = [safe_parse_expr(p.strip()) for p in pm.group(1).split(",")]
        if all(it is not None for it in items):
            return items  # type: ignore[return-value]
    return None


def _are_sympy_exprs_equivalent(e1: sp.Expr, e2: sp.Expr, tol: float = 1e-7) -> bool:
    """Checks exact symbolic equivalence, trig simplification, and numerical sampling fallback."""
    try:
        diff = sp.simplify(e1 - e2)
        if diff == 0:
            return True
    except Exception:
        pass
    try:
        if sp.expand(e1 - e2) == 0:
            return True
    except Exception:
        pass
    try:
        if sp.trigsimp(e1 - e2) == 0:
            return True
    except Exception:
        pass
    try:
        if sp.radsimp(sp.simplify(e1 - e2)) == 0:
            return True
    except Exception:
        pass
    try:
        d_pow = sp.simplify(sp.powdenest(e1, force=True) - sp.powdenest(e2, force=True))
        if d_pow == 0:
            return True
    except Exception:
        pass
    # Numerical evaluation check for constants or 1-3 variable expressions
    free_syms = list((e1.free_symbols | e2.free_symbols))
    if not free_syms:
        try:
            v1 = complex(e1.evalf())
            v2 = complex(e2.evalf())
            return abs(v1 - v2) < tol
        except Exception:
            return False
    if len(free_syms) <= 3:
        # Use positive real points when fractional powers/radicals are present (standard school surd domain)
        has_frac_power = any(
            isinstance(node, sp.Pow) and not node.exp.is_integer
            for node in (list(sp.preorder_traversal(e1)) + list(sp.preorder_traversal(e2)))
        )
        test_points = [0.37, 1.13, 2.41, 3.19, 4.71] if has_frac_power else [0.37, 1.13, 2.41, -0.73, 3.19]
        matched = 0
        for idx in range(5):
            subs = {sym: test_points[(idx + s_i) % len(test_points)] for s_i, sym in enumerate(free_syms)}
            try:
                v1 = complex(e1.subs(subs).evalf())
                v2 = complex(e2.subs(subs).evalf())
                if math.isnan(v1.real) or math.isnan(v2.real):
                    continue
                if abs(v1 - v2) > tol:
                    return False
                matched += 1
            except Exception:
                continue
        return matched >= 3
    return False


def verify_answer(
    student_raw: str,
    expected_raw: str,
    verifier_type: str = "sympy_expr",
    accepted_equivalents: list[str] | None = None,
) -> VerificationResult:
    """
    Verifies a student answer against an expected mathematical answer using
    SymPy symbolic equivalence, equation scaling equivalence, matrix/vector/tuple
    comparison, or exact MCQ matching.
    """
    student_clean = (student_raw or "").strip()
    expected_clean = (expected_raw or "").strip()
    if not student_clean:
        return VerificationResult(
            is_equivalent=False,
            confidence="verified",
            verifier_used=verifier_type,
            details="No answer provided.",
            error_category="Missing steps",
        )

    candidates = [expected_clean] + (accepted_equivalents or [])

    # 1. Multiple Choice / Exact Text
    if verifier_type == "mcq":
        s_low = student_clean.lower().strip(". )")
        for cand in candidates:
            c_low = cand.lower().strip(". )")
            if s_low == c_low or s_low.startswith(c_low + ".") or c_low.startswith(s_low + "."):
                return VerificationResult(
                    is_equivalent=True,
                    confidence="verified",
                    verifier_used="mcq",
                    student_normalized=student_clean,
                    expected_normalized=expected_clean,
                    details="Selected the correct option.",
                )
        # Also allow symbolic match against MCQ value
        s_expr = safe_parse_expr(student_clean)
        e_expr = safe_parse_expr(expected_clean)
        if s_expr is not None and e_expr is not None and _are_sympy_exprs_equivalent(s_expr, e_expr):
            return VerificationResult(
                is_equivalent=True,
                confidence="verified",
                verifier_used="mcq_sympy",
                student_normalized=str(s_expr),
                expected_normalized=str(e_expr),
                details="Answer matches the expected option value mathematically.",
            )
        return VerificationResult(
            is_equivalent=False,
            confidence="verified",
            verifier_used="mcq",
            student_normalized=student_clean,
            expected_normalized=expected_clean,
            details=f"Expected '{expected_clean}', received '{student_clean}'.",
            error_category="Conceptual misunderstanding",
        )

    # 2. Matrix Comparison
    if verifier_type == "matrix":
        s_mat = _parse_matrix(student_clean)
        e_mat = _parse_matrix(expected_clean)
        if s_mat is not None and e_mat is not None:
            if s_mat.shape != e_mat.shape:
                return VerificationResult(
                    is_equivalent=False,
                    confidence="verified",
                    verifier_used="matrix",
                    student_normalized=str(s_mat.tolist()),
                    expected_normalized=str(e_mat.tolist()),
                    details=f"Matrix order mismatch: got {s_mat.shape[0]}×{s_mat.shape[1]}, expected {e_mat.shape[0]}×{e_mat.shape[1]}.",
                    error_category="Conceptual misunderstanding",
                )
            equal = all(_are_sympy_exprs_equivalent(s_mat[i, j], e_mat[i, j]) for i in range(s_mat.rows) for j in range(s_mat.cols))
            return VerificationResult(
                is_equivalent=equal,
                confidence="verified",
                verifier_used="matrix",
                student_normalized=str(s_mat.tolist()),
                expected_normalized=str(e_mat.tolist()),
                details="Matrix matches element-by-element." if equal else "One or more matrix entries differ from the expected result.",
                error_category="" if equal else "Arithmetic",
            )

    # 3. Vector Comparison
    if verifier_type == "vector":
        s_vec = _parse_vector(student_clean)
        e_vec = _parse_vector(expected_clean)
        if s_vec is not None and e_vec is not None:
            ok = _are_sympy_exprs_equivalent(s_vec[0], e_vec[0]) and _are_sympy_exprs_equivalent(s_vec[1], e_vec[1])
            sign_flip = _are_sympy_exprs_equivalent(s_vec[0], -e_vec[0]) and _are_sympy_exprs_equivalent(s_vec[1], -e_vec[1])
            return VerificationResult(
                is_equivalent=ok,
                confidence="verified",
                verifier_used="vector",
                student_normalized=f"({s_vec[0]}, {s_vec[1]})",
                expected_normalized=f"({e_vec[0]}, {e_vec[1]})",
                details="Vector components match." if ok else ("Vector direction is reversed (opposite signs)." if sign_flip else "Vector components do not match."),
                error_category="" if ok else ("Sign errors" if sign_flip else "Calculation errors"),
            )

    # 4. Tuple / Ordered Pair / Variable Assignments (e.g. x=5, y=4 or (5, 4))
    if verifier_type == "tuple":
        s_tup = _parse_tuple_or_assignments(student_clean)
        e_tup = _parse_tuple_or_assignments(expected_clean)
        if s_tup is not None and e_tup is not None:
            if isinstance(s_tup, dict) and isinstance(e_tup, dict):
                ok = set(s_tup.keys()) == set(e_tup.keys()) and all(
                    _are_sympy_exprs_equivalent(s_tup[k], e_tup[k]) for k in e_tup
                )
            elif isinstance(s_tup, list) and isinstance(e_tup, list):
                ok = len(s_tup) == len(e_tup) and all(
                    _are_sympy_exprs_equivalent(a, b) for a, b in zip(s_tup, e_tup)
                )
            elif isinstance(s_tup, list) and isinstance(e_tup, dict):
                vals = list(e_tup.values())
                ok = len(s_tup) == len(vals) and all(_are_sympy_exprs_equivalent(a, b) for a, b in zip(s_tup, vals))
            elif isinstance(s_tup, dict) and isinstance(e_tup, list):
                vals = list(s_tup.values())
                ok = len(vals) == len(e_tup) and all(_are_sympy_exprs_equivalent(a, b) for a, b in zip(vals, e_tup))
            else:
                ok = False
            return VerificationResult(
                is_equivalent=ok,
                confidence="verified",
                verifier_used="tuple",
                student_normalized=str(s_tup),
                expected_normalized=str(e_tup),
                details="All ordered pair / variable values match." if ok else "Ordered pair / variable values do not match.",
                error_category="" if ok else "Algebraic manipulation",
            )

    # 5. Equation Equivalence (e.g., 2x + 3y = 6  <==>  4x + 6y - 12 = 0  <==>  y = -2/3 x + 2)
    if verifier_type == "equation" or ("=" in expected_clean and "=" in student_clean):
        s_eq = _parse_equation(student_clean)
        e_eq = _parse_equation(expected_clean)
        if s_eq is not None and e_eq is not None:
            f_s = sp.simplify(s_eq[0] - s_eq[1])
            f_e = sp.simplify(e_eq[0] - e_eq[1])
            if f_s == 0 and f_e == 0:
                return VerificationResult(True, "verified", "equation", str(f_s), str(f_e), "Identities match.")
            if f_s != 0 and f_e != 0:
                ratio = sp.simplify(f_s / f_e)
                is_const_ratio = len(ratio.free_symbols) == 0 and ratio != 0
                if is_const_ratio:
                    return VerificationResult(
                        is_equivalent=True,
                        confidence="verified",
                        verifier_used="equation",
                        student_normalized=f"{f_s} = 0",
                        expected_normalized=f"{f_e} = 0",
                        details="Equations represent the exact same mathematical relationship (equivalent up to non-zero constant scaling or rearrangement).",
                    )
                # Also compare solution sets for single-variable equations
                syms = list(f_e.free_symbols)
                if len(syms) == 1 and f_s.free_symbols == f_e.free_symbols:
                    try:
                        sol_s = sp.solve(f_s, syms[0])
                        sol_e = sp.solve(f_e, syms[0])
                        if len(sol_s) == len(sol_e) and all(
                            any(_are_sympy_exprs_equivalent(a, b) for b in sol_e) for a in sol_s
                        ):
                            return VerificationResult(
                                is_equivalent=True,
                                confidence="verified",
                                verifier_used="equation_roots",
                                student_normalized=str(sol_s),
                                expected_normalized=str(sol_e),
                                details="Both equations have identical solution sets.",
                            )
                    except Exception:
                        pass
            return VerificationResult(
                is_equivalent=False,
                confidence="verified",
                verifier_used="equation",
                student_normalized=f"{f_s} = 0",
                expected_normalized=f"{f_e} = 0",
                details="The equations are not mathematically equivalent.",
                error_category="Algebraic manipulation",
            )

    # 6. Symbolic / Numeric Expression Equivalence (default)
    # Strip optional "x =" prefix if expected is just a value (e.g. student writes "x = 5", expected is "5")
    s_for_expr = student_clean
    if "=" in s_for_expr and "=" not in expected_clean:
        lhs_part, rhs_part = s_for_expr.split("=", 1)
        if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_()]*", lhs_part.strip()):
            s_for_expr = rhs_part.strip()

    s_expr = safe_parse_expr(s_for_expr)
    for cand in candidates:
        c_for_expr = cand
        if "=" in c_for_expr and "=" not in s_for_expr:
            lhs_p, rhs_p = c_for_expr.split("=", 1)
            if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_()]*", lhs_p.strip()):
                c_for_expr = rhs_p.strip()
        e_expr = safe_parse_expr(c_for_expr)
        if s_expr is not None and e_expr is not None:
            if _are_sympy_exprs_equivalent(s_expr, e_expr):
                return VerificationResult(
                    is_equivalent=True,
                    confidence="verified",
                    verifier_used="sympy_expr",
                    student_normalized=str(sp.simplify(s_expr)),
                    expected_normalized=str(sp.simplify(e_expr)),
                    details="Mathematically equivalent expression verified symbolically via SymPy.",
                )
            # Detect pure sign error (student answer == -expected)
            if _are_sympy_exprs_equivalent(s_expr, -e_expr) and e_expr != 0:
                return VerificationResult(
                    is_equivalent=False,
                    confidence="verified",
                    verifier_used="sympy_expr",
                    student_normalized=str(s_expr),
                    expected_normalized=str(e_expr),
                    details="Sign error detected: your result is the exact negative of the expected answer.",
                    error_category="Sign errors",
                )

    # Fallback normalized string match for sets / qualitative answers (e.g. "Circle", "Translation")
    def _compact(t: str) -> str:
        return re.sub(r"\s+", "", t.lower())

    for cand in candidates:
        if _compact(student_clean) == _compact(cand):
            return VerificationResult(
                is_equivalent=True,
                confidence="verified",
                verifier_used="normalized_text",
                student_normalized=student_clean,
                expected_normalized=cand,
                details="Matches expected answer.",
            )

    if s_expr is None:
        return VerificationResult(
            is_equivalent=False,
            confidence="uncertain" if verifier_type == "proof_steps" else "invalid_syntax",
            verifier_used="sympy_expr",
            student_normalized=student_clean,
            expected_normalized=expected_clean,
            details=(
                "Could not reliably parse this proof/text statement symbolically; manual or step-level inspection is required."
                if verifier_type == "proof_steps"
                else f"Could not parse '{student_clean}' as a valid mathematical expression matching expected form '{expected_clean}'."
            ),
            error_category="Misinterpretation",
        )

    return VerificationResult(
        is_equivalent=False,
        confidence="verified",
        verifier_used="sympy_expr",
        student_normalized=str(s_expr),
        expected_normalized=expected_clean,
        details=f"Your expression simplifies to {sp.simplify(s_expr)}, which is not equivalent to {expected_clean}.",
        error_category="Calculation errors",
    )


def verify_step_transition(prev_raw: str, curr_raw: str) -> dict[str, Any]:
    """
    Checks whether a student's algebraic transition from `prev_raw` to `curr_raw`
    preserves mathematical equivalence (either expression -> expression or equation -> equation).
    """
    prev_clean = (prev_raw or "").strip()
    curr_clean = (curr_raw or "").strip()
    if not prev_clean or not curr_clean:
        return {"valid": None, "confidence": "uncertain", "reason": "Insufficient expressions to compare."}

    # Equation-to-equation transition
    prev_eq = _parse_equation(prev_clean)
    curr_eq = _parse_equation(curr_clean)
    if prev_eq and curr_eq:
        res = verify_answer(curr_clean, prev_clean, verifier_type="equation")
        if res.is_equivalent:
            return {"valid": True, "confidence": "verified", "reason": "Valid equivalent equation transformation."}
        # Check if student forgot to flip sign on transposition: e.g. a + b = c -> a = c + b
        p_diff = sp.simplify(prev_eq[0] - prev_eq[1])
        c_diff = sp.simplify(curr_eq[0] - curr_eq[1])
        if _are_sympy_exprs_equivalent(p_diff, -c_diff):
            return {"valid": True, "confidence": "verified", "reason": "Valid equivalent equation (multiplied by -1)."}
        return {
            "valid": False,
            "confidence": "verified",
            "error_category": "Sign errors" if "sign" in res.details.lower() else "Algebraic manipulation",
            "reason": f"Equation changed meaning from `{prev_clean}` to `{curr_clean}`. Check sign changes when moving terms across '=' or arithmetic operations.",
        }

    # Expression-to-expression transition (e.g., expanding, factoring, simplifying)
    p_expr = safe_parse_expr(prev_clean)
    c_expr = safe_parse_expr(curr_clean)
    if p_expr is not None and c_expr is not None:
        if _are_sympy_exprs_equivalent(p_expr, c_expr):
            return {"valid": True, "confidence": "verified", "reason": "Algebraically equivalent step."}
        if _are_sympy_exprs_equivalent(p_expr, -c_expr):
            return {
                "valid": False,
                "confidence": "verified",
                "error_category": "Sign errors",
                "reason": f"Sign error: `{curr_clean}` is the negative of `{prev_clean}`.",
            }
        # Arithmetic vs Algebraic categorization
        is_numeric = len(p_expr.free_symbols | c_expr.free_symbols) == 0
        return {
            "valid": False,
            "confidence": "verified",
            "error_category": "Arithmetic" if is_numeric else "Algebraic manipulation",
            "reason": f"Step `{curr_clean}` is not mathematically equivalent to previous step `{prev_clean}`.",
        }

    return {
        "valid": None,
        "confidence": "uncertain",
        "reason": "Step contains prose or notation that cannot be symbolically compared with certainty.",
    }


# --- Utility symbolic calculators exposed via API & Question Generator ---

def compute_statistics(values: list[float]) -> dict[str, Any]:
    """Computes Grade 9 CDC statistics: sorted data, Q1, Median, Q3, Range, QD, MD from mean, SD."""
    arr = np.sort(np.array(values, dtype=float))
    n = len(arr)
    if n == 0:
        return {}

    def _cdc_percentile_position(pos: float) -> float:
        """CDC Nepal individual series interpolation: pos is 1-indexed."""
        idx_low = int(math.floor(pos)) - 1
        frac = pos - math.floor(pos)
        idx_low = max(0, min(n - 1, idx_low))
        idx_high = min(n - 1, idx_low + 1)
        return float(arr[idx_low] + frac * (arr[idx_high] - arr[idx_low]))

    q1 = _cdc_percentile_position((n + 1) / 4.0)
    median = _cdc_percentile_position((n + 1) / 2.0)
    q3 = _cdc_percentile_position(3.0 * (n + 1) / 4.0)
    mean = float(np.mean(arr))
    data_range = float(arr[-1] - arr[0])
    qd = (q3 - q1) / 2.0
    md_mean = float(np.mean(np.abs(arr - mean)))
    sd_pop = float(np.sqrt(np.mean((arr - mean) ** 2)))
    return {
        "n": n,
        "sorted": [float(v) for v in arr],
        "min": float(arr[0]),
        "q1": round(q1, 4),
        "median": round(median, 4),
        "q3": round(q3, 4),
        "max": float(arr[-1]),
        "mean": round(mean, 4),
        "range": round(data_range, 4),
        "quartile_deviation": round(qd, 4),
        "mean_deviation": round(md_mean, 4),
        "standard_deviation": round(sd_pop, 4),
    }


def symbolic_toolkit(operation: str, expression: str, variable: str = "x") -> dict[str, Any]:
    """Deterministic SymPy helper for simplification, expansion, factoring, solving, and substitution."""
    expr = safe_parse_expr(expression)
    sym = sp.Symbol(variable, real=True)
    if operation == "solve":
        eq = _parse_equation(expression)
        if eq is not None:
            sols = sp.solve(eq[0] - eq[1], sym)
            return {"ok": True, "result": [str(s) for s in sols], "latex": ", ".join(sp.latex(s) for s in sols)}
        if expr is not None:
            sols = sp.solve(expr, sym)
            return {"ok": True, "result": [str(s) for s in sols], "latex": ", ".join(sp.latex(s) for s in sols)}
        return {"ok": False, "error": "Invalid equation or expression."}

    if expr is None:
        return {"ok": False, "error": "Could not parse expression."}

    if operation == "simplify":
        res = sp.simplify(expr)
    elif operation == "expand":
        res = sp.expand(expr)
    elif operation == "factor":
        res = sp.factor(expr)
    else:
        return {"ok": False, "error": f"Unsupported operation: {operation}"}

    return {"ok": True, "result": str(res), "latex": sp.latex(res)}
