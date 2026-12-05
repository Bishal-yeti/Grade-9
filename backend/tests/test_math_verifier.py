"""Comprehensive mathematical verification & equivalence tests (Phase 12)."""
import pytest
from app.engines.math_verifier import (
    compute_statistics,
    symbolic_toolkit,
    verify_answer,
    verify_step_transition,
)


class TestEquivalenceAndAlgebra:
    def test_factored_and_expanded_polynomial_equivalence(self):
        res = verify_answer("(x + 2)(x + 3)", "x^2 + 5x + 6")
        assert res.is_equivalent is True
        assert res.confidence == "verified"

    def test_unicode_superscript_equivalence(self):
        res = verify_answer("x² + 5x + 6", "(x+2)*(x+3)")
        assert res.is_equivalent is True

    def test_latex_fraction_and_sqrt_equivalence(self):
        res = verify_answer(r"-\frac{1 + \sqrt{3}}{2}", "-(1 + sqrt(3))/2")
        assert res.is_equivalent is True

    def test_rationalised_and_unrationalised_surd_equivalence(self):
        res = verify_answer("1/(1 - sqrt(3))", "-(1 + sqrt(3))/2")
        assert res.is_equivalent is True

    def test_negative_number_and_sign_error_detection(self):
        res_ok = verify_answer("-12", "-12")
        assert res_ok.is_equivalent is True

        res_sign = verify_answer("12", "-12")
        assert res_sign.is_equivalent is False
        assert res_sign.error_category == "Sign errors"

    def test_fractions_and_decimals_equivalence(self):
        res = verify_answer("-1.5", "-3/2")
        assert res.is_equivalent is True

    def test_exponents_equivalence(self):
        res = verify_answer("x^(2/3)", r"\sqrt[3]{x^2}")
        assert res.is_equivalent is True


class TestEquationsAndGeometry:
    def test_scaled_and_rearranged_line_equations(self):
        assert verify_answer("2x + 4y + 4 = 0", "x + 2y + 2 = 0", verifier_type="equation").is_equivalent is True
        assert verify_answer("y = -x/2 - 1", "x + 2y + 2 = 0", verifier_type="equation").is_equivalent is True
        assert verify_answer("x + 2y = 10", "x + 2*y - 10 = 0", verifier_type="equation").is_equivalent is True

    def test_non_equivalent_line_equation(self):
        res = verify_answer("x - 2y + 2 = 0", "x + 2y + 2 = 0", verifier_type="equation")
        assert res.is_equivalent is False

    def test_ordered_pair_and_assignment_formats(self):
        assert verify_answer("x = 7, y = 0", "(7, 0)", verifier_type="tuple").is_equivalent is True
        assert verify_answer("(9, 3)", "(9, 3)", verifier_type="tuple").is_equivalent is True
        assert verify_answer("(3, 9)", "(9, 3)", verifier_type="tuple").is_equivalent is False


class TestMatricesVectorsTrigAndStats:
    def test_matrix_equivalence_bracket_and_latex(self):
        assert verify_answer("[[4, -6], [5, 4]]", r"\begin{pmatrix}4 & -6 \\ 5 & 4\end{pmatrix}", verifier_type="matrix").is_equivalent is True
        res_bad = verify_answer("[[4, 6], [5, 4]]", "[[4, -6], [5, 4]]", verifier_type="matrix")
        assert res_bad.is_equivalent is False

    def test_vector_formats_and_sign_flip(self):
        assert verify_answer("6/5 i + 8/5 j", "(6/5, 8/5)", verifier_type="vector").is_equivalent is True
        assert verify_answer("(1.2, 1.6)", "(6/5, 8/5)", verifier_type="vector").is_equivalent is True
        res_flip = verify_answer("(-6/5, -8/5)", "(6/5, 8/5)", verifier_type="vector")
        assert res_flip.is_equivalent is False
        assert res_flip.error_category == "Sign errors"

    def test_trigonometric_identities_equivalence(self):
        assert verify_answer("(1 - sin(theta))/cos(theta)", "sec(theta) - tan(theta)").is_equivalent is True
        assert verify_answer("sin(30°)", "1/2").is_equivalent is True

    def test_cdc_statistics_calculation(self):
        # CDC Model Q12 coffee shop data
        stats = compute_statistics([15, 22, 18, 25, 20, 16, 23])
        assert stats["q1"] == 16.0
        assert stats["median"] == 20.0
        assert stats["q3"] == 23.0
        assert stats["range"] == 10.0

        # CDC Model Q15 f(x) = 3x - 2 for x = 1..5 -> {1, 4, 7, 10, 13}
        stats2 = compute_statistics([1, 4, 7, 10, 13])
        assert stats2["mean"] == 7.0
        assert abs(stats2["standard_deviation"] - (18 ** 0.5)) < 1e-3

    def test_step_transitions(self):
        good = verify_step_transition("2x + 3 = 0", "2x = -3")
        assert good["valid"] is True

        bad = verify_step_transition("2x + 3 = 0", "2x = 3")
        assert bad["valid"] is False

    def test_symbolic_toolkit(self):
        assert symbolic_toolkit("factor", "x^2 + 5x + 6")["result"] == "(x + 2)*(x + 3)"
        assert symbolic_toolkit("expand", "(x + 2)*(x + 3)")["result"] == "x**2 + 5*x + 6"
        assert symbolic_toolkit("solve", "2x - 10 = 0")["result"] == ["5"]
