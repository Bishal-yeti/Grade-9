"""
Verified Official Nepal Grade 9 Optional Mathematics Curriculum Database
Aligned with:
  - Secondary Level Optional Mathematics Curriculum (Grades 9-10), 2081 BS (CDC, Nepal)
  - Optional Mathematics Grade 9 Textbook, First Edition 2082 BS (CDC, Nepal)
  - Specification Grid & Model Question Paper, Decision dated 2082/04/16 BS (CDC, Nepal)

Strict separation into 3 categories:
  A. official_g9  -> Official Grade 9 Optional Mathematics (6 Units, 13 Chapters, 128 working hrs, 75 external marks)
  B. official_g10 -> Official Grade 10 Optional Mathematics (clearly excluded from Grade 9 study path)
  C. enrichment   -> Additional Enrichment Material (optional, non-examinable)
"""
from __future__ import annotations

OFFICIAL_CURRICULUM_SOURCE = "Secondary Level Optional Mathematics Curriculum (Grades 9–10), 2081 BS & Grade 9 Textbook (2082 BS), CDC Nepal"
SPEC_GRID_SOURCE = "Specification Grid & Model Question Paper (Decision 2082/04/16 BS), CDC Nepal"


SPECIFICATION_GRID_2082 = {
    "decision_date_bs": "2082/04/16",
    "published_date_bs": "2082/08/01 (1 Mangsir 2082)",
    "curriculum_year_bs": "2081",
    "textbook_edition_bs": "2082 (Press update 2082-11-26)",
    "external_full_marks": 75,
    "internal_marks": 25,
    "total_marks": 100,
    "exam_duration_minutes": 180,
    "total_working_hours": 128,
    "cognitive_distribution": [
        {"code": "K", "name_en": "Knowledge", "name_np": "ज्ञान", "percentage": 16, "marks": 12, "obj": 3, "wca": 9, "cca": 0},
        {"code": "U", "name_en": "Understanding", "name_np": "बोध", "percentage": 24, "marks": 18, "obj": 3, "wca": 9, "cca": 6},
        {"code": "A", "name_en": "Application", "name_np": "प्रयोग", "percentage": 40, "marks": 30, "obj": 3, "wca": 16, "cca": 11},
        {"code": "HA", "name_en": "Higher Ability", "name_np": "उच्च दक्षता", "percentage": 20, "marks": 15, "obj": 2, "wca": 6, "cca": 7},
    ],
    "groups": [
        {"group": "A", "name": "Objective Questions (वस्तुगत प्रश्न)", "question_numbers": "Q.N. 1 (A–K)", "count": 11, "marks": 11},
        {"group": "B", "name": "Within Content Area – WCA (विषयक्षेत्रगत)", "question_numbers": "Q.N. 2–13", "count": 12, "marks": 40},
        {"group": "C", "name": "Cross Content Area – CCA (अन्तरविषयक्षेत्रगत)", "question_numbers": "Q.N. 14–17", "count": 4, "marks": 24},
    ],
    "areas": [
        {"unit_id": "g9-unit-1", "area_en": "Algebra", "area_np": "बीजगणित", "hours": 29, "obj": 2, "wca": 10, "wca_qs": 3, "cca": 5, "total": 17},
        {"unit_id": "g9-unit-2", "area_en": "Trigonometry", "area_np": "त्रिकोणमिति", "hours": 30, "obj": 3, "wca": 9, "wca_qs": 3, "cca": 5, "total": 17},
        {"unit_id": "g9-unit-3", "area_en": "Geometry", "area_np": "ज्यामिति", "hours": 36, "obj": 3, "wca": 11, "wca_qs": 3, "cca": 6, "total": 20},
        {"unit_id": "g9-unit-4", "area_en": "Vector", "area_np": "भेक्टर", "hours": 11, "obj": 1, "wca": 3, "wca_qs": 1, "cca": 3, "total": 7},
        {"unit_id": "g9-unit-5", "area_en": "Statistics", "area_np": "तथ्याङ्कशास्त्र", "hours": 10, "obj": 1, "wca": 3, "wca_qs": 1, "cca": 3, "total": 7},
        {"unit_id": "g9-unit-6", "area_en": "Limit and Continuity", "area_np": "सीमान्तमान र निरन्तरता", "hours": 12, "obj": 1, "wca": 4, "wca_qs": 1, "cca": 2, "total": 7},
    ],
    "official_sources": [
        {
            "title": "Secondary Level Optional Mathematics Curriculum (Grades 9–10), 2081 BS",
            "url": "https://moecdc.gov.np/content/190/alective-math-currication-of-secondary-layer-space/",
            "year_bs": "2081",
            "status": "Verified via CDC Portal",
        },
        {
            "title": "Optional Mathematics, Grade 9 – Official Textbook (English Edition, 2082 BS)",
            "url": "https://moecdc.gov.np/content/570/optional-/",
            "pdf_url": "https://giwmscdnone.gov.np/media/pdf_upload/Optional%20Mathematics%20Grade%209%20(2082)_pktos0d.pdf",
            "year_bs": "2082",
            "status": "Verified directly from CDC PDF",
        },
        {
            "title": "Specification Grid & Model Question Paper: Grade 9 & 10 Optional Mathematics (Decision 2082/04/16)",
            "url": "https://moecdc.gov.np/content/10/specification-schedule-and-sample-questions--class-9/",
            "pdf_url": "https://giwmscdnone.gov.np/media/pdf_upload/Specification%20Grid%20and%20Model%20Question-G9-Opt.%20Math-web_nrbp00y.pdf",
            "year_bs": "2082",
            "status": "Verified directly from CDC PDF (all 12 pages)",
        },
        {
            "title": "CDC E-Library Catalog – Optional Mathematics Grade 9 (Nepali Reprint 2082)",
            "url": "http://lib.moecdc.gov.np/catalog/opac_css/index.php?lvl=notice_display&id=15752",
            "year_bs": "2082",
            "status": "Verified via CDC E-Library",
        },
    ],
}


UNITS_SEED = [
    # ==================== CATEGORY A: OFFICIAL GRADE 9 ====================
    {
        "id": "g9-unit-1",
        "grade": "Grade 9",
        "category": "official_g9",
        "subject": "Optional Mathematics",
        "unit_number": 1,
        "title_en": "Algebra",
        "title_np": "बीजगणित",
        "working_hours": 29,
        "exam_marks_total": 17,
        "exam_marks_obj": 2,
        "exam_marks_wca": 10,
        "exam_marks_cca": 5,
        "textbook_start_page": 1,
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "description": "Relations, Functions & Linear Inequalities, Polynomials & their Graphs, Matrix Algebra fundamentals, and Indices, Surds & Rationalisation.",
    },
    {
        "id": "g9-unit-2",
        "grade": "Grade 9",
        "category": "official_g9",
        "subject": "Optional Mathematics",
        "unit_number": 2,
        "title_en": "Trigonometry",
        "title_np": "त्रिकोणमिति",
        "working_hours": 30,
        "exam_marks_total": 17,
        "exam_marks_obj": 3,
        "exam_marks_wca": 9,
        "exam_marks_cca": 5,
        "textbook_start_page": 89,
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "description": "Angle measurement systems (Degree, Grade, Radian), Arc length, Six trigonometric ratios, Fundamental identities, and Allied angles across all four quadrants.",
    },
    {
        "id": "g9-unit-3",
        "grade": "Grade 9",
        "category": "official_g9",
        "subject": "Optional Mathematics",
        "unit_number": 3,
        "title_en": "Geometry",
        "title_np": "ज्यामिति",
        "working_hours": 36,
        "exam_marks_total": 20,
        "exam_marks_obj": 3,
        "exam_marks_wca": 11,
        "exam_marks_cca": 6,
        "textbook_start_page": 146,
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "description": "Coordinate Geometry (distance, section formula, locus, slope, equations of straight lines) and Geometric Transformations (reflection, rotation, translation, enlargement).",
    },
    {
        "id": "g9-unit-4",
        "grade": "Grade 9",
        "category": "official_g9",
        "subject": "Optional Mathematics",
        "unit_number": 4,
        "title_en": "Vector",
        "title_np": "भेक्टर",
        "working_hours": 11,
        "exam_marks_total": 7,
        "exam_marks_obj": 1,
        "exam_marks_wca": 3,
        "exam_marks_cca": 3,
        "textbook_start_page": 206,
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "description": "Scalar and vector quantities, column and position vectors, magnitude and direction, types of vectors, and vector arithmetic.",
    },
    {
        "id": "g9-unit-5",
        "grade": "Grade 9",
        "category": "official_g9",
        "subject": "Optional Mathematics",
        "unit_number": 5,
        "title_en": "Statistics",
        "title_np": "तथ्याङ्कशास्त्र",
        "working_hours": 10,
        "exam_marks_total": 7,
        "exam_marks_obj": 1,
        "exam_marks_wca": 3,
        "exam_marks_cca": 3,
        "textbook_start_page": 228,
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "description": "Quartiles & percentiles of individual and discrete data, Box-and-Whisker plots, and measures of dispersion (Range, Quartile Deviation, Mean Deviation, Standard Deviation).",
    },
    {
        "id": "g9-unit-6",
        "grade": "Grade 9",
        "category": "official_g9",
        "subject": "Optional Mathematics",
        "unit_number": 6,
        "title_en": "Limit and Continuity",
        "title_np": "सीमान्तमान र निरन्तरता",
        "working_hours": 12,
        "exam_marks_total": 7,
        "exam_marks_obj": 1,
        "exam_marks_wca": 4,
        "exam_marks_cca": 2,
        "textbook_start_page": 267,
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "description": "Sequences and convergence, limiting value as n → ∞, intuitive limit of a function from graphs and tables, left/right-hand limits, and continuity vs. discontinuity.",
    },
    # ==================== CATEGORY B: OFFICIAL GRADE 10 (SEPARATED) ====================
    {
        "id": "g10-boundary-1",
        "grade": "Grade 10",
        "category": "official_g10",
        "subject": "Optional Mathematics",
        "unit_number": 101,
        "title_en": "Grade 10 Algebra, Sequences & Matrix Inversion (Not in Grade 9)",
        "title_np": "कक्षा १०: बीजगणित, अनुक्रम र म्याट्रिक्स व्युत्क्रम",
        "working_hours": 29,
        "exam_marks_total": 17,
        "exam_marks_obj": 2,
        "exam_marks_wca": 10,
        "exam_marks_cca": 5,
        "textbook_start_page": 1,
        "official_source": "Optional Mathematics Grade 10 Textbook (2082/2083 BS) – CDC 2081 Curriculum",
        "source_year": "2082/2083 BS",
        "description": "Official Grade 10 content separated from Grade 9: Composite & Inverse functions, Trigonometric/Quadratic function graphs, Cubic polynomial factorization, Linear Programming, AP/GP Sequences & Series, Matrix Multiplication, Determinants, Inverse Matrix & Cramer's Rule.",
    },
    {
        "id": "g10-boundary-2",
        "grade": "Grade 10",
        "category": "official_g10",
        "subject": "Optional Mathematics",
        "unit_number": 102,
        "title_en": "Grade 10 Trigonometry, Conics, Dot Product & Combined Transformations (Not in Grade 9)",
        "title_np": "कक्षा १०: त्रिकोणमिति, वृत्त, डट गुणन र संयुक्त स्थानान्तरण",
        "working_hours": 99,
        "exam_marks_total": 58,
        "exam_marks_obj": 9,
        "exam_marks_wca": 30,
        "exam_marks_cca": 19,
        "textbook_start_page": 90,
        "official_source": "Optional Mathematics Grade 10 Textbook (2082/2083 BS) – CDC 2081 Curriculum",
        "source_year": "2082/2083 BS",
        "description": "Official Grade 10 content separated from Grade 9: Compound/Multiple/Sub-multiple trig angles, Sum-to-Product, Conditional Identities, Trig Equations, Heights & Distances, Angle between lines, Pair of Straight Lines, Circle Equations, Scalar (Dot) Product & Vector Proofs, Combined/Matrix Transformations, Inversion in Circle, Continuous Grouped Dispersion.",
    },
    # ==================== CATEGORY C: ADDITIONAL ENRICHMENT (SEPARATED) ====================
    {
        "id": "enrich-unit-1",
        "grade": "Enrichment",
        "category": "enrichment",
        "subject": "Optional Mathematics",
        "unit_number": 201,
        "title_en": "Mathematical Enrichment & Proof Craft (Beyond Official Syllabus)",
        "title_np": "अतिरिक्त गणितीय संवर्द्धन सामग्री",
        "working_hours": 0,
        "exam_marks_total": 0,
        "exam_marks_obj": 0,
        "exam_marks_wca": 0,
        "exam_marks_cca": 0,
        "textbook_start_page": None,
        "official_source": "YETI MATH LAB Enrichment Module (Clearly Separated from CDC Syllabus)",
        "source_year": "2026",
        "description": "Optional enrichment extensions for curious students: geometric intuition of secant-to-tangent limits, competition-style surd & trig identities, and LaTeX notation craft. Not tested on CDC Grade 9 exams.",
    },
]


CHAPTERS_SEED = [
    # --- UNIT 1: ALGEBRA ---
    {
        "id": "ch-1-1",
        "unit_id": "g9-unit-1",
        "order_index": 1,
        "chapter_code": "1.1",
        "title_en": "Relation and Function",
        "title_np": "सम्बन्ध र फलन",
        "category": "official_g9",
        "subtopics": [
            "Ordered Pairs & Equality of Ordered Pairs",
            "Cartesian Product of Two Sets",
            "Relation & Types (Reflexive, Symmetric, Transitive, Equivalence)",
            "Domain, Range and Co-domain",
            "Function, Representations & Vertical Line Test",
            "Types of Functions (One-to-One, Many-to-One, Onto, Into, Constant, Linear)",
            "Linear Functions & Linear Inequalities on Graph",
        ],
        "learning_objectives": [
            "Define and equate ordered pairs and compute Cartesian products A × B.",
            "Identify reflexive, symmetric, transitive, and equivalence relations.",
            "Determine domain, range, and co-domain of relations and functions.",
            "Distinguish functions from general relations and graph linear inequalities.",
        ],
        "prerequisites": ["Basic Set Theory (Grade 8)", "Cartesian coordinate plane plotting", "Linear equations in one and two variables"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Builds the language of mathematical dependency from ordered pairs and Cartesian products to functions and linear inequality regions.",
    },
    {
        "id": "ch-1-2",
        "unit_id": "g9-unit-1",
        "order_index": 2,
        "chapter_code": "1.2",
        "title_en": "Polynomials",
        "title_np": "बहुपदीय",
        "category": "official_g9",
        "subtopics": [
            "Definition, Terms, Degree & Types of Polynomials",
            "Addition, Subtraction and Multiplication of Polynomials",
            "Polynomial Division & Finding the Remainder",
            "Value and Zero (Root) of a Polynomial",
            "Graph of a Polynomial & Reading Real Roots",
        ],
        "learning_objectives": [
            "Classify polynomials by degree and number of terms.",
            "Perform addition, subtraction, multiplication, and division of polynomials accurately.",
            "Evaluate f(a), find remainders on division by (x - a), and identify zeros from graphs.",
        ],
        "prerequisites": ["Algebraic expressions and like terms", "Laws of exponents", "Distributive property"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Covers algebraic structure, operations, division remainders, zeros, and graphical root reading of polynomials.",
    },
    {
        "id": "ch-1-3",
        "unit_id": "g9-unit-1",
        "order_index": 3,
        "chapter_code": "1.3",
        "title_en": "Matrix",
        "title_np": "म्याट्रिक्स",
        "category": "official_g9",
        "subtopics": [
            "Order (Row × Column) and Elements of a Matrix",
            "Types of Matrices (Row, Column, Square, Zero, Diagonal, Identity, Symmetric)",
            "Equality of Two Matrices",
            "Addition and Subtraction of Matrices",
            "Scalar Multiplication of a Matrix",
            "Transpose of a Matrix",
        ],
        "learning_objectives": [
            "State the order m × n and identify entry a_ij of any matrix.",
            "Verify compatibility conditions for matrix addition and subtraction.",
            "Solve matrix equations involving equality, addition, subtraction, scalar multiplication, and transpose.",
        ],
        "prerequisites": ["Integer and rational arithmetic", "Solving simple linear equations"],
        "assessment_categories": ["K", "U", "A"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Introduces rectangular arrays of numbers, matrix classification, conformability rules, linear operations, and transpose (Note: Matrix multiplication & inverse belong to Grade 10).",
    },
    {
        "id": "ch-1-4",
        "unit_id": "g9-unit-1",
        "order_index": 4,
        "chapter_code": "1.4",
        "title_en": "Indices, Surds and Rationalisation",
        "title_np": "घाताङ्क र करणी",
        "category": "official_g9",
        "subtopics": [
            "Fractional Indices and Radical Form",
            "Laws of Surds & Simplifying Pure/Mixed Surds",
            "Like and Unlike Surds",
            "Addition, Subtraction, Multiplication & Division of Surds",
            "Conjugate & Rationalising Factor",
            "Rationalising the Denominator",
        ],
        "learning_objectives": [
            "Convert seamlessly between fractional exponent form x^(m/n) and radical form.",
            "Simplify and combine like surds using prime factorization.",
            "Rationalise monomial and binomial surd denominators using conjugates.",
        ],
        "prerequisites": ["Laws of integer indices", "Prime factorization", "Difference of squares identity (a+b)(a-b)=a²-b²"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Connects fractional indices with irrational roots (surds) and teaches exact simplification and denominator rationalisation.",
    },
    # --- UNIT 2: TRIGONOMETRY ---
    {
        "id": "ch-2-1",
        "unit_id": "g9-unit-2",
        "order_index": 5,
        "chapter_code": "2.1",
        "title_en": "Measurement of Angles",
        "title_np": "कोणको नाप",
        "category": "official_g9",
        "subtopics": [
            "Sexagesimal System (Degree, Minute, Second)",
            "Centesimal System (Grade, Minute, Second)",
            "Circular System (Radian)",
            "Conversion Among Degrees, Grades and Radians",
            "Relation Between Arc Length, Radius and Central Angle (l = rθ)",
        ],
        "learning_objectives": [
            "Convert angles accurately among Degrees (D), Grades (G), and Radians (R) using D/90 = G/100 = 2R/π.",
            "Apply l = rθ with θ strictly in radians to solve circular arc problems.",
        ],
        "prerequisites": ["Basic geometry of circles (circumference 2πr)", "Fractions and ratios"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Explains the three angle measurement systems used in Nepal's curriculum and connects circular radians to arc length.",
    },
    {
        "id": "ch-2-2",
        "unit_id": "g9-unit-2",
        "order_index": 6,
        "chapter_code": "2.2",
        "title_en": "Trigonometric Ratios",
        "title_np": "त्रिकोणमितीय अनुपात",
        "category": "official_g9",
        "subtopics": [
            "Reference Angle, Perpendicular (p), Base (b), and Hypotenuse (h)",
            "Six Trigonometric Ratios (sin, cos, tan, cosec, sec, cot)",
            "Finding Remaining Ratios from One Given Ratio",
            "Trigonometric Ratios of Standard Angles (0°, 30°, 45°, 60°, 90°)",
            "Solving Right-Angled Triangles",
        ],
        "learning_objectives": [
            "Identify p, b, h relative to a reference acute angle in any right-angled triangle.",
            "Compute all six ratios using Pythagoras theorem when one ratio is given.",
            "Evaluate exact trigonometric expressions using standard angles without decimals.",
        ],
        "prerequisites": ["Pythagoras Theorem (h² = p² + b²)", "Simplifying surds and fractions"],
        "assessment_categories": ["K", "U", "A"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Establishes the six right-triangle ratios and exact standard angle values that anchor all trigonometry.",
    },
    {
        "id": "ch-2-3",
        "unit_id": "g9-unit-2",
        "order_index": 7,
        "chapter_code": "2.3",
        "title_en": "Trigonometric Identities",
        "title_np": "त्रिकोणमितीय सर्वसमिका",
        "category": "official_g9",
        "subtopics": [
            "Reciprocal and Quotient Relations",
            "Pythagorean Identities (sin²θ + cos²θ = 1, 1 + tan²θ = sec²θ, 1 + cot²θ = cosec²θ)",
            "Proving Algebraic-Trigonometric Identities",
            "Rationalising Trigonometric Expressions under Square Roots",
        ],
        "learning_objectives": [
            "Derive and manipulate fundamental Pythagorean, reciprocal, and quotient identities.",
            "Construct clean LHS → RHS proofs using factoring, LCM, and conjugate rationalisation.",
        ],
        "prerequisites": ["Six trigonometric ratios", "Algebraic identities (a±b)², a²-b², a³±b³", "Rationalising factors"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Develops proof skills for trigonometric identities, including the CDC favourite √((1-sinθ)/(1+sinθ)) = secθ - tanθ.",
    },
    {
        "id": "ch-2-4",
        "unit_id": "g9-unit-2",
        "order_index": 8,
        "chapter_code": "2.4",
        "title_en": "Trigonometric Ratios of Allied Angles",
        "title_np": "सम्बद्ध कोणका अनुपात",
        "category": "official_g9",
        "subtopics": [
            "Four Quadrants and the CAST / ASTC Sign Rule",
            "Ratios of Negative Angles (−θ)",
            "Ratios of (90° ± θ) and (270° ± θ) [Co-ratio Change]",
            "Ratios of (180° ± θ) and (360° ± θ) [Same Ratio]",
            "Reducing Any Angle to an Acute Angle & Finding Quadrant Angles",
        ],
        "learning_objectives": [
            "Determine the sign of any trigonometric ratio in all four quadrants using ASTC.",
            "Convert obtuse, reflex, and negative angles into acute-angle ratios.",
            "Find angles in specified quadrants sharing a given sine, cosine, or tangent value.",
        ],
        "prerequisites": ["Standard angles (0°–90°)", "Coordinate plane quadrants"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Extends trigonometry beyond acute triangles to all angles using quadrants, ASTC signs, and odd/even multiples of 90°.",
    },
    # --- UNIT 3: GEOMETRY ---
    {
        "id": "ch-3-1",
        "unit_id": "g9-unit-3",
        "order_index": 9,
        "chapter_code": "3.1",
        "title_en": "Coordinate Geometry",
        "title_np": "निर्देशाङ्क ज्यामिति",
        "category": "official_g9",
        "subtopics": [
            "Distance Formula Between Two Points",
            "Section Formula (Internal & External) and Midpoint Formula",
            "Locus of a Moving Point",
            "Slope (Gradient) of a Straight Line & x-, y-Intercepts",
            "Equations of a Straight Line (Slope-Intercept, Point-Slope, Two-Point, Double-Intercept, Normal Form, General Form ax + by + c = 0)",
        ],
        "learning_objectives": [
            "Compute distances, midpoints, and internal/external division points.",
            "Derive the algebraic equation of a locus from geometric distance conditions.",
            "Write straight-line equations in slope-intercept, double-intercept, normal, and standard ax + by + c = 0 forms.",
        ],
        "prerequisites": ["Pythagoras Theorem", "Linear equations in two variables", "Basic trigonometric ratios of standard angles"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Unites geometry with algebra through distance, section, locus, slope, and all standard forms of straight-line equations.",
    },
    {
        "id": "ch-3-2",
        "unit_id": "g9-unit-3",
        "order_index": 10,
        "chapter_code": "3.2",
        "title_en": "Transformation",
        "title_np": "स्थानान्तरण",
        "category": "official_g9",
        "subtopics": [
            "Reflection (in X-axis, Y-axis, y = x, y = −x, x = h, y = k)",
            "Rotation (90° CW/ACW and 180° about Origin and Arbitrary Center)",
            "Translation by a Translation Vector (a, b)",
            "Enlargement about Origin & Arbitrary Center with Scale Factor k",
            "Identifying the Transformation from Object and Image Coordinates",
        ],
        "learning_objectives": [
            "Apply coordinate transformation rules to points and geometric figures (triangles/quadrilaterals).",
            "Graph object and image figures on the same coordinate plane.",
            "Deduce the exact type, center, angle, direction, or vector of a transformation from given coordinates.",
        ],
        "prerequisites": ["Cartesian coordinate plotting", "Congruence and similarity of triangles"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Covers isometric transformations (reflection, rotation, translation) and enlargement on the coordinate plane.",
    },
    # --- UNIT 4: VECTOR ---
    {
        "id": "ch-4-1",
        "unit_id": "g9-unit-4",
        "order_index": 11,
        "chapter_code": "4.1",
        "title_en": "Vector",
        "title_np": "भेक्टर",
        "category": "official_g9",
        "subtopics": [
            "Scalar vs. Vector Quantities & Directed Line Segments",
            "Column Vector, Position Vector & i, j Component Form",
            "Magnitude and Direction (Angle with Positive X-axis)",
            "Types of Vectors (Zero, Unit, Equal, Negative, Parallel/Collinear)",
            "Vector Addition, Subtraction & Scalar Multiplication",
        ],
        "learning_objectives": [
            "Represent directed line segments from A(x1,y1) to B(x2,y2) as column vectors.",
            "Compute magnitude |v| = √(x²+y²), direction tanθ = y/x, and unit vectors.",
            "Construct parallel vectors with specified magnitudes and perform algebraic vector operations.",
        ],
        "prerequisites": ["Coordinate plane & Distance formula", "Trigonometric tangent ratio"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Builds vector foundations: column notation, magnitude, direction, unit vectors, and component-wise arithmetic.",
    },
    # --- UNIT 5: STATISTICS ---
    {
        "id": "ch-5-1",
        "unit_id": "g9-unit-5",
        "order_index": 12,
        "chapter_code": "5.1",
        "title_en": "Statistics: Partition Values & Dispersion",
        "title_np": "तथ्याङ्कशास्त्र: विभाजन मान र विचलन",
        "category": "official_g9",
        "subtopics": [
            "Quartiles (Q1, Q2, Q3) and Percentiles of Individual & Discrete Data",
            "Five-Number Summary and Box-and-Whisker Plot",
            "Range and Quartile Deviation (Semi-Interquartile Range)",
            "Mean Deviation (from Mean and Median)",
            "Standard Deviation (Individual & Discrete Series)",
        ],
        "learning_objectives": [
            "Calculate Q1, Q3, and percentiles accurately for ordered individual and discrete frequency data.",
            "Interpret and construct Box-and-Whisker plots.",
            "Compute Range, Quartile Deviation, Mean Deviation, and Standard Deviation and explain why SD ≥ 0.",
        ],
        "prerequisites": ["Arithmetic Mean and Median (Grade 8)", "Square roots and absolute values"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Measures how spread out data is using partition values, box plots, quartile deviation, mean deviation, and standard deviation.",
    },
    # --- UNIT 6: LIMIT ---
    {
        "id": "ch-6-1",
        "unit_id": "g9-unit-6",
        "order_index": 13,
        "chapter_code": "6.1",
        "title_en": "Limit and Continuity",
        "title_np": "सीमान्तमान र निरन्तरता",
        "category": "official_g9",
        "subtopics": [
            "Sequences and Limiting Behaviour as n → ∞",
            "Intuitive Concept of Limit of a Function (x → a⁻ and x → a⁺)",
            "Evaluating Limits from Tables and Graphs",
            "Existence of Limit (LHL = RHL) and Division by Zero (Undefined / Indeterminate)",
            "Intuitive Continuity and Discontinuity from Graphs",
        ],
        "learning_objectives": [
            "Find the limiting value of sequences like 1/(n+1) as n → ∞.",
            "Read left-hand limit, right-hand limit, and function value directly from graphs.",
            "Decide whether a limit exists (LHL = RHL) and whether a function is continuous at x = a.",
        ],
        "prerequisites": ["Functions and graphs", "Fractions and decimal approximations"],
        "assessment_categories": ["K", "U", "A", "HA"],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
        "summary": "Introduces the foundational calculus concept of approaching a value without necessarily touching it, via sequences, tables, and graphs.",
    },
    # --- GRADE 10 BOUNDARY CHAPTERS (SEPARATED) ---
    {
        "id": "ch-g10-1",
        "unit_id": "g10-boundary-1",
        "order_index": 101,
        "chapter_code": "G10.A",
        "title_en": "Grade 10 Only: Composite/Inverse Functions, Cubic Polynomials, AP/GP, Linear Programming & Matrix Inverse",
        "title_np": "कक्षा १० मात्र: संयुक्त फलन, घन बहुपदीय, श्रेणी र म्याट्रिक्स व्युत्क्रम",
        "category": "official_g10",
        "subtopics": [
            "Composition (g∘f) & Inverse Function (f⁻¹)",
            "Cubic Factorization (Factor Theorem) & Linear Programming",
            "Arithmetic & Geometric Progressions (AP / GP)",
            "Matrix Multiplication, Determinants, Inverse Matrix & Cramer's Rule",
        ],
        "learning_objectives": ["Listed strictly as a syllabus boundary reference — NOT part of Grade 9 exams."],
        "prerequisites": ["Completion of Grade 9 Optional Mathematics"],
        "assessment_categories": [],
        "official_source": "CDC Grade 10 Optional Mathematics Textbook (2082/2083 BS)",
        "source_year": "2082/2083 BS",
        "summary": "Separated so Grade 9 students do not accidentally study Grade 10 SEE topics before mastering Grade 9 foundations.",
    },
    {
        "id": "ch-g10-2",
        "unit_id": "g10-boundary-2",
        "order_index": 102,
        "chapter_code": "G10.B",
        "title_en": "Grade 10 Only: Compound/Multiple Trig, Circles, Dot Product, Matrix Transformations & Continuous Dispersion",
        "title_np": "कक्षा १० मात्र: संयुक्त कोण, वृत्त, डट गुणन र निरन्तर तथ्याङ्क",
        "category": "official_g10",
        "subtopics": [
            "Compound (A±B), Multiple (2A, 3A), Sub-multiple (A/2) & Conditional Trig Identities",
            "Trigonometric Equations & Heights and Distances",
            "Pair of Straight Lines, Angle Between Lines & Circle Equations",
            "Scalar (Dot) Product & Vector Geometry Proofs",
            "Combined Transformations, Matrix Transformations & Circle Inversion",
            "Continuous Grouped Data Quartile/Mean/Standard Deviation & CV",
        ],
        "learning_objectives": ["Listed strictly as a syllabus boundary reference — NOT part of Grade 9 exams."],
        "prerequisites": ["Completion of Grade 9 Optional Mathematics"],
        "assessment_categories": [],
        "official_source": "CDC Grade 10 Optional Mathematics Textbook (2082/2083 BS)",
        "source_year": "2082/2083 BS",
        "summary": "Official Grade 10 topics excluded from Grade 9 lessons, practice pools, and Grade 9 examinations.",
    },
    # --- ENRICHMENT CHAPTER (SEPARATED) ---
    {
        "id": "ch-enrich-1",
        "unit_id": "enrich-unit-1",
        "order_index": 201,
        "chapter_code": "EN.1",
        "title_en": "Enrichment: From Slopes & Limits to Proof Craft (Non-Examinable)",
        "title_np": "संवर्द्धन: झुकाव, सीमान्तमान र प्रमाण कला",
        "category": "enrichment",
        "subtopics": [
            "Visualizing Secant Slopes Approaching a Tangent Line",
            "Olympiad Proof Techniques for Algebraic & Surd Identities",
            "LaTeX Mathematical Typesetting Essentials",
        ],
        "learning_objectives": [
            "Appreciate how Grade 9 slope and limit ideas lead naturally toward calculus.",
            "Write clean, publication-grade mathematical arguments.",
        ],
        "prerequisites": ["Grade 9 Coordinate Geometry & Limit"],
        "assessment_categories": [],
        "official_source": "YETI MATH LAB Enrichment Module (Non-CDC)",
        "source_year": "2026",
        "summary": "Optional enrichment clearly marked outside the official CDC Grade 9 syllabus.",
    },
]


LESSONS_SEED = [
    # ==================== LESSON 1.1: RELATION AND FUNCTION ====================
    {
        "id": "les-1-1-1",
        "chapter_id": "ch-1-1",
        "order_index": 1,
        "subtopic_name": "Ordered Pairs, Cartesian Product, Relations, Functions & Linear Inequalities",
        "title_en": "Relation, Function and Linear Inequalities from First Principles",
        "title_np": "सम्बन्ध, फलन र रेखीय असमानता (आधारभूत देखि अभ्याससम्म)",
        "introduction": (
            "In 1673, Gottfried Wilhelm Leibniz introduced the term 'function' to describe how one quantity depends on another—like "
            "how distance depends on travel time at constant speed, or how interest grows over years. In Nepal Grade 9 Optional Mathematics, "
            "we build functions step-by-step from the ground up: first Ordered Pairs, then Cartesian Products, then Relations, then Functions, "
            "and finally graphing Linear Inequalities."
        ),
        "learning_objectives": [
            "Identify equal ordered pairs and solve for unknown variables using (a, b) = (c, d) ⇔ a = c and b = d.",
            "Construct Cartesian products A × B and verify that n(A × B) = n(A) × n(B) while A × B ≠ B × A in general.",
            "Test whether a relation on set A is Reflexive, Symmetric, Transitive, or an Equivalence Relation.",
            "Distinguish a Function from a general Relation using arrow diagrams and the Vertical Line Test.",
            "Graph linear inequalities like 2x + 3 ≥ 0 or ax + by ≤ c using boundary lines and origin test points.",
        ],
        "prerequisites": [
            "Basic sets: listing elements like A = {1, 2, 3} and counting n(A).",
            "Plotting points (x, y) on the Cartesian plane.",
            "Solving one-step and two-step linear equations.",
        ],
        "basics_explanation": [
            {
                "heading": "1. Ordered Pairs (क्रमजोडा)",
                "body": "A pair of numbers written inside parentheses in a fixed order, (x, y), is an ordered pair. Order matters: (2, 4) means x = 2 and y = 4, whereas (4, 2) means x = 4 and y = 2. Two ordered pairs (a, b) and (c, d) are equal IF AND ONLY IF their first elements are equal (a = c) AND their second elements are equal (b = d).",
                "rule_note": "Rule of Equality: (a, b) = (c, d) ⇒ a = c and b = d. Always equate first with first, second with second.",
                "nepali_term": "क्रमजोडा (Kramajoda); x = अग्रपद (antecedent), y = उत्तरपद (consequent)",
            },
            {
                "heading": "2. Cartesian Product (कार्टेसियन गुणन)",
                "body": "Given two non-empty sets A and B, their Cartesian product A × B is the set of ALL possible ordered pairs formed by picking the first element from A and the second element from B: A × B = {(x, y) : x ∈ A, y ∈ B}. Notice how the size multiplies: if A has 2 elements and B has 3 elements, A × B has 2 × 3 = 6 ordered pairs.",
                "rule_note": "Why A × B ≠ B × A? Because reversing order swaps (x, y) into (y, x), which changes the ordered pair unless A = B.",
                "nepali_term": "कार्टेसियन गुणन (Cartesian Product)",
            },
            {
                "heading": "3. Relations & Equivalence Relations (सम्बन्ध)",
                "body": "Any subset R of A × B is called a relation from A to B (R ⊆ A × B). The set of all first elements in R is the Domain (क्षेत्र), the set of all second elements used is the Range (परिसर), and the entire second set B is the Co-domain (सहक्षेत्र). For a relation R on set A (R ⊆ A × A), we test three properties: Reflexive (every (x,x) ∈ R), Symmetric (whenever (x,y) ∈ R, (y,x) ∈ R), and Transitive (whenever (x,y) ∈ R and (y,z) ∈ R, (x,z) ∈ R). If ALL THREE hold, R is an Equivalence Relation.",
                "rule_note": "Never skip checking every element of set A when testing Reflexive! Missing even ONE (a, a) breaks reflexivity.",
                "nepali_term": "स्वतःसम्बन्ध (Reflexive), सममित (Symmetric), सङ्क्रमक (Transitive), तुल्यता सम्बन्ध (Equivalence)",
            },
            {
                "heading": "4. Functions & Linear Inequalities (फलन र असमानता)",
                "body": "A function f: A → B is a special relation where EVERY element of domain A has ONE AND ONLY ONE image in B. On a graph, use the Vertical Line Test: if any vertical line cuts the curve more than once, it is NOT a function. For a linear inequality like 2x + 3 ≥ 0, first solve the boundary equation 2x + 3 = 0 → x = -3/2, draw a solid line (for ≥ or ≤) or dashed line (for > or <), and test a point like x = 0: 2(0) + 3 = 3 ≥ 0 is TRUE, so shade the side containing x = 0.",
                "rule_note": "Verification trick: Always plug your test point (usually origin (0,0) if not on the line) back into the original inequality to confirm the shaded side.",
                "nepali_term": "फलन (Function), क्षेत्र (Domain), परिसर (Range), असमानता (Inequality)",
            },
        ],
        "definitions": [
            {"term_en": "Ordered Pair", "term_np": "क्रमजोडा", "definition": "A pair of elements (x, y) listed in a specific order where order determines meaning.", "latex": "(a, b) = (c, d) \\iff a = c \\text{ and } b = d"},
            {"term_en": "Cartesian Product", "term_np": "कार्टेसियन गुणन", "definition": "Set of all ordered pairs with first element from A and second element from B.", "latex": "A \\times B = \\{(x, y) : x \\in A,\\; y \\in B\\},\\quad n(A \\times B) = n(A)\\cdot n(B)"},
            {"term_en": "Function", "term_np": "फलन", "definition": "A relation from set A to set B assigning every element of A to a unique element of B.", "latex": "f: A \\to B,\\; y = f(x)"},
        ],
        "formulas": [
            {"name": "Cardinality of Cartesian Product", "latex": "n(A \\times B) = n(A) \\times n(B)", "when_to_use": "Finding total ordered pairs without listing them all."},
            {"name": "Linear Function Evaluation", "latex": "f(x) = mx + c", "when_to_use": "Computing range values from a given domain A."},
            {"name": "Linear Inequality Boundary", "latex": "ax + by + c \\ge 0 \\;(\\text{solid line}),\\quad ax + by + c > 0 \\;(\\text{dashed line})", "when_to_use": "Graphing half-plane solution regions."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC Model Style): Equal Ordered Pairs",
                "problem": "Find x and y if (2x - 5, 4) = (9, y + 4).",
                "steps": [
                    {"action": "Identify the rule", "expression": "(2x - 5, 4) = (9, y + 4)", "why": "Two ordered pairs are equal only when corresponding components are equal.", "rule": "Equality of Ordered Pairs"},
                    {"action": "Equate first elements", "expression": "2x - 5 = 9 \\implies 2x = 9 + 5 = 14", "why": "Isolate the term with x by adding 5 to both sides.", "rule": "Transposition"},
                    {"action": "Solve for x", "expression": "x = \\frac{14}{2} = 7", "why": "Divide both sides by 2.", "rule": "Division Property of Equality"},
                    {"action": "Equate second elements & solve for y", "expression": "4 = y + 4 \\implies y = 4 - 4 = 0", "why": "Subtract 4 from both sides.", "rule": "Subtraction Property of Equality"},
                ],
                "verification": "Substitute x = 7, y = 0 back: (2(7) - 5, 4) = (9, 4) and (9, 0 + 4) = (9, 4). Both pairs match!",
                "final_answer": "x = 7, y = 0",
            },
            {
                "title": "Example 2 (CDC 2082 Model Q2): Evaluating a Function & Spotting Errors",
                "problem": "For f(x) = 2x + 3 with domain A = {-2, 0, 2, 4}, find the set of ordered pairs f. If a student writes {(-2, 1), (4, 11), (0, 3), (7, 2)}, identify and fix the wrong ordered pairs.",
                "steps": [
                    {"action": "Evaluate f(-2)", "expression": "f(-2) = 2(-2) + 3 = -4 + 3 = -1 \\implies (-2, -1)", "why": "Substitute x = -2 carefully keeping the negative sign.", "rule": "Function Evaluation"},
                    {"action": "Evaluate f(0)", "expression": "f(0) = 2(0) + 3 = 3 \\implies (0, 3)", "why": "Substitute x = 0.", "rule": "Function Evaluation"},
                    {"action": "Evaluate f(2)", "expression": "f(2) = 2(2) + 3 = 7 \\implies (2, 7)", "why": "Substitute x = 2; note the student reversed (2, 7) as (7, 2)!", "rule": "Ordered Pair Order"},
                    {"action": "Evaluate f(4)", "expression": "f(4) = 2(4) + 3 = 11 \\implies (4, 11)", "why": "Substitute x = 4.", "rule": "Function Evaluation"},
                ],
                "verification": "Check every first element belongs to A = {-2, 0, 2, 4} and satisfies y = 2x + 3. Both (-2, 1) and (7, 2) were incorrect; correct pairs are (-2, -1) and (2, 7).",
                "final_answer": "f = {(-2, -1), (0, 3), (2, 7), (4, 11)}",
            },
        ],
        "visual_config": {
            "type": "linear_inequality",
            "title": "Interactive Graph: f(x) = 2x + 3 and Inequality 2x + 3 ≥ 0",
            "slope": 2,
            "intercept": 3,
            "inequality": "x >= -1.5",
            "points": [[-2, -1], [0, 3], [2, 7]],
        },
        "common_mistakes": [
            {"mistake": "Writing (7, 2) instead of (2, 7) for f(2) = 7", "why_wrong": "Input x ALWAYS comes first and output y = f(x) ALWAYS comes second.", "correction": "Always write (input, output) = (x, f(x)) = (2, 7)."},
            {"mistake": "Thinking R = {(1,1), (2,2)} is reflexive on A = {1, 2, 3}", "why_wrong": "Element 3 ∈ A is missing (3, 3).", "correction": "Check EVERY element of A for (x, x) ∈ R."},
        ],
        "practice_questions": [
            {"prompt": "If (x - 3, y + 7) = (2, -5), find x and y.", "answer": "x = 5, y = -12"},
            {"prompt": "If n(A) = 3 and n(B) = 4, what is n(A × B)?", "answer": "12"},
        ],
        "revision_summary": [
            "Ordered pair equality: (a, b) = (c, d) ⇔ a = c and b = d.",
            "A × B has n(A)·n(B) ordered pairs; usually A × B ≠ B × A.",
            "Equivalence relation = Reflexive + Symmetric + Transitive.",
            "Function = Every input in domain has exactly ONE output.",
        ],
        "nepali_glossary": [
            {"en": "Ordered Pair", "np": "क्रमजोडा", "pronunciation": "Kramajoda"},
            {"en": "Relation", "np": "सम्बन्ध", "pronunciation": "Sambandha"},
            {"en": "Function", "np": "फलन", "pronunciation": "Phalan"},
            {"en": "Domain", "np": "क्षेत्र", "pronunciation": "Kshetra"},
            {"en": "Range", "np": "परिसर", "pronunciation": "Parisar"},
            {"en": "Inequality", "np": "असमानता", "pronunciation": "Asamanata"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 1.2: POLYNOMIALS ====================
    {
        "id": "les-1-2-1",
        "chapter_id": "ch-1-2",
        "order_index": 1,
        "subtopic_name": "Degree, Operations, Division, Remainder, Zeros & Polynomial Graphs",
        "title_en": "Polynomials: Structure, Operations, Remainders and Roots",
        "title_np": "बहुपदीय: घात, क्रिया, शेषफल र मूल",
        "introduction": (
            "Polynomials are the workhorses of algebra—built solely by adding, subtracting, and multiplying variables with non-negative integer powers. "
            "Understanding their degree, arithmetic operations, remainders on division, and where their graphs cross the x-axis prepares you for both Grade 9 exams and higher mathematics."
        ),
        "learning_objectives": [
            "Identify whether an expression is a polynomial and determine its degree.",
            "Add, subtract, multiply, and divide polynomials without dropping negative signs.",
            "Compute the remainder when f(x) is divided by (x - a) using direct evaluation f(a) and long division.",
            "Read real zeros (roots) directly from the x-intercepts of a polynomial graph.",
        ],
        "prerequisites": ["Combining like terms", "Laws of exponents", "Evaluating expressions by substitution"],
        "basics_explanation": [
            {
                "heading": "1. What is a Polynomial & Its Degree?",
                "body": "A polynomial in x has the form p(x) = a_n x^n + ... + a_1 x + a_0 where exponents are whole numbers (0, 1, 2, ...). Negative powers like x^{-2} or fractional powers like √x are NOT polynomials. The Degree (डिग्री/घात) is the highest exponent of x with a non-zero coefficient. For example, f(x) = 2x + 3 has degree 1 (linear), while g(x) = 3x^2 - 5x + 1 has degree 2 (quadratic).",
                "rule_note": "Constant non-zero polynomial (e.g. f(x) = 7) has degree 0.",
                "nepali_term": "बहुपदीय अभिव्यञ्जक (Polynomial Expression), डिग्री / घात (Degree)",
            },
            {
                "heading": "2. Value, Zero & Remainder of a Polynomial",
                "body": "The value of f(x) at x = a is f(a). If f(a) = 0, then a is called a zero or root (मूल) of the polynomial. When a polynomial f(x) is divided by (x - a), the remainder is simply f(a). Notice the sign flip: for divisor (x + 1) = (x - (-1)), we substitute x = -1!",
                "rule_note": "To find divisor root: set divisor = 0! For (a + 1) = 0 ⇒ a = -1, then compute f(-1).",
                "nepali_term": "शेषफल (Remainder), मूल / शून्यक (Root / Zero)",
            },
            {
                "heading": "3. Reading Zeros from a Polynomial Graph",
                "body": "On the coordinate plane, y = f(x) equals 0 precisely where the graph touches or crosses the X-axis. Therefore, the x-coordinates of the x-intercepts are the real roots of f(x) = 0.",
                "rule_note": "Positive root = x-intercept on the right side of the Y-axis (x > 0).",
                "nepali_term": "लेखाचित्र (Graph), धनात्मक मूल (Positive Root)",
            },
        ],
        "definitions": [
            {"term_en": "Degree of a Polynomial", "term_np": "बहुपदीयको घात", "definition": "The highest power of the variable with a non-zero coefficient.", "latex": "\\deg(a_n x^n + \\dots + a_0) = n\\;(a_n \\ne 0)"},
            {"term_en": "Remainder Property", "term_np": "शेषफल नियम", "definition": "When polynomial f(x) is divided by (x - a), the remainder is f(a).", "latex": "R = f(a) \\text{ when divided by } (x - a)"},
        ],
        "formulas": [
            {"name": "Division Algorithm", "latex": "f(x) = d(x) \\cdot Q(x) + R(x)", "when_to_use": "Verifying polynomial division results."},
            {"name": "Remainder Evaluation", "latex": "\\text{Divisor } (x - a) \\implies R = f(a);\\quad (x + a) \\implies R = f(-a)", "when_to_use": "Finding remainder quickly without full long division."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q1.B): Finding the Remainder",
                "problem": "A polynomial f(a) = -a^3 + 6a - 7 is divided by (a + 1). Find the remainder.",
                "steps": [
                    {"action": "Find the value to substitute", "expression": "a + 1 = 0 \\implies a = -1", "why": "Set the linear divisor equal to zero so we do not make a sign error.", "rule": "Divisor Zero Rule"},
                    {"action": "Substitute a = -1 into f(a)", "expression": "f(-1) = -(-1)^3 + 6(-1) - 7", "why": "Always wrap negative substitutions in parentheses!", "rule": "Substitution"},
                    {"action": "Evaluate powers first", "expression": "(-1)^3 = -1 \\implies -(-1) = +1", "why": "Odd power of -1 is -1, and negating -1 gives +1.", "rule": "Order of Operations (PEMDAS)"},
                    {"action": "Combine all terms", "expression": "f(-1) = 1 - 6 - 7 = -12", "why": "1 - 6 = -5, and -5 - 7 = -12.", "rule": "Integer Arithmetic"},
                ],
                "verification": "Long division gives quotient -a^2 + a + 5 and remainder -12. Check: (a+1)(-a^2+a+5) - 12 = -a^3 + 6a - 7.",
                "final_answer": "-12",
            },
        ],
        "visual_config": {
            "type": "polynomial_roots",
            "title": "Polynomial Graph y = x² - x - 6 showing Roots x = -2 and x = 3",
            "coeffs": [1, -1, -6],
            "roots": [-2, 3],
        },
        "common_mistakes": [
            {"mistake": "Evaluating -(-1)^3 as -1 instead of +1", "why_wrong": "Because (-1)^3 = -1, there is a SECOND minus sign outside: -(-1) = +1.", "correction": "Always compute the exponent inside parentheses before applying an outer minus sign."},
            {"mistake": "Substituting a = +1 when dividing by (a + 1)", "why_wrong": "(a + 1) = (a - (-1)), so the root is -1.", "correction": "Solve divisor = 0 first: a + 1 = 0 ⇒ a = -1."},
        ],
        "practice_questions": [
            {"prompt": "Expand (x + 2)(x + 3).", "answer": "x^2 + 5x + 6"},
            {"prompt": "Find the remainder when f(x) = x^2 - 4x + 9 is divided by (x - 2).", "answer": "5"},
        ],
        "revision_summary": [
            "Polynomial exponents must be whole numbers (0, 1, 2, ...).",
            "Remainder on division by (x - a) is f(a).",
            "Real roots appear as x-intercepts on the graph of y = f(x).",
        ],
        "nepali_glossary": [
            {"en": "Polynomial", "np": "बहुपदीय", "pronunciation": "Bahupadiya"},
            {"en": "Remainder", "np": "शेषफल", "pronunciation": "Sheshaphal"},
            {"en": "Root / Zero", "np": "मूल", "pronunciation": "Mool"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 1.3: MATRIX ====================
    {
        "id": "les-1-3-1",
        "chapter_id": "ch-1-3",
        "order_index": 1,
        "subtopic_name": "Order, Types, Equality, Addition, Subtraction, Scalar Multiplication & Transpose",
        "title_en": "Matrix Algebra Foundations (Grade 9 CDC)",
        "title_np": "म्याट्रिक्स: क्रम, प्रकार, योग, अन्तर र ट्रान्सपोज",
        "introduction": (
            "A matrix organizes numbers cleanly into rows (horizontal) and columns (vertical), just like a marksheet or inventory table. "
            "In Grade 9 Optional Mathematics, you master matrix order, classification, equality, addition, subtraction, scalar multiplication, and transpose. "
            "(Matrix multiplication and inverse matrices come later in Grade 10.)"
        ),
        "learning_objectives": [
            "Write the order m × n (rows first, columns second) of any matrix.",
            "Explain why two matrices can be added or subtracted ONLY when they have the exact same order.",
            "Compute A + B, A - B, kA, and transpose A^T accurately without sign slips.",
        ],
        "prerequisites": ["Integer addition, subtraction, and multiplication"],
        "basics_explanation": [
            {
                "heading": "1. Order of a Matrix (म्याट्रिक्सको क्रम)",
                "body": "Count horizontal rows (m) first, then vertical columns (n). Write the order as m × n (read 'm by n'). Example: a matrix with 2 rows and 3 columns has order 2 × 3 and contains 2 × 3 = 6 elements.",
                "rule_note": "Memory aid: RC (Row then Column) — like Remote Control!",
                "nepali_term": "पङ्क्ति (Row), स्तम्भ (Column), क्रम (Order)",
            },
            {
                "heading": "2. Addition, Subtraction & Conformability",
                "body": "Two matrices A and B can be added or subtracted ONLY IF they have the exact same order. We add or subtract corresponding entries: (A ± B)_{ij} = a_{ij} ± b_{ij}. If A is 2×2 and C is 2×3, A + C is NOT possible because their orders differ.",
                "rule_note": "When subtracting A - B, remember subtracting a negative turns into addition: 3 - (-2) = 5!",
                "nepali_term": "म्याट्रिक्सको योग र अन्तर",
            },
            {
                "heading": "3. Scalar Multiplication & Transpose",
                "body": "To multiply a matrix A by a number k (scalar), multiply EVERY entry of A by k. To form the Transpose A^T, turn every row into a column: if A has order m × n, then A^T has order n × m.",
                "rule_note": "Double transpose returns the original matrix: (A^T)^T = A.",
                "nepali_term": "अदिश गुणन (Scalar Multiplication), ट्रान्सपोज (Transpose)",
            },
        ],
        "definitions": [
            {"term_en": "Matrix Order", "term_np": "म्याट्रिक्सको क्रम", "definition": "Number of rows m followed by number of columns n.", "latex": "\\text{Order} = m \\times n"},
            {"term_en": "Transpose", "term_np": "ट्रान्सपोज", "definition": "Matrix obtained by interchanging rows and columns of A.", "latex": "(A^T)_{ij} = A_{ji}"},
        ],
        "formulas": [
            {"name": "Matrix Addition / Subtraction", "latex": "(A \\pm B)_{ij} = a_{ij} \\pm b_{ij}\\; (\\text{same order required})", "when_to_use": "Combining two matrices of identical dimensions."},
            {"name": "Scalar Multiplication", "latex": "(kA)_{ij} = k \\cdot a_{ij}", "when_to_use": "Scaling all elements by a constant k."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q3 Style): Order, Addition Rule & Subtraction",
                "problem": "Given A = [[4, -1], [2, 5]], B = [[1, 3], [-2, 4]], and C = [[1, 2, 3], [4, 5, 6]]: (a) State order of A. (b) Can we add A and C? (c) Find A - B.",
                "steps": [
                    {"action": "Find order of A", "expression": "\\text{Rows} = 2,\\; \\text{Columns} = 2 \\implies 2 \\times 2", "why": "Count horizontal rows first, vertical columns second.", "rule": "Matrix Order (m × n)"},
                    {"action": "Check conformability of A + C", "expression": "\\text{Order}(A)=2\\times 2 \\ne \\text{Order}(C)=2\\times 3", "why": "Matrix addition requires identical orders.", "rule": "Conformability Condition"},
                    {"action": "Subtract B from A entry-by-entry", "expression": "A - B = \\begin{pmatrix} 4-1 & -1-3 \\\\ 2-(-2) & 5-4 \\end{pmatrix} = \\begin{pmatrix} 3 & -4 \\\\ 4 & 1 \\end{pmatrix}", "why": "Carefully compute 2 - (-2) = 2 + 2 = 4.", "rule": "Entry-wise Subtraction"},
                ],
                "verification": "Add result back to B: [[3+1, -4+3], [4+(-2), 1+4]] = [[4, -1], [2, 5]] = A. Verified!",
                "final_answer": "[[3, -4], [4, 1]]",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Writing columns × rows instead of rows × columns", "why_wrong": "Standard convention is strictly rows × columns.", "correction": "Always count horizontal rows first."},
            {"mistake": "Multiplying only one row by scalar k", "why_wrong": "Scalar multiplication applies to EVERY element of the matrix.", "correction": "Multiply all m × n entries by k."},
        ],
        "practice_questions": [
            {"prompt": "If A = [[2, 5], [1, -3]] and B = [[4, -1], [3, 2]], find A + B.", "answer": "[[6, 4], [4, -1]]"},
            {"prompt": "Find the transpose of [[1, 2, 3], [4, 5, 6]].", "answer": "[[1, 4], [2, 5], [3, 6]]"},
        ],
        "revision_summary": [
            "Order = rows × columns.",
            "Addition/subtraction requires the exact same order.",
            "Transpose swaps rows into columns: (m × n) becomes (n × m).",
        ],
        "nepali_glossary": [
            {"en": "Matrix", "np": "म्याट्रिक्स", "pronunciation": "Matrix"},
            {"en": "Order", "np": "क्रम", "pronunciation": "Kram"},
            {"en": "Row / Column", "np": "पङ्क्ति / स्तम्भ", "pronunciation": "Pankti / Stambha"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 1.4: INDICES, SURDS & RATIONALISATION ====================
    {
        "id": "les-1-4-1",
        "chapter_id": "ch-1-4",
        "order_index": 1,
        "subtopic_name": "Fractional Indices, Surds, Operations & Rationalising the Denominator",
        "title_en": "Indices, Surds and Rationalising Denominators",
        "title_np": "घाताङ्क, करणी र हरको परिमेयीकरण",
        "introduction": (
            "Numbers like √2 and ∛5 cannot be written as exact fractions—they are irrational roots called surds (करणी). "
            "Instead of rounding them to messy decimals, mathematicians keep them exact using radical rules and rationalisation."
        ),
        "learning_objectives": [
            "Convert fractional indices x^(m/n) to radical form ⁿ√(x^m) and vice versa.",
            "Simplify surds to lowest form and add/subtract like surds.",
            "Rationalise denominators using monomial and conjugate binomial rationalising factors.",
        ],
        "prerequisites": ["Prime factorization", "Laws of exponents", "(a + b)(a - b) = a² - b²"],
        "basics_explanation": [
            {
                "heading": "1. Fractional Indices ↔ Radical Form",
                "body": "The denominator of a fractional exponent tells you the ROOT index, while the numerator tells you the POWER: x^{m/n} = \\sqrt[n]{x^m}. For example, x^{2/3} = \\sqrt[3]{x^2}.",
                "rule_note": "Denominator = Root (bottom of the tree goes into the root!). Numerator = Power.",
                "nepali_term": "घाताङ्क (Index), करणी रूप (Radical/Surd Form)",
            },
            {
                "heading": "2. Simplifying & Combining Like Surds",
                "body": "Only LIKE surds (same root index and same radicand after simplification) can be added or subtracted. For example, √12 + √27 = √(4×3) + √(9×3) = 2√3 + 3√3 = 5√3.",
                "rule_note": "NEVER write √a + √b = √(a+b)! Check with √9 + √16 = 3 + 4 = 7, whereas √25 = 5.",
                "nepali_term": "सजातीय करणी (Like Surds), विजातीय करणी (Unlike Surds)",
            },
            {
                "heading": "3. Rationalising the Denominator (हरको परिमेयीकरण)",
                "body": "To remove a surd from the denominator of a fraction, multiply numerator AND denominator by its Rationalising Factor (अनुपातिक गुणनखण्ड). For a binomial denominator (a - √b), its conjugate is (a + √b), because (a - √b)(a + √b) = a² - b, which is completely rational!",
                "rule_note": "Multiplying top and bottom by the same non-zero expression multiplies the fraction by 1, preserving its exact value.",
                "nepali_term": "अनुपातिक गुणनखण्ड (Rationalising Factor), संयुग्मी (Conjugate)",
            },
        ],
        "definitions": [
            {"term_en": "Surd", "term_np": "करणी", "definition": "An irrational root of a positive rational number.", "latex": "\\sqrt[n]{a} = a^{1/n}"},
            {"term_en": "Conjugate", "term_np": "संयुग्मी", "definition": "Changing the middle sign of a binomial surd so their product is rational.", "latex": "(a + \\sqrt{b})(a - \\sqrt{b}) = a^2 - b"},
        ],
        "formulas": [
            {"name": "Fractional Exponent Rule", "latex": "x^{m/n} = \\sqrt[n]{x^m} = (\\sqrt[n]{x})^m", "when_to_use": "Converting between index and radical notation."},
            {"name": "Product & Quotient Laws of Surds", "latex": "\\sqrt[n]{a}\\cdot\\sqrt[n]{b} = \\sqrt[n]{ab},\\quad \\frac{\\sqrt[n]{a}}{\\sqrt[n]{b}} = \\sqrt[n]{\\frac{a}{b}}", "when_to_use": "Simplifying and multiplying surds of the same order."},
            {"name": "Binomial Rationalisation", "latex": "\\frac{1}{a - \\sqrt{b}} = \\frac{a + \\sqrt{b}}{a^2 - b}", "when_to_use": "Eliminating square roots from binomial denominators."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q4.b): Proving a Rationalisation Identity",
                "problem": "Prove that 1 / (1 - √3) = -(1 + √3) / 2.",
                "steps": [
                    {"action": "Identify the conjugate of denominator", "expression": "\\text{Conjugate of } (1 - \\sqrt{3}) \\text{ is } (1 + \\sqrt{3})", "why": "Flipping the sign lets us apply (a - b)(a + b) = a² - b².", "rule": "Conjugate Rationalising Factor"},
                    {"action": "Multiply numerator and denominator by conjugate", "expression": "\\text{LHS} = \\frac{1}{1 - \\sqrt{3}} \\times \\frac{1 + \\sqrt{3}}{1 + \\sqrt{3}}", "why": "Multiplying by (1+√3)/(1+√3) = 1 keeps value unchanged.", "rule": "Equivalent Fractions"},
                    {"action": "Simplify the denominator", "expression": "= \\frac{1 + \\sqrt{3}}{1^2 - (\\sqrt{3})^2} = \\frac{1 + \\sqrt{3}}{1 - 3} = \\frac{1 + \\sqrt{3}}{-2}", "why": "(√3)² = 3 and 1 - 3 = -2.", "rule": "Difference of Squares"},
                    {"action": "Move negative sign to front", "expression": "= -\\frac{1}{2}(1 + \\sqrt{3}) = \\text{RHS}", "why": "Dividing by -2 is the same as multiplying by -1/2.", "rule": "Fraction Sign Rule"},
                ],
                "verification": "Numerical check: 1/(1 - 1.732) = 1/(-0.732) ≈ -1.366; -(1 + 1.732)/2 = -2.732/2 = -1.366. Exact match!",
                "final_answer": "-(1 + sqrt(3))/2",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Claiming √(a + b) = √a + √b", "why_wrong": "Square root does NOT distribute over addition or subtraction.", "correction": "Only distribute roots over multiplication and division."},
            {"mistake": "Forgetting 1 - 3 = -2 (writing +2 instead)", "why_wrong": "Order of subtraction matters in a² - b².", "correction": "Compute 1² - (√3)² = 1 - 3 = -2 carefully."},
        ],
        "practice_questions": [
            {"prompt": "Simplify √12 + √27.", "answer": "5*sqrt(3)"},
            {"prompt": "Rationalise 1 / (2 - √3).", "answer": "2 + sqrt(3)"},
        ],
        "revision_summary": [
            "x^(m/n) = ⁿ√(x^m).",
            "Simplify surds before checking if they are like surds.",
            "Rationalise a ± √b by multiplying top and bottom by a ∓ √b.",
        ],
        "nepali_glossary": [
            {"en": "Surd / Radical", "np": "करणी", "pronunciation": "Karani"},
            {"en": "Rationalising Factor", "np": "अनुपातिक गुणनखण्ड", "pronunciation": "Anupatik Gunankhanda"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 2.1: MEASUREMENT OF ANGLES ====================
    {
        "id": "les-2-1-1",
        "chapter_id": "ch-2-1",
        "order_index": 1,
        "subtopic_name": "Sexagesimal, Centesimal, Circular Systems & Arc Length",
        "title_en": "Measurement of Angles: Degrees, Grades, Radians & Arc Length",
        "title_np": "कोणको नाप: षष्टिक, शतांशक, वृत्तीय प्रणाली र चापको लम्बाइ",
        "introduction": (
            "Angles can be measured in three systems in Nepal's curriculum: Degrees (90° in a right angle), Grades (100ᵍ in a right angle), "
            "and Radians (π/2 rad in a right angle). Radians are the natural unit of circles because the arc length formula l = rθ works ONLY when θ is in radians!"
        ),
        "learning_objectives": [
            "Convert seamlessly among Degrees, Grades, and Radians.",
            "Use the master conversion relation D/90 = G/100 = 2R/π.",
            "Calculate arc length l = rθ, radius r, or central angle θ, avoiding the degree-vs-radian trap.",
        ],
        "prerequisites": ["Circle circumference C = 2πr", "Ratio and proportion"],
        "basics_explanation": [
            {
                "heading": "1. The Three Systems of Angle Measurement",
                "body": "One right angle equals: 90 degrees (90°) in the Sexagesimal system; 100 grades (100ᵍ) in the Centesimal system; and π/2 radians in the Circular system. Thus a straight angle is 180° = 200ᵍ = π radians.",
                "rule_note": "Master conversion formula: D / 90 = G / 100 = 2R / π (equivalently D / 180 = G / 200 = R / π).",
                "nepali_term": "षष्टिक प्रणाली (Sexagesimal), शतांशक प्रणाली (Centesimal), वृत्तीय प्रणाली (Circular/Radian)",
            },
            {
                "heading": "2. Why Radians Matter for Arc Length (l = rθ)",
                "body": "One radian is the angle subtended at the center of a circle by an arc whose length equals the radius r. Therefore, an arc of length l subtends angle θ = l/r radians, giving l = rθ. If you accidentally plug degrees (like 60°) directly into l = rθ without converting to radians (π/3), your answer will be wildly wrong!",
                "rule_note": "ALWAYS convert θ to radians BEFORE applying l = rθ.",
                "nepali_term": "अर्धव्यास (Radius), चाप (Arc), रेडियन (Radian)",
            },
        ],
        "definitions": [
            {"term_en": "1 Radian", "term_np": "१ रेडियन", "definition": "The central angle subtended by an arc of length equal to the radius of the circle.", "latex": "1\\text{ rad} = \\frac{180^\\circ}{\\pi} \\approx 57.2958^\\circ"},
            {"term_en": "Arc Length", "term_np": "चापको लम्बाइ", "definition": "Length of a circular arc of radius r subtending central angle θ (in radians).", "latex": "l = r\\theta\\;(\\theta \\text{ in radians})"},
        ],
        "formulas": [
            {"name": "Angle System Conversion", "latex": "\\frac{D}{90} = \\frac{G}{100} = \\frac{2R}{\\pi}", "when_to_use": "Converting between Degrees, Grades, and Radians."},
            {"name": "Degree to Radian", "latex": "R = D \\times \\frac{\\pi}{180}", "when_to_use": "Quickly converting degrees to radians."},
            {"name": "Arc Length Formula", "latex": "l = r\\theta", "when_to_use": "Finding arc length, radius, or angle (θ MUST be in radians)."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q16 Style): Converting 60° and Finding Arc Length",
                "problem": "A circle has radius r = 7 cm and central angle 60°. (a) Convert 60° into Grades and Radians. (b) Find the actual arc length using π = 22/7.",
                "steps": [
                    {"action": "Convert 60° to Grades", "expression": "\\frac{60}{90} = \\frac{G}{100} \\implies G = \\frac{6000}{90} = \\frac{200}{3}^g \\approx 66.67^g", "why": "Use D/90 = G/100.", "rule": "Degree-Grade Relation"},
                    {"action": "Convert 60° to Radians", "expression": "R = 60 \\times \\frac{\\pi}{180} = \\frac{\\pi}{3}\\text{ rad}", "why": "Multiply degrees by π/180.", "rule": "Degree-Radian Relation"},
                    {"action": "Compute arc length l = rθ", "expression": "l = 7 \\times \\frac{\\pi}{3} = 7 \\times \\frac{22}{7 \\times 3} = \\frac{22}{3}\\text{ cm} \\approx 7.33\\text{ cm}", "why": "Use θ in radians (π/3), NOT 60!", "rule": "Circular Arc Length"},
                ],
                "verification": "60° is 1/6 of a full circle (360°). Full circumference = 2π(7) = 44 cm. One-sixth is 44/6 = 22/3 cm. Verified!",
                "final_answer": "22/3",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Computing l = 7 × 60 = 420 cm instead of converting 60° to radians", "why_wrong": "The formula l = rθ is derived ONLY for radian measure.", "correction": "Always convert degrees to radians first: θ = 60 × π/180 = π/3."},
            {"mistake": "Multiplying by 180/π instead of π/180 when converting degrees to radians", "why_wrong": "180° = π rad, so 1° = π/180 rad.", "correction": "To get radians, put π in the numerator."},
        ],
        "practice_questions": [
            {"prompt": "Convert 90° into radians.", "answer": "pi/2"},
            {"prompt": "Find the arc length when r = 14 cm and θ = π/2 radians (use π = 22/7).", "answer": "22"},
        ],
        "revision_summary": [
            "90° = 100ᵍ = π/2 radians.",
            "Degrees → Radians: multiply by π/180.",
            "l = rθ ALWAYS requires θ in radians.",
        ],
        "nepali_glossary": [
            {"en": "Degree", "np": "डिग्री", "pronunciation": "Degree"},
            {"en": "Grade", "np": "शतांशक / ग्रेड", "pronunciation": "Shatanshak"},
            {"en": "Radian", "np": "रेडियन", "pronunciation": "Radian"},
            {"en": "Arc", "np": "चाप", "pronunciation": "Chaap"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 2.2: TRIGONOMETRIC RATIOS ====================
    {
        "id": "les-2-2-1",
        "chapter_id": "ch-2-2",
        "order_index": 1,
        "subtopic_name": "Six Ratios, Pythagoras Method & Standard Angles (0°, 30°, 45°, 60°, 90°)",
        "title_en": "Trigonometric Ratios and Standard Angles",
        "title_np": "त्रिकोणमितीय अनुपात र मानक कोणहरू",
        "introduction": (
            "Trigonometry studies the link between angles and side ratios in triangles. No matter how big or small a right-angled triangle is, "
            "if it has an acute angle θ, the ratio of opposite side (p) to hypotenuse (h) is ALWAYS the same number: sin θ."
        ),
        "learning_objectives": [
            "Label hypotenuse (h), perpendicular (p), and base (b) accurately for a chosen reference angle θ.",
            "Find any trigonometric ratio from one given ratio using Pythagoras theorem h² = p² + b².",
            "Recall and apply exact values for 0°, 30°, 45°, 60°, and 90°.",
        ],
        "prerequisites": ["Pythagoras Theorem", "Fractions and square roots"],
        "basics_explanation": [
            {
                "heading": "1. Identifying p, b, and h",
                "body": "Hypotenuse (h, कर्ण) is always opposite the 90° angle. Perpendicular (p, लम्ब) is opposite the reference angle θ. Base (b, आधार) is adjacent to θ. If you switch reference angle to the other acute angle, p and b swap!",
                "rule_note": "Mnemonic: SOH-CAH-TOA or 'Some People Have Curly Brown Hair Turned Permanently Black' → sin=p/h, cos=b/h, tan=p/b.",
                "nepali_term": "लम्ब (p), आधार (b), कर्ण (h)",
            },
            {
                "heading": "2. Finding Other Ratios from One Ratio",
                "body": "Suppose cot θ = 12/5. Since cot θ = b/p, let b = 12k and p = 5k. By Pythagoras, h = √(p² + b²) = √(25k² + 144k²) = 13k. Then cos θ = b/h = 12/13 and tan θ = p/b = 5/12.",
                "rule_note": "Common Pythagorean triples to spot quickly: (3,4,5), (5,12,13), (8,15,17), (7,24,25).",
                "nepali_term": "पाइथागोरस साध्य (Pythagoras Theorem)",
            },
            {
                "heading": "3. Exact Standard Angles Table",
                "body": "For sin(0°, 30°, 45°, 60°, 90°), write √0/2, √1/2, √2/2, √3/2, √4/2 → 0, 1/2, 1/√2, √3/2, 1. Reverse the order for cos! Divide sin/cos to get tan.",
                "rule_note": "Keep exact surd forms (like √3/2), not rounded decimals, unless asked.",
                "nepali_term": "मानक कोण (Standard Angles)",
            },
        ],
        "definitions": [
            {"term_en": "Sine, Cosine, Tangent", "term_np": "साइन, कोसाइन, ट्यान्जेन्ट", "definition": "Primary ratios of right-triangle sides relative to angle θ.", "latex": "\\sin\\theta=\\frac{p}{h},\\quad \\cos\\theta=\\frac{b}{h},\\quad \\tan\\theta=\\frac{p}{b}"},
        ],
        "formulas": [
            {"name": "Six Trigonometric Ratios", "latex": "\\sin\\theta=\\frac{p}{h},\\;\\cos\\theta=\\frac{b}{h},\\;\\tan\\theta=\\frac{p}{b},\\;\\csc\\theta=\\frac{h}{p},\\;\\sec\\theta=\\frac{h}{b},\\;\\cot\\theta=\\frac{b}{p}", "when_to_use": "Computing ratios from triangle sides."},
            {"name": "Pythagoras Theorem", "latex": "h^2 = p^2 + b^2", "when_to_use": "Finding the missing third side of a right triangle."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q7): Given cot θ = 12/5, find cos θ and 13 cos θ + 24 tan θ",
                "problem": "Given cot θ = 12/5 (θ acute), calculate cos θ and evaluate 13 cos θ + 24 tan θ.",
                "steps": [
                    {"action": "Relate cot θ to sides b and p", "expression": "\\cot\\theta = \\frac{b}{p} = \\frac{12}{5} \\implies b = 12k,\\; p = 5k", "why": "By definition cot θ = base / perpendicular.", "rule": "Definition of cot θ"},
                    {"action": "Find hypotenuse h using Pythagoras", "expression": "h = \\sqrt{p^2 + b^2} = \\sqrt{(5k)^2 + (12k)^2} = \\sqrt{169k^2} = 13k", "why": "Hypotenuse is positive.", "rule": "Pythagoras Theorem"},
                    {"action": "Compute cos θ and tan θ", "expression": "\\cos\\theta = \\frac{b}{h} = \\frac{12}{13},\\quad \\tan\\theta = \\frac{p}{b} = \\frac{5}{12}", "why": "Substitute b, p, h and cancel k.", "rule": "Ratio Definitions"},
                    {"action": "Evaluate 13 cos θ + 24 tan θ", "expression": "13\\left(\\frac{12}{13}\\right) + 24\\left(\\frac{5}{12}\\right) = 12 + 10 = 22", "why": "Cancel common denominators cleanly before adding.", "rule": "Fraction Arithmetic"},
                ],
                "verification": "Check sin²θ + cos²θ = (5/13)² + (12/13)² = (25 + 144)/169 = 1. Verified!",
                "final_answer": "22",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Confusing cot θ = p/b instead of b/p", "why_wrong": "tan θ = p/b, so its reciprocal cot θ is b/p.", "correction": "Always pair reciprocals: sin↔csc, cos↔sec, tan↔cot."},
        ],
        "practice_questions": [
            {"prompt": "In a right triangle, if sin θ = 3/5, find cos θ.", "answer": "4/5"},
            {"prompt": "Evaluate sin²(30°) + cos²(30°).", "answer": "1"},
        ],
        "revision_summary": [
            "sin = p/h, cos = b/h, tan = p/b and reciprocals csc = h/p, sec = h/b, cot = b/p.",
            "Always find the third side via h² = p² + b².",
            "Memorize exact values of 0°, 30°, 45°, 60°, 90°.",
        ],
        "nepali_glossary": [
            {"en": "Perpendicular", "np": "लम्ब", "pronunciation": "Lamba"},
            {"en": "Base", "np": "आधार", "pronunciation": "Aadhar"},
            {"en": "Hypotenuse", "np": "कर्ण", "pronunciation": "Karna"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 2.3: TRIGONOMETRIC IDENTITIES ====================
    {
        "id": "les-2-3-1",
        "chapter_id": "ch-2-3",
        "order_index": 1,
        "subtopic_name": "Fundamental Identities, Proofs & Trigonometric Rationalisation",
        "title_en": "Trigonometric Identities and Proof Strategies",
        "title_np": "त्रिकोणमितीय सर्वसमिका र प्रमाण विधि",
        "introduction": (
            "An identity is an equation true for EVERY valid angle θ (unlike a conditional equation true only for specific angles). "
            "Mastering three Pythagorean identities and a systematic proof toolkit lets you prove virtually any Grade 9 identity cleanly."
        ),
        "learning_objectives": [
            "Derive sin²θ + cos²θ = 1, 1 + tan²θ = sec²θ, and 1 + cot²θ = csc²θ from Pythagoras theorem.",
            "Prove trigonometric identities by transforming LHS to RHS without cross-multiplying across '='.",
            "Rationalise expressions like √((1 - sin θ)/(1 + sin θ)).",
        ],
        "prerequisites": ["Six trigonometric ratios", "Algebraic factoring & LCM of fractions"],
        "basics_explanation": [
            {
                "heading": "1. The Three Pythagorean Identities",
                "body": "Start from p² + b² = h². Divide by h² → (p/h)² + (b/h)² = 1 → sin²θ + cos²θ = 1. Divide by b² → tan²θ + 1 = sec²θ. Divide by p² → 1 + cot²θ = csc²θ. Each gives two rearranged forms (like 1 - sin²θ = cos²θ).",
                "rule_note": "Never assume LHS = RHS while proving! Start strictly from ONE side (usually the more complex side) and transform step-by-step until it equals the other side.",
                "nepali_term": "सर्वसमिका (Identity)",
            },
            {
                "heading": "2. The 4-Step Proof Strategy",
                "body": "(1) Pick the more complicated side. (2) If stuck, rewrite everything in terms of sin θ and cos θ. (3) Look for algebraic patterns: a² - b², common denominators, or rationalising factors (1 ± sin θ). (4) Apply Pythagorean identities to simplify to RHS.",
                "rule_note": "Under a square root like √((1 - sin θ)/(1 + sin θ)), multiply inside top and bottom by the conjugate (1 - sin θ)!",
                "nepali_term": "बायाँ पक्ष (LHS), दायाँ पक्ष (RHS)",
            },
        ],
        "definitions": [
            {"term_en": "Trigonometric Identity", "term_np": "त्रिकोणमितीय सर्वसमिका", "definition": "An equality of trigonometric expressions valid for all permissible values of the angle.", "latex": "\\sin^2\\theta + \\cos^2\\theta = 1"},
        ],
        "formulas": [
            {"name": "Pythagorean Identity 1", "latex": "\\sin^2\\theta + \\cos^2\\theta = 1 \\iff \\cos^2\\theta = 1 - \\sin^2\\theta", "when_to_use": "Simplifying expressions with sin² and cos²."},
            {"name": "Pythagorean Identity 2", "latex": "\\sec^2\\theta - \\tan^2\\theta = 1", "when_to_use": "Linking sec θ and tan θ."},
            {"name": "Pythagorean Identity 3", "latex": "\\csc^2\\theta - \\cot^2\\theta = 1", "when_to_use": "Linking csc θ and cot θ."},
            {"name": "Quotient Relations", "latex": "\\tan\\theta = \\frac{\\sin\\theta}{\\cos\\theta},\\quad \\cot\\theta = \\frac{\\cos\\theta}{\\sin\\theta}", "when_to_use": "Converting expressions into sin and cos."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q6): Proving √((1 - sin θ)/(1 + sin θ)) = sec θ - tan θ",
                "problem": "Prove that √((1 - sin θ)/(1 + sin θ)) = sec θ - tan θ (for acute θ).",
                "steps": [
                    {"action": "Multiply inside root by conjugate of (1 + sin θ)", "expression": "\\text{LHS} = \\sqrt{\\frac{(1-\\sin\\theta)(1-\\sin\\theta)}{(1+\\sin\\theta)(1-\\sin\\theta)}}", "why": "Rationalising factor of (1 + sin θ) is (1 - sin θ).", "rule": "Conjugate Rationalisation"},
                    {"action": "Apply difference of squares in denominator", "expression": "= \\sqrt{\\frac{(1-\\sin\\theta)^2}{1 - \\sin^2\\theta}}", "why": "(1+sin θ)(1-sin θ) = 1 - sin²θ.", "rule": "Algebraic Identity (a+b)(a-b)"},
                    {"action": "Replace 1 - sin²θ with cos²θ", "expression": "= \\sqrt{\\frac{(1-\\sin\\theta)^2}{\\cos^2\\theta}} = \\frac{1-\\sin\\theta}{\\cos\\theta}", "why": "Both numerator and denominator are perfect squares.", "rule": "Pythagorean Identity"},
                    {"action": "Split the fraction", "expression": "= \\frac{1}{\\cos\\theta} - \\frac{\\sin\\theta}{\\cos\\theta} = \\sec\\theta - \\tan\\theta = \\text{RHS}", "why": "1/cos θ = sec θ and sin θ/cos θ = tan θ.", "rule": "Reciprocal & Quotient Identities"},
                ],
                "verification": "Test θ = 30°: LHS = √((1 - 0.5)/(1 + 0.5)) = √(1/3) = 1/√3. RHS = sec 30° - tan 30° = 2/√3 - 1/√3 = 1/√3. Verified!",
                "final_answer": "sec(theta) - tan(theta)",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Writing √(1 - sin²θ) = 1 - sin θ", "why_wrong": "Square root does NOT split across subtraction!", "correction": "First replace 1 - sin²θ with cos²θ, THEN take √(cos²θ) = cos θ."},
        ],
        "practice_questions": [
            {"prompt": "Simplify (1 - cos²θ) / sin θ.", "answer": "sin(theta)"},
            {"prompt": "Simplify tan θ · cos θ.", "answer": "sin(theta)"},
        ],
        "revision_summary": [
            "sin²θ + cos²θ = 1, sec²θ - tan²θ = 1, csc²θ - cot²θ = 1.",
            "Always start proofs from LHS or RHS independently.",
            "Check your proof numerically by plugging in θ = 30° or 45°.",
        ],
        "nepali_glossary": [
            {"en": "Identity", "np": "सर्वसमिका", "pronunciation": "Sarvasamika"},
            {"en": "Proof", "np": "प्रमाण", "pronunciation": "Praman"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 2.4: ALLIED ANGLES ====================
    {
        "id": "les-2-4-1",
        "chapter_id": "ch-2-4",
        "order_index": 1,
        "subtopic_name": "Quadrants, ASTC Rule & Reduction of Allied Angles",
        "title_en": "Trigonometric Ratios of Allied Angles & ASTC Rule",
        "title_np": "सम्बद्ध कोणका त्रिकोणमितीय अनुपात र चतुर्थांश नियम",
        "introduction": (
            "What is sin(120°) or cos(286°)? Right triangles only hold acute angles under 90°, so we place angles on the Cartesian coordinate plane! "
            "With just two rules—the ASTC sign rule and the 90°/180° co-ratio rule—you can reduce ANY angle to an acute angle in seconds."
        ),
        "learning_objectives": [
            "Determine the sign (+ or -) of every trig ratio in Quadrants I, II, III, and IV using ASTC.",
            "Apply co-ratio changes for odd multiples of 90° (90° ± θ, 270° ± θ) and keep the same ratio for 180° ± θ, 360° ± θ.",
            "Find matching angles in another quadrant with the same trig value.",
        ],
        "prerequisites": ["Coordinate plane quadrants", "Standard angles 0°–90°"],
        "basics_explanation": [
            {
                "heading": "1. The ASTC Sign Rule (All Silver Tea Cups / Add Sugar To Coffee)",
                "body": "Quadrant I (0°–90°): ALL ratios positive. Quadrant II (90°–180°): ONLY sin & csc positive. Quadrant III (180°–270°): ONLY tan & cot positive. Quadrant IV (270°–360°): ONLY cos & sec positive.",
                "rule_note": "Always check the sign of the ORIGINAL ratio in the ORIGINAL angle's quadrant!",
                "nepali_term": "चतुर्थांश (Quadrant)",
            },
            {
                "heading": "2. Change vs. No-Change Rule",
                "body": "Write the angle as k × 90° ± θ. If k is ODD (90° ± θ or 270° ± θ), switch to the co-ratio: sin ↔ cos, tan ↔ cot, sec ↔ csc. If k is EVEN (180° ± θ or 360° ± θ), keep the SAME ratio!",
                "rule_note": "Example: sin(112°) = sin(90° + 22°). Quadrant II → sin is positive (+); odd multiple of 90° → sin switches to cos. Answer: +cos(22°).",
                "nepali_term": "सम्बद्ध कोण (Allied Angles), न्यून कोण (Acute Angle)",
            },
        ],
        "definitions": [
            {"term_en": "Allied Angles", "term_np": "सम्बद्ध कोण", "definition": "Angles whose sum or difference is 0° or a multiple of 90°.", "latex": "\\sin(90^\\circ + \\theta) = \\cos\\theta,\\quad \\cos(360^\\circ - \\theta) = \\cos\\theta"},
        ],
        "formulas": [
            {"name": "90° ± θ Formulas", "latex": "\\sin(90^\\circ+\\theta)=\\cos\\theta,\\; \\cos(90^\\circ+\\theta)=-\\sin\\theta,\\; \\tan(90^\\circ+\\theta)=-\\cot\\theta", "when_to_use": "Reducing 2nd-quadrant angles via 90°."},
            {"name": "180° − θ & 360° − θ Formulas", "latex": "\\sin(180^\\circ-\\theta)=\\sin\\theta,\\; \\cos(360^\\circ-\\theta)=\\cos\\theta", "when_to_use": "Finding equal sine in Q2 or equal cosine in Q4."},
            {"name": "Negative Angles", "latex": "\\sin(-\\theta)=-\\sin\\theta,\\; \\cos(-\\theta)=\\cos\\theta,\\; \\tan(-\\theta)=-\\tan\\theta", "when_to_use": "Handling clockwise (negative) angles in Quadrant IV."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q5): Reducing sin 112° and Matching cos 74° in Quadrant IV",
                "problem": "(a) Convert sin 112° to an acute-angle ratio using sin(90° + θ) = cos θ. (b) Find the 4th-quadrant angle having the same cosine value as cos 74°.",
                "steps": [
                    {"action": "Rewrite 112° as 90° + θ", "expression": "\\sin 112^\\circ = \\sin(90^\\circ + 22^\\circ)", "why": "112 - 90 = 22°, which is acute.", "rule": "Angle Decomposition"},
                    {"action": "Apply sin(90° + θ) = cos θ", "expression": "= \\cos 22^\\circ", "why": "112° is in Quadrant II where sin > 0, and 90° swaps sin to cos.", "rule": "Allied Angle Rule"},
                    {"action": "Use Quadrant IV cosine identity", "expression": "\\cos(360^\\circ - \\theta) = \\cos\\theta \\implies \\cos(360^\\circ - 74^\\circ) = \\cos 286^\\circ", "why": "Cosine is positive in Quadrant IV, and 360° - 74° = 286° lies between 270° and 360°.", "rule": "ASTC & 360°-θ Rule"},
                ],
                "verification": "cos(286°) = cos(74°) ≈ 0.2756 and sin(112°) = cos(22°) ≈ 0.9272. Verified!",
                "final_answer": "286",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Writing cos(90° + θ) = +sin θ", "why_wrong": "In Quadrant II, the ORIGINAL function cos is NEGATIVE!", "correction": "Always check the sign of the ORIGINAL ratio (cos in Q2 is negative), so cos(90° + θ) = -sin θ."},
        ],
        "practice_questions": [
            {"prompt": "Find the exact value of sin(150°).", "answer": "1/2"},
            {"prompt": "If sin(90° + A) = 1/2 (A acute), find A in degrees.", "answer": "60"},
        ],
        "revision_summary": [
            "ASTC: Q1 All+, Q2 Sin+, Q3 Tan+, Q4 Cos+.",
            "Odd multiple of 90° (90°, 270°) → switch co-ratio; Even multiple (180°, 360°) → keep ratio.",
            "Sign ALWAYS comes from the original function in its quadrant.",
        ],
        "nepali_glossary": [
            {"en": "Quadrant", "np": "चतुर्थांश", "pronunciation": "Chaturthansha"},
            {"en": "Acute Angle", "np": "न्यून कोण", "pronunciation": "Nyuna Kon"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 3.1: COORDINATE GEOMETRY ====================
    {
        "id": "les-3-1-1",
        "chapter_id": "ch-3-1",
        "order_index": 1,
        "subtopic_name": "Distance, Section Formula, Locus, Slope & Straight Line Equations",
        "title_en": "Coordinate Geometry: Distance, Section, Locus & Straight Lines",
        "title_np": "निर्देशाङ्क ज्यामिति: दूरी, विभाजन, बिन्दुपथ र सिधा रेखा",
        "introduction": (
            "Geometry accounts for 20 of the 75 marks in the official CDC Grade 9 exam—the largest weight of any unit! "
            "Coordinate Geometry translates geometric shapes (distances, midpoints, loci, straight lines) into clean algebraic equations."
        ),
        "learning_objectives": [
            "Compute distance between two points and division points using internal/external section formulas.",
            "Derive the equation of a locus such as a perpendicular bisector (PA = PB) or circle (PA = r).",
            "Find slope m and write straight-line equations in slope-intercept, double-intercept, normal, and general ax + by + c = 0 forms.",
        ],
        "prerequisites": ["Pythagoras Theorem", "Linear equations in x and y", "Squaring binomials (a - b)²"],
        "basics_explanation": [
            {
                "heading": "1. Distance & Section Formulas",
                "body": "The distance between A(x₁, y₁) and B(x₂, y₂) comes directly from Pythagoras: d = √((x₂ - x₁)² + (y₂ - y₁)²). A point P(x, y) dividing AB internally in ratio m₁ : m₂ has coordinates ((m₁x₂ + m₂x₁)/(m₁ + m₂), (m₁y₂ + m₂y₁)/(m₁ + m₂)). For midpoint, m₁ = m₂ = 1.",
                "rule_note": "Notice the cross-pairing in Section Formula: m₁ multiplies x₂ (the FAR endpoint) and m₂ multiplies x₁!",
                "nepali_term": "दूरी सूत्र (Distance Formula), विभाजन सूत्र (Section Formula)",
            },
            {
                "heading": "2. Locus of a Moving Point (बिन्दुपथ)",
                "body": "A locus is the path traced by a moving point P(x, y) obeying a geometric rule. Example: if P stays at a fixed distance 5 from (2, 3), its locus is a Circle; if PA = PB for two fixed points A and B, squaring PA² = PB² cancels x² and y² to yield the Straight Line perpendicular bisector!",
                "rule_note": "Always square both sides of PA = PB → PA² = PB² to eliminate square roots cleanly.",
                "nepali_term": "बिन्दुपथ (Locus), लम्बार्धक (Perpendicular Bisector)",
            },
            {
                "heading": "3. Straight Line Forms",
                "body": "Choose the equation form matching the given clues: (a) Slope m & y-intercept c → y = mx + c; (b) x-intercept a & y-intercept b → x/a + y/b = 1; (c) Point (x₁, y₁) & slope m → y - y₁ = m(x - x₁); (d) Perpendicular length p & angle α → x cos α + y sin α = p. Finally rearrange into ax + by + c = 0 if asked.",
                "rule_note": "Verification: plug any given point on the line back into your final equation—LHS MUST equal RHS!",
                "nepali_term": "झुकाव (Slope), खण्ड (Intercept), सिधा रेखा (Straight Line)",
            },
        ],
        "definitions": [
            {"term_en": "Locus", "term_np": "बिन्दुपथ", "definition": "The path (set of all points) traced by a moving point satisfying a given geometric condition.", "latex": "PA = PB \\implies (x-x_1)^2+(y-y_1)^2=(x-x_2)^2+(y-y_2)^2"},
            {"term_en": "Slope", "term_np": "झुकाव", "definition": "Ratio of vertical rise to horizontal run between two points on a line.", "latex": "m = \\frac{y_2 - y_1}{x_2 - x_1} = \\tan\\theta"},
        ],
        "formulas": [
            {"name": "Distance Formula", "latex": "d = \\sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}", "when_to_use": "Finding length between two coordinate points."},
            {"name": "Internal Section Formula", "latex": "P(x, y) = \\left(\\frac{m_1 x_2 + m_2 x_1}{m_1 + m_2},\\; \\frac{m_1 y_2 + m_2 y_1}{m_1 + m_2}\\right)", "when_to_use": "Finding a point dividing segment AB in ratio m₁:m₂."},
            {"name": "Slope-Intercept Form", "latex": "y = mx + c", "when_to_use": "When slope m and y-intercept c are known."},
            {"name": "Double-Intercept Form", "latex": "\\frac{x}{a} + \\frac{y}{b} = 1", "when_to_use": "When x-intercept a and y-intercept b are given or related."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q8): Double-Intercept Line Through (4, -3)",
                "problem": "A line l passes through (4, -3) and its x-intercept is twice its y-intercept. Find the equation of line l in the form ax + by + c = 0.",
                "steps": [
                    {"action": "Assign intercepts in terms of p", "expression": "y\\text{-intercept } b = p \\implies x\\text{-intercept } a = 2p", "why": "Problem states x-intercept is twice y-intercept.", "rule": "Variable Setup"},
                    {"action": "Write double-intercept form", "expression": "\\frac{x}{2p} + \\frac{y}{p} = 1", "why": "Use x/a + y/b = 1 because intercepts are specified.", "rule": "Double-Intercept Form"},
                    {"action": "Substitute point (4, -3) to find p", "expression": "\\frac{4}{2p} + \\frac{-3}{p} = 1 \\implies \\frac{2 - 3}{p} = 1 \\implies p = -1", "why": "Since (4, -3) lies on the line, it satisfies the equation.", "rule": "Point Satisfaction"},
                    {"action": "Substitute p = -1 and simplify to ax + by + c = 0", "expression": "\\frac{x}{-2} + \\frac{y}{-1} = 1 \\implies x + 2y + 2 = 0", "why": "Multiply entire equation by -2 and bring all terms to one side.", "rule": "Standard Linear Form"},
                ],
                "verification": "Check (4, -3): 4 + 2(-3) + 2 = 4 - 6 + 2 = 0. Check intercepts: x-int = -2, y-int = -1 (-2 is twice -1!). Verified!",
                "final_answer": "x + 2*y + 2 = 0",
            },
        ],
        "visual_config": {
            "type": "coordinate_line",
            "title": "Straight Line x + 2y + 2 = 0 with Intercepts (-2, 0), (0, -1) and Point (4, -3)",
            "a": 1,
            "b": 2,
            "c": 2,
            "points": [[-2, 0], [0, -1], [4, -3]],
        },
        "common_mistakes": [
            {"mistake": "Pairing m₁ with x₁ in section formula", "why_wrong": "Cross-multiplication is required: m₁ goes with the SECOND point x₂.", "correction": "Use (m₁x₂ + m₂x₁)/(m₁ + m₂)."},
            {"mistake": "Forgetting the middle term -2ab when expanding (x - 3)²", "why_wrong": "(x - 3)² = x² - 6x + 9, NOT x² - 9.", "correction": "Always expand using (a - b)² = a² - 2ab + b²."},
        ],
        "practice_questions": [
            {"prompt": "Find the distance between A(1, 2) and B(4, 6).", "answer": "5"},
            {"prompt": "Find the equation of the locus of P(x, y) equidistant from A(1, 2) and B(3, 6).", "answer": "x + 2*y - 10 = 0"},
        ],
        "revision_summary": [
            "Distance: √((x₂-x₁)² + (y₂-y₁)²); Midpoint: ((x₁+x₂)/2, (y₁+y₂)/2).",
            "Locus PA = PB gives the perpendicular bisector; PA = r gives a circle.",
            "Always verify line equations by plugging the given point back in.",
        ],
        "nepali_glossary": [
            {"en": "Coordinate", "np": "निर्देशाङ्क", "pronunciation": "Nirdeshanka"},
            {"en": "Slope", "np": "झुकाव", "pronunciation": "Jhukav"},
            {"en": "Locus", "np": "बिन्दुपथ", "pronunciation": "Bindupath"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 3.2: TRANSFORMATION ====================
    {
        "id": "les-3-2-1",
        "chapter_id": "ch-3-2",
        "order_index": 1,
        "subtopic_name": "Reflection, Rotation, Translation & Enlargement on the Coordinate Plane",
        "title_en": "Geometric Transformations on the Coordinate Plane",
        "title_np": "स्थानान्तरण: परावर्तन, परिक्रमण, स्थानान्तरण र विस्तारण",
        "introduction": (
            "A geometric transformation moves or resizes every point P(x, y) of an object to a new image point P'(x', y'). "
            "Reflection, Rotation, and Translation preserve size and shape (isometries), while Enlargement scales distances by factor k."
        ),
        "learning_objectives": [
            "Compute image coordinates under reflection, rotation, translation, and enlargement.",
            "Plot object and image triangles on the same coordinate grid.",
            "Identify the exact transformation rule (center, angle, direction, or vector) from object and image points.",
        ],
        "prerequisites": ["Plotting points in all four quadrants"],
        "basics_explanation": [
            {
                "heading": "1. Translation (स्थानान्तरण)",
                "body": "Sliding every point by vector T(a, b) simply adds a to x and b to y: P(x, y) → P'(x + a, y + b). All line segments stay parallel and equal in length.",
                "rule_note": "If P(1, 2) → P'(6, -1), the translation vector is (6 - 1, -1 - 2) = (5, -3).",
                "nepali_term": "स्थानान्तरण (Translation)",
            },
            {
                "heading": "2. Reflection (परावर्तन) & Rotation (परिक्रमण)",
                "body": "Reflections flip signs or swap coordinates: X-axis: (x, -y); Y-axis: (-x, y); line y = x: (y, x); line y = -x: (-y, -x). Rotations about origin O(0, 0): +90° (anticlockwise): (-y, x); -90° (clockwise): (y, -x); 180° (either direction): (-x, -y).",
                "rule_note": "Check rotation direction visually: (2, 3) in Q1 rotated +90° anticlockwise lands in Q2 at (-3, 2)!",
                "nepali_term": "परावर्तन (Reflection), परिक्रमण (Rotation), विस्तारण (Enlargement)",
            },
        ],
        "definitions": [
            {"term_en": "Isometry", "term_np": "समानदूरी स्थानान्तरण", "definition": "A transformation preserving distances (reflection, rotation, translation).", "latex": "A'B' = AB"},
        ],
        "formulas": [
            {"name": "Translation by (a, b)", "latex": "P(x, y) \\to P'(x + a, y + b)", "when_to_use": "Shifting a figure horizontally and vertically."},
            {"name": "Reflections", "latex": "X\\text{-axis}:(x,-y),\\; Y\\text{-axis}:(-x,y),\\; y=x:(y,x),\\; y=-x:(-y,-x)", "when_to_use": "Mirroring across standard axes/diagonals."},
            {"name": "Rotations about Origin", "latex": "+90^\\circ(\\text{ACW}):(-y,x),\\; -90^\\circ(\\text{CW}):(y,-x),\\; 180^\\circ:(-x,-y)", "when_to_use": "Rotating figures about (0, 0)."},
            {"name": "Enlargement E[(0,0), k]", "latex": "P(x, y) \\to P'(kx, ky)", "when_to_use": "Scaling a figure from origin by scale factor k."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q10 & Q17.c): Translation & Identifying Rotation",
                "problem": "(a) Translate A(1, 2), B(6, 3), C(4, 6) by P(x, y) → P'(x + 5, y - 3). (b) Identify the rotation mapping P(2, 3) → P'(-3, 2), Q(7, 3) → Q'(-3, 7).",
                "steps": [
                    {"action": "Apply translation rule to each vertex", "expression": "A'(1+5, 2-3)=(6,-1),\\; B'(11,0),\\; C'(9,3)", "why": "Add 5 to every x-coordinate and subtract 3 from every y-coordinate.", "rule": "Translation Rule"},
                    {"action": "Compare P(2,3) → P'(-3,2) and Q(7,3) → Q'(-3,7)", "expression": "(x, y) \\to (-y, x)", "why": "x and y swapped, and the new first coordinate is negated.", "rule": "Pattern Matching"},
                    {"action": "Identify center, angle, and direction", "expression": "\\text{Center: Origin }(0,0),\\; \\text{Angle: }90^\\circ,\\; \\text{Direction: Anticlockwise (+90}^\\circ)", "why": "(x, y) → (-y, x) is the exact formula for +90° rotation about the origin.", "rule": "Rotation About Origin"},
                ],
                "verification": "Check R(2, 7) → (-7, 2) under (-y, x): matches CDC Model Q17.c! Verified!",
                "final_answer": "A'(6,-1), B'(11,0), C'(9,3)",
            },
        ],
        "visual_config": {
            "type": "transformation",
            "title": "Triangle ABC and Translation Image A'B'C' by T(5, -3)",
            "object": [[1, 2], [6, 3], [4, 6]],
            "image": [[6, -1], [11, 0], [9, 3]],
        },
        "common_mistakes": [
            {"mistake": "Mixing up +90° (ACW) and -90° (CW) rotation rules", "why_wrong": "Anticlockwise moves Q1 → Q2 (so x becomes negative: (-y, x)); clockwise moves Q1 → Q4 (so y becomes negative: (y, -x)).", "correction": "Test with the simple point (1, 0): +90° ACW goes to (0, 1) = (-0, 1) → (-y, x)!"},
        ],
        "practice_questions": [
            {"prompt": "Find the image of P(3, -4) under reflection in the X-axis.", "answer": "(3, 4)"},
            {"prompt": "Find the image of A(2, 5) under +90° anticlockwise rotation about origin.", "answer": "(-5, 2)"},
        ],
        "revision_summary": [
            "Always test a rotation rule on (1, 0) if you ever feel unsure about signs.",
            "180° rotation about origin turns every segment parallel to its original orientation.",
        ],
        "nepali_glossary": [
            {"en": "Reflection", "np": "परावर्तन", "pronunciation": "Paravartan"},
            {"en": "Rotation", "np": "परिक्रमण", "pronunciation": "Parikraman"},
            {"en": "Translation", "np": "स्थानान्तरण", "pronunciation": "Sthanantaran"},
            {"en": "Enlargement", "np": "विस्तारण", "pronunciation": "Vistaran"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 4.1: VECTOR ====================
    {
        "id": "les-4-1-1",
        "chapter_id": "ch-4-1",
        "order_index": 1,
        "subtopic_name": "Column Vectors, Magnitude, Direction, Unit Vectors & Operations",
        "title_en": "Vectors: Components, Magnitude, Direction & Operations",
        "title_np": "भेक्टर: घटक, परिमाण, दिशा र क्रियाहरू",
        "introduction": (
            "Temperature (20°C) has only size—it is a scalar. Displacement (5 km North-East) has BOTH magnitude and direction—it is a vector! "
            "On the coordinate plane, vectors let us calculate geometry and physics cleanly using horizontal (x) and vertical (y) components."
        ),
        "learning_objectives": [
            "Write a directed vector AB from initial point A(x₁, y₁) to terminal point B(x₂, y₂) as (x₂ - x₁, y₂ - y₁).",
            "Compute magnitude |v| = √(x² + y²) and explain why |PQ| equals the straight-line distance between P and Q.",
            "Find unit vectors and scale vectors to any desired magnitude in the same direction.",
        ],
        "prerequisites": ["Coordinate plane & Distance formula", "Pythagoras theorem"],
        "basics_explanation": [
            {
                "heading": "1. Column Vector & Position Vector",
                "body": "If a vector starts at A(x₁, y₁) and ends at B(x₂, y₂), then vector AB = (x₂ - x₁, y₂ - y₁) = (x₂ - x₁)i + (y₂ - y₁)j. Always do TERMINAL minus INITIAL! If initial point is the origin O(0, 0), it is called a Position Vector.",
                "rule_note": "Terminal − Initial! If vector a = 3i + 10j ends at (3, 10), then initial point = (3 - 3, 10 - 10) = (0, 0).",
                "nepali_term": "लहर भेक्टर (Column Vector), स्थिति भेक्टर (Position Vector)",
            },
            {
                "heading": "2. Magnitude, Direction & Unit Vector",
                "body": "The magnitude (length, परिमाण) of v = (a, b) is |v| = √(a² + b²), which is a non-negative scalar equal to the straight-line distance between initial and terminal points. A Unit Vector in the direction of v has length 1: û = v / |v|. To get a vector of length k in the same direction, multiply û by k!",
                "rule_note": "Even though vectors have direction, their MAGNITUDE |PQ| is purely the scalar distance between P and Q!",
                "nepali_term": "परिमाण (Magnitude), एकाइ भेक्टर (Unit Vector)",
            },
        ],
        "definitions": [
            {"term_en": "Vector Magnitude", "term_np": "भेक्टरको परिमाण", "definition": "The length of a vector v = (a, b).", "latex": "|\\vec{v}| = \\sqrt{a^2 + b^2}"},
            {"term_en": "Unit Vector", "term_np": "एकाइ भेक्टर", "definition": "A vector of magnitude 1 pointing in the same direction as v.", "latex": "\\hat{v} = \\frac{\\vec{v}}{|\\vec{v}|}"},
        ],
        "formulas": [
            {"name": "Vector from A to B", "latex": "\\overrightarrow{AB} = \\begin{pmatrix} x_2 - x_1 \\\\ y_2 - y_1 \\end{pmatrix}", "when_to_use": "Finding components from endpoints A and B."},
            {"name": "Magnitude & Direction", "latex": "|\\vec{v}| = \\sqrt{a^2 + b^2},\\quad \\tan\\theta = \\frac{b}{a}", "when_to_use": "Computing length and angle with +X axis."},
            {"name": "Vector of Magnitude k Along v", "latex": "\\vec{n} = k \\cdot \\frac{\\vec{v}}{|\\vec{v}|}", "when_to_use": "Constructing a parallel vector with specified length k (CDC Model Q11.c)."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q11 Style): Column Form, Magnitude & Scaled Parallel Vector",
                "problem": "Vector m goes from (1, 2) to (4, 6). (a) Write m in column form. (b) Find |m|. (c) Find vector n in the same direction as m with magnitude 2.",
                "steps": [
                    {"action": "Compute components (Terminal − Initial)", "expression": "\\vec{m} = \\begin{pmatrix} 4 - 1 \\\\ 6 - 2 \\end{pmatrix} = \\begin{pmatrix} 3 \\\\ 4 \\end{pmatrix}", "why": "Subtract initial coordinates from terminal coordinates.", "rule": "Vector Between Two Points"},
                    {"action": "Compute magnitude |m|", "expression": "|\\vec{m}| = \\sqrt{3^2 + 4^2} = \\sqrt{9 + 16} = 5", "why": "Apply Pythagoras to x- and y-components.", "rule": "Vector Magnitude"},
                    {"action": "Scale unit vector by magnitude 2", "expression": "\\vec{n} = 2 \\cdot \\frac{\\vec{m}}{|\\vec{m}|} = \\frac{2}{5}\\begin{pmatrix} 3 \\\\ 4 \\end{pmatrix} = \\begin{pmatrix} 6/5 \\\\ 8/5 \\end{pmatrix}", "why": "Dividing by |m| gives magnitude 1; multiplying by 2 sets magnitude to 2.", "rule": "Unit Vector Scaling"},
                ],
                "verification": "Check |n| = √((6/5)² + (8/5)²) = √(100/25) = √4 = 2. Exact match!",
                "final_answer": "(6/5, 8/5)",
            },
        ],
        "visual_config": {
            "type": "vector_plot",
            "title": "Vector m = (3, 4) with |m| = 5 and Parallel Vector n = (1.2, 1.6) with |n| = 2",
            "vectors": [
                {"label": "m = (3, 4)", "from": [0, 0], "to": [3, 4], "color": "#0f766e"},
                {"label": "n = (1.2, 1.6)", "from": [0, 0], "to": [1.2, 1.6], "color": "#c2410c"},
            ],
        },
        "common_mistakes": [
            {"mistake": "Doing Initial − Terminal instead of Terminal − Initial", "why_wrong": "Reversing subtraction flips the vector to its opposite direction (-v).", "correction": "For AB, ALWAYS compute B - A."},
        ],
        "practice_questions": [
            {"prompt": "Find the vector PQ from P(2, 3) to Q(7, 3).", "answer": "(5, 0)"},
            {"prompt": "Find the magnitude of vector v = (6, -8).", "answer": "10"},
        ],
        "revision_summary": [
            "AB = B - A (Terminal minus Initial).",
            "|v| = √(a² + b²) is always non-negative.",
            "Vector of magnitude k along v is k · (v / |v|).",
        ],
        "nepali_glossary": [
            {"en": "Vector", "np": "भेक्टर", "pronunciation": "Vector"},
            {"en": "Magnitude", "np": "परिमाण", "pronunciation": "Pariman"},
            {"en": "Column Vector", "np": "लहर भेक्टर", "pronunciation": "Lahar Vector"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 5.1: STATISTICS ====================
    {
        "id": "les-5-1-1",
        "chapter_id": "ch-5-1",
        "order_index": 1,
        "subtopic_name": "Quartiles, Box-and-Whisker Plots, QD, Mean Deviation & Standard Deviation",
        "title_en": "Statistics: Quartiles, Box Plots and Measures of Dispersion",
        "title_np": "तथ्याङ्कशास्त्र: चतुर्थांश, बक्स प्लट र विचलनका मापनहरू",
        "introduction": (
            "Two classes can have the exact same average score (50), yet one class has scores tightly clustered (48–52) while the other ranges wildly (10–90). "
            "Measures of dispersion tell us how spread out data is—starting from Quartiles & Box Plots up to Standard Deviation."
        ),
        "learning_objectives": [
            "Arrange data in ascending order and compute Lower Quartile (Q₁), Median (Q₂), and Upper Quartile (Q₃).",
            "Read and interpret Five-Number Summaries on Box-and-Whisker plots.",
            "Compute Range, Quartile Deviation, Mean Deviation, and Standard Deviation (σ), and prove why σ can NEVER be negative.",
        ],
        "prerequisites": ["Sorting numbers", "Arithmetic Mean (x̄ = Σx/N)", "Squares and square roots"],
        "basics_explanation": [
            {
                "heading": "1. Quartiles & Box-and-Whisker Plot",
                "body": "FIRST sort the N observations in ascending order! Position of Q₁ = ((N + 1)/4)-th item; Position of Q₃ = (3(N + 1)/4)-th item. A Box-and-Whisker plot displays 5 numbers: Minimum, Q₁ (left edge of box), Median (line inside box), Q₃ (right edge of box), and Maximum.",
                "rule_note": "NEVER compute quartiles before sorting the data from smallest to largest!",
                "nepali_term": "तल्लो चतुर्थांश (Q₁), माथिल्लो चतुर्थांश (Q₃), बक्स प्लट (Box Plot)",
            },
            {
                "heading": "2. Standard Deviation (स्तरीय भिन्नता, σ)",
                "body": "Standard deviation measures average spread around the mean: σ = √(Σ(x - x̄)² / N). Because every deviation (x - x̄) is SQUARED, each term (x - x̄)² ≥ 0, their average is ≥ 0, and the principal square root is ALWAYS ≥ 0. Therefore, Standard Deviation can NEVER be negative (it equals 0 only if all data values are identical).",
                "rule_note": "CDC Exam Favourite (Model Q12.c): Always justify why SD ≥ 0 using squared deviations and principal square root!",
                "nepali_term": "स्तरीय भिन्नता (Standard Deviation), चतुर्थांश विचलन (Quartile Deviation)",
            },
        ],
        "definitions": [
            {"term_en": "Quartile Deviation", "term_np": "चतुर्थांश विचलन", "definition": "Half the interquartile range between Q₃ and Q₁.", "latex": "\\text{QD} = \\frac{Q_3 - Q_1}{2}"},
            {"term_en": "Standard Deviation", "term_np": "स्तरीय भिन्नता", "definition": "Square root of the mean of squared deviations from the arithmetic mean.", "latex": "\\sigma = \\sqrt{\\frac{\\sum (x - \\bar{x})^2}{N}}"},
        ],
        "formulas": [
            {"name": "Lower & Upper Quartile Positions (Individual Data)", "latex": "Q_1 = \\left(\\frac{N+1}{4}\\right)^{\\text{th}}\\text{ item},\\quad Q_3 = \\left(\\frac{3(N+1)}{4}\\right)^{\\text{th}}\\text{ item}", "when_to_use": "Finding Q1 and Q3 after sorting N values."},
            {"name": "Mean Deviation from Mean", "latex": "\\text{MD} = \\frac{\\sum |x - \\bar{x}|}{N}", "when_to_use": "Measuring average absolute spread around mean."},
            {"name": "Standard Deviation", "latex": "\\sigma = \\sqrt{\\frac{\\sum (x - \\bar{x})^2}{N}} = \\sqrt{\\frac{\\sum x^2}{N} - \\left(\\frac{\\sum x}{N}\\right)^2}", "when_to_use": "Computing standard deviation of individual series."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q12 & Q15): Finding Q₃ and Standard Deviation",
                "problem": "(a) Find Q₃ for coffee shop daily customers: 15, 22, 18, 25, 20, 16, 23. (b) Find the standard deviation of {1, 4, 7, 10, 13}.",
                "steps": [
                    {"action": "Sort data in ascending order", "expression": "15, 16, 18, 20, 22, 23, 25 \\quad (N = 7)", "why": "Quartiles require ordered data.", "rule": "Ascending Sort"},
                    {"action": "Locate Q₃ position", "expression": "\\text{Pos}(Q_3) = \\frac{3(7+1)}{4} = 6^{\\text{th}}\\text{ item} = 23", "why": "The 6th sorted number is 23.", "rule": "Upper Quartile Formula"},
                    {"action": "Compute Mean of {1, 4, 7, 10, 13}", "expression": "\\bar{x} = \\frac{1+4+7+10+13}{5} = \\frac{35}{5} = 7", "why": "Needed to find deviations (x - x̄).", "rule": "Arithmetic Mean"},
                    {"action": "Compute Σ(x - x̄)² and Standard Deviation", "expression": "\\sum (x-7)^2 = (-6)^2+(-3)^2+0^2+3^2+6^2 = 90 \\implies \\sigma = \\sqrt{\\frac{90}{5}} = \\sqrt{18} = 3\\sqrt{2}", "why": "Divide sum of squared deviations by N = 5, then take square root.", "rule": "Standard Deviation Formula"},
                ],
                "verification": "3√2 ≈ 4.2426 ≥ 0. Symmetric data around 7 confirms mean = 7.",
                "final_answer": "3*sqrt(2)",
            },
        ],
        "visual_config": {
            "type": "box_plot",
            "title": "Box-and-Whisker Plot: Coffee Shop Daily Customers (15, 16, 18, 20, 22, 23, 25)",
            "min": 15,
            "q1": 16,
            "median": 20,
            "q3": 23,
            "max": 25,
        },
        "common_mistakes": [
            {"mistake": "Forgetting to sort data before finding Q₁ or Q₃", "why_wrong": "Picking the 6th unsorted item (16) gives a completely wrong quartile.", "correction": "Step 1 of every quartile problem is ALWAYS sorting smallest to largest."},
            {"mistake": "Forgetting to take the square root at the end of Standard Deviation", "why_wrong": "Without the square root, you calculated Variance (σ²), not Standard Deviation (σ).", "correction": "Always take √ at the final step."},
        ],
        "practice_questions": [
            {"prompt": "Find the upper quartile Q₃ of: 15, 22, 18, 25, 20, 16, 23.", "answer": "23"},
            {"prompt": "Find the range of: 8, 14, 5, 21, 11.", "answer": "16"},
        ],
        "revision_summary": [
            "Always sort data before finding Q₁, Median, Q₃.",
            "Box plot edges = Min, Q₁, Median, Q₃, Max.",
            "Standard deviation σ ≥ 0 always (never negative).",
        ],
        "nepali_glossary": [
            {"en": "Lower / Upper Quartile", "np": "तल्लो / माथिल्लो चतुर्थांश", "pronunciation": "Tallo / Mathillo Chaturthansha"},
            {"en": "Standard Deviation", "np": "स्तरीय भिन्नता", "pronunciation": "Stariya Bhinnata"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== LESSON 6.1: LIMIT AND CONTINUITY ====================
    {
        "id": "les-6-1-1",
        "chapter_id": "ch-6-1",
        "order_index": 1,
        "subtopic_name": "Limit of Sequences, Function Limits from Graphs, LHL/RHL & Continuity",
        "title_en": "Limit and Continuity: Approaching Values Visually and Algebraically",
        "title_np": "सीमान्तमान र निरन्तरता",
        "introduction": (
            "What happens to 1/(n+1) as n grows huge—10, 100, 1000, a million? It gets arbitrarily close to 0 without ever equaling 0! "
            "That idea—the target value a sequence or function approaches—is called a Limit (सीमान्तमान), the gateway to calculus."
        ),
        "learning_objectives": [
            "Determine the limiting value of sequences like 1/(n+1) as n → ∞.",
            "Explain why division by zero (b = 0 in a/b) is undefined.",
            "Evaluate left-hand limit (x → a⁻) and right-hand limit (x → a⁺) from tables and graphs.",
            "Determine whether lim_{x→a} f(x) exists (LHL = RHL) and whether f(x) is continuous at x = a.",
        ],
        "prerequisites": ["Functions and graphs", "Fractions and substitution"],
        "basics_explanation": [
            {
                "heading": "1. Limit of a Sequence as n → ∞",
                "body": "Consider t_n = 1/(n + 1). As n = 1, 10, 100, 1000, ..., t_n = 0.5, 0.091, 0.0099, 0.000999, ... It shrinks closer and closer to 0. We write lim_{n→∞} 1/(n+1) = 0.",
                "rule_note": "Key Grade 9 rule: for any constant c, lim_{n→∞} c/n = 0.",
                "nepali_term": "अनुक्रम (Sequence), अनन्त (Infinity, ∞), सीमान्तमान (Limit)",
            },
            {
                "heading": "2. Left-Hand Limit, Right-Hand Limit & Existence",
                "body": "To test lim_{x→a} f(x), walk toward x = a from the LEFT (x → a⁻, values like 1.9, 1.99, 1.999) and from the RIGHT (x → a⁺, values like 2.1, 2.01, 2.001). The limit exists ONLY IF Left-Hand Limit (LHL) equals Right-Hand Limit (RHL) and both are finite! If the graph jumps to different heights on left vs. right, the limit does NOT exist.",
                "rule_note": "Note: A limit depends on values NEAR x = a, NOT necessarily f(a) itself! For continuity at x = a, we ALSO need f(a) defined and equal to the limit.",
                "nepali_term": "बायाँ सीमान्तमान (LHL), दायाँ सीमान्तमान (RHL), निरन्तरता (Continuity)",
            },
        ],
        "definitions": [
            {"term_en": "Existence of Limit", "term_np": "सीमान्तमानको अस्तित्व", "definition": "Limit at x = a exists iff LHL equals RHL.", "latex": "\\lim_{x \\to a^-} f(x) = \\lim_{x \\to a^+} f(x) = L"},
            {"term_en": "Continuity at x = a", "term_np": "बिन्दुमा निरन्तरता", "definition": "A graph has no hole, jump, or break at x = a.", "latex": "\\lim_{x \\to a^-} f(x) = \\lim_{x \\to a^+} f(x) = f(a)"},
        ],
        "formulas": [
            {"name": "Sequence Limit to Zero", "latex": "\\lim_{n \\to \\infty} \\frac{1}{n + k} = 0", "when_to_use": "Finding limits of reciprocal sequences."},
            {"name": "Direct Substitution Limit", "latex": "\\lim_{x \\to a} (mx + c) = ma + c", "when_to_use": "Evaluating limits of continuous polynomials/rational expressions with non-zero denominator."},
        ],
        "worked_examples": [
            {
                "title": "Example 1 (CDC 2082 Model Q1.K & Q14.b): Sequence Limit and Rational Limit",
                "problem": "(a) Find lim_{n→∞} 1/(n+1). (b) If b = 4a / (a + 3), find the limiting value of b as a → 1.",
                "steps": [
                    {"action": "Analyze 1/(n+1) for large n", "expression": "n = 100 \\Rightarrow 0.0099,\\; n = 10000 \\Rightarrow 0.00009999 \\implies \\lim_{n\\to\\infty} \\frac{1}{n+1} = 0", "why": "As denominator grows without bound, the fraction approaches 0.", "rule": "Reciprocal Infinity Limit"},
                    {"action": "Check denominator of 4a/(a+3) at a = 1", "expression": "a + 3 = 1 + 3 = 4 \\ne 0", "why": "Denominator is non-zero, so direct substitution is valid!", "rule": "Non-Zero Denominator Check"},
                    {"action": "Evaluate limit by substitution", "expression": "\\lim_{a \\to 1} \\frac{4a}{a + 3} = \\frac{4(1)}{1 + 3} = \\frac{4}{4} = 1", "why": "Simplify numerator and denominator.", "rule": "Direct Substitution"},
                ],
                "verification": "Test a = 0.999: 4(0.999)/3.999 = 0.99925 → 1. Test a = 1.001: 4(1.001)/4.001 = 1.00075 → 1. Verified!",
                "final_answer": "1",
            },
        ],
        "visual_config": {
            "type": "limit_graph",
            "title": "Piecewise Function Graph Showing Jump Discontinuity at x = 2 (LHL = 3, RHL = 5)",
            "jump_x": 2,
            "lhl": 3,
            "rhl": 5,
        },
        "common_mistakes": [
            {"mistake": "Assuming division by 0 equals 0", "why_wrong": "Dividing any integer a by b = 0 is UNDEFINED (no number multiplied by 0 gives a ≠ 0).", "correction": "Always check denominator ≠ 0 before dividing."},
            {"mistake": "Saying a limit exists when LHL ≠ RHL", "why_wrong": "Both sides must approach the EXACT same number.", "correction": "Check both x → a⁻ and x → a⁺ before concluding the limit exists."},
        ],
        "practice_questions": [
            {"prompt": "Find lim_{n→∞} 1/(n + 1).", "answer": "0"},
            {"prompt": "Evaluate lim_{x→3} (2x + 5).", "answer": "11"},
        ],
        "revision_summary": [
            "Division by zero is always undefined.",
            "Limit exists iff LHL = RHL.",
            "Continuous at x = a iff LHL = RHL = f(a).",
        ],
        "nepali_glossary": [
            {"en": "Limit", "np": "सीमान्तमान", "pronunciation": "Seemantaman"},
            {"en": "Continuity", "np": "निरन्तरता", "pronunciation": "Nirantarata"},
            {"en": "Infinity", "np": "अनन्त", "pronunciation": "Ananta"},
        ],
        "official_source": OFFICIAL_CURRICULUM_SOURCE,
        "source_year": "2081/2082 BS",
    },
    # ==================== ENRICHMENT LESSON (CLEARLY SEPARATED) ====================
    {
        "id": "les-enrich-1",
        "chapter_id": "ch-enrich-1",
        "order_index": 1,
        "subtopic_name": "Secant Slopes Approaching a Tangent (Optional Enrichment)",
        "title_en": "Enrichment: How Grade 9 Slope + Limit Invented Calculus",
        "title_np": "संवर्द्धन: झुकाव र सीमान्तमानबाट कलनको परिचय",
        "introduction": (
            "[ENRICHMENT ONLY – NOT ON GRADE 9 EXAMS] Once you know how to compute the slope of a line (Chapter 3.1) and evaluate limits (Chapter 6.1), "
            "you already hold the two keys Newton and Leibniz used to discover calculus!"
        ),
        "learning_objectives": [
            "See how the slope of a secant line (f(x+h) - f(x))/h approaches the tangent slope as h → 0.",
        ],
        "prerequisites": ["Chapter 3.1 Slope Formula", "Chapter 6.1 Limits"],
        "basics_explanation": [
            {
                "heading": "Connecting Two Grade 9 Chapters",
                "body": "For y = x², take two points P(2, 4) and Q(2 + h, (2 + h)²). The slope of line PQ is ((2+h)² - 4)/h = (4h + h²)/h = 4 + h (for h ≠ 0). Now let h → 0: the limiting slope is 4!",
                "rule_note": "Notice why h ≠ 0 matters before canceling h, and why limits let us find the exact slope at a single point!",
                "nepali_term": "स्पर्शरेखा (Tangent Line)",
            },
        ],
        "definitions": [
            {"term_en": "Secant Slope", "term_np": "छेदक झुकाव", "definition": "Average rate of change between two points on a curve.", "latex": "m_{\\text{sec}} = \\frac{f(a+h) - f(a)}{h}"},
        ],
        "formulas": [
            {"name": "Limiting Slope Preview", "latex": "m_{\\text{tan}} = \\lim_{h \\to 0} \\frac{f(a+h) - f(a)}{h}", "when_to_use": "Enrichment bridge to Grade 11/12 calculus."},
        ],
        "worked_examples": [
            {
                "title": "Enrichment Example: Slope of y = x² at x = 2",
                "problem": "Find lim_{h→0} ((2+h)² - 4)/h.",
                "steps": [
                    {"action": "Expand (2 + h)²", "expression": "\\frac{4 + 4h + h^2 - 4}{h} = \\frac{4h + h^2}{h}", "why": "Simplify numerator first.", "rule": "Binomial Square"},
                    {"action": "Factor and cancel h (h ≠ 0)", "expression": "= \\frac{h(4 + h)}{h} = 4 + h", "why": "Safe to cancel h because h approaches 0 without equaling 0.", "rule": "Limit Cancellation"},
                    {"action": "Take limit h → 0", "expression": "\\lim_{h \\to 0}(4 + h) = 4", "why": "Direct substitution works once denominator h is removed.", "rule": "Direct Substitution"},
                ],
                "verification": "At h = 0.001: (2.001² - 4)/0.001 = 4.001 → 4.",
                "final_answer": "4",
            },
        ],
        "visual_config": None,
        "common_mistakes": [
            {"mistake": "Plugging h = 0 before simplifying", "why_wrong": "Gives indeterminate 0/0.", "correction": "Always simplify and cancel h first."},
        ],
        "practice_questions": [
            {"prompt": "Find lim_{h→0} ((3+h)² - 9)/h.", "answer": "6"},
        ],
        "revision_summary": [
            "Enrichment preview only — not tested in Grade 9 Optional Mathematics.",
        ],
        "nepali_glossary": [
            {"en": "Tangent", "np": "स्पर्शरेखा", "pronunciation": "Sparsharekha"},
        ],
        "official_source": "YETI MATH LAB Enrichment Module (Non-CDC)",
        "source_year": "2026",
    },
]
