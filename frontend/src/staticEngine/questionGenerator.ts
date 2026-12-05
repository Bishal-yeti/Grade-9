import type { Question } from '../types';

const DIFF_LABELS: Record<number, string> = {
  1: 'Beginner',
  2: 'Easy',
  3: 'Intermediate',
  4: 'Advanced',
  5: 'Examination Level',
};

const pick = <T,>(arr: T[]): T => arr[Math.floor(Math.random() * arr.length)];
const randInt = (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min;
const uid = () => `gen-${Math.random().toString(36).slice(2, 10)}`;

function makeQ(partial: Omit<Question, 'id' | 'difficulty_label' | 'is_generated' | 'is_verified' | 'official_source'>): Question {
  return {
    id: uid(),
    difficulty_label: DIFF_LABELS[partial.difficulty] || 'Intermediate',
    is_generated: true,
    is_verified: true,
    official_source: 'YETI MATH LAB Deterministic Generator (Aligned to CDC Grade 9 2081/2082)',
    ...partial,
  };
}

const GENERATORS: Record<string, (difficulty: number, qtype: string) => Question> = {
  'ch-1-1': (difficulty, qtype) => {
    const a = randInt(2, 5);
    const b = randInt(-5, 6);
    const xv = randInt(-3, 5);
    const yv = randInt(-4, 6);
    const c = randInt(1, 4);
    const rhs1 = a * xv + b;
    const rhs2 = yv + c;
    return makeQ({
      chapter_id: 'ch-1-1',
      unit_id: 'g9-unit-1',
      subtopic: 'Ordered Pairs & Equality of Ordered Pairs',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'U',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `If the ordered pairs $(${a}x ${b >= 0 ? '+' : '-'} ${Math.abs(b)},\\; y + ${c})$ and $(${rhs1},\\; ${rhs2})$ are equal, find $x$ and $y$. (Format: \`x = ..., y = ...\`)`,
      prompt_np: `यदि क्रमजोडाहरू $(${a}x ${b >= 0 ? '+' : '-'} ${Math.abs(b)},\\; y + ${c})$ र $(${rhs1},\\; ${rhs2})$ बराबर भए $x$ र $y$ को मान निकाल्नुहोस्।`,
      prompt_latex: `(${a}x ${b >= 0 ? '+' : '-'} ${Math.abs(b)}, y + ${c}) = (${rhs1}, ${rhs2})`,
      options: null,
      correct_answer: `x = ${xv}, y = ${yv}`,
      accepted_equivalents: [`(${xv}, ${yv})`],
      verifier_type: 'tuple',
      verified_solution_steps: [
        { step: 1, expression: `${a}*x + (${b}) = ${rhs1}`, rule: 'Equate First Elements', explanation: 'First elements of equal ordered pairs are equal.' },
        { step: 2, expression: `x = ${xv}`, rule: 'Solve Linear Equation', explanation: `Divide by ${a} to get x = ${xv}.` },
        { step: 3, expression: `y + ${c} = ${rhs2} => y = ${yv}`, rule: 'Equate Second Elements', explanation: `Subtract ${c} from ${rhs2}.` },
      ],
      hints: ['Equate the first elements to solve for x.', 'Equate the second elements to solve for y.'],
      relevant_formulas: [{ name: 'Equal Ordered Pairs', latex: '(a, b) = (c, d) \\iff a = c,\\; b = d' }],
      explanation: `Equating components gives x = ${xv} and y = ${yv}.`,
    });
  },
  'ch-1-2': (difficulty, qtype) => {
    const r1 = pick([-4, -3, -2, 1, 2, 3, 4]);
    const r2 = pick([-3, -2, 1, 2, 3, 5]);
    const b = r1 + r2;
    const c = r1 * r2;
    const expanded = `x^2 ${b >= 0 ? '+' : '-'} ${Math.abs(b)}*x ${c >= 0 ? '+' : '-'} ${Math.abs(c)}`;
    const factored = `(x ${r1 >= 0 ? '+' : '-'} ${Math.abs(r1)})(x ${r2 >= 0 ? '+' : '-'} ${Math.abs(r2)})`;
    return makeQ({
      chapter_id: 'ch-1-2',
      unit_id: 'g9-unit-1',
      subtopic: 'Multiplication of Polynomials',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'U',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Expand and simplify the polynomial product: $${factored}$.`,
      prompt_np: `बहुपदीय गुणनफललाई विस्तार गर्नुहोस्: $${factored}$।`,
      prompt_latex: factored,
      options: null,
      correct_answer: expanded,
      accepted_equivalents: [factored],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: factored, rule: 'Given Product', explanation: 'Apply distributive multiplication.' },
        { step: 2, expression: expanded, rule: 'Combine Like Terms', explanation: `Middle coefficient is ${r1} + ${r2} = ${b}; constant is ${r1} × ${r2} = ${c}.` },
      ],
      hints: ['Use (x + a)(x + b) = x² + (a + b)x + ab.'],
      relevant_formulas: [{ name: 'Binomial Product', latex: '(x+a)(x+b)=x^2+(a+b)x+ab' }],
      explanation: `Expanding gives ${expanded}.`,
    });
  },
  'ch-1-3': (difficulty, qtype) => {
    const a11 = randInt(-3, 6), a12 = randInt(-3, 6), a21 = randInt(-3, 6), a22 = randInt(-3, 6);
    const b11 = randInt(-3, 6), b12 = randInt(-3, 6), b21 = randInt(-3, 6), b22 = randInt(-3, 6);
    const ans = `[[${a11 + b11}, ${a12 + b12}], [${a21 + b21}, ${a22 + b22}]]`;
    return makeQ({
      chapter_id: 'ch-1-3',
      unit_id: 'g9-unit-1',
      subtopic: 'Addition and Subtraction of Matrices',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'numerical',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 3,
      prompt_en: `Given $A = \\begin{pmatrix}${a11} & ${a12} \\\\ ${a21} & ${a22}\\end{pmatrix}$ and $B = \\begin{pmatrix}${b11} & ${b12} \\\\ ${b21} & ${b22}\\end{pmatrix}$, find $A + B$. (Format: \`[[a, b], [c, d]]\`)`,
      prompt_np: `म्याट्रिक्स $A$ र $B$ को योगफल $A + B$ पत्ता लगाउनुहोस्।`,
      prompt_latex: 'A + B',
      options: null,
      correct_answer: ans,
      accepted_equivalents: [],
      verifier_type: 'matrix',
      verified_solution_steps: [
        { step: 1, expression: `[[${a11}+(${b11}), ${a12}+(${b12})], [${a21}+(${b21}), ${a22}+(${b22})]]`, rule: 'Entry-wise Addition', explanation: 'Add corresponding entries.' },
        { step: 2, expression: ans, rule: 'Simplify', explanation: 'Resulting 2×2 matrix.' },
      ],
      hints: ['Add entries at matching row and column positions.'],
      relevant_formulas: [{ name: 'Matrix Addition', latex: '(A+B)_{ij} = a_{ij} + b_{ij}' }],
      explanation: `A + B = ${ans}.`,
    });
  },
  'ch-1-4': (difficulty, qtype) => {
    const base = pick([2, 3, 5]);
    const k1 = randInt(2, 4), k2 = randInt(2, 4);
    const ans = `${k1 + k2}*sqrt(${base})`;
    return makeQ({
      chapter_id: 'ch-1-4',
      unit_id: 'g9-unit-1',
      subtopic: 'Operations on Surds',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'U',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Simplify completely: $\\sqrt{${k1 * k1 * base}} + \\sqrt{${k2 * k2 * base}}$.`,
      prompt_np: `सरल गर्नुहोस्: $\\sqrt{${k1 * k1 * base}} + \\sqrt{${k2 * k2 * base}}$।`,
      prompt_latex: `\\sqrt{${k1 * k1 * base}} + \\sqrt{${k2 * k2 * base}}`,
      options: null,
      correct_answer: ans,
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `${k1}*sqrt(${base}) + ${k2}*sqrt(${base})`, rule: 'Simplify Pure Surds', explanation: 'Factor out perfect squares.' },
        { step: 2, expression: ans, rule: 'Combine Like Surds', explanation: `Add coefficients (${k1} + ${k2})√${base}.` },
      ],
      hints: [`Simplify each term as a multiple of √${base}.`],
      relevant_formulas: [{ name: 'Surd Product Rule', latex: '\\sqrt{k^2 a} = k\\sqrt{a}' }],
      explanation: `Result is ${k1 + k2}√${base}.`,
    });
  },
  'ch-2-1': (difficulty, qtype) => {
    const pairs: Array<[number, string]> = [[30, 'pi/6'], [45, 'pi/4'], [60, 'pi/3'], [90, 'pi/2'], [120, '2*pi/3'], [150, '5*pi/6']];
    const [deg, rad] = pick(pairs);
    return makeQ({
      chapter_id: 'ch-2-1',
      unit_id: 'g9-unit-2',
      subtopic: 'Conversion Among Degrees, Grades and Radians',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'K',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Convert $${deg}^\\circ$ into exact radians (in terms of \`pi\`).`,
      prompt_np: `$${deg}^\\circ$ लाई रेडियनमा रूपान्तरण गर्नुहोस्।`,
      prompt_latex: `${deg}^\\circ \\to \\text{rad}`,
      options: null,
      correct_answer: rad,
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `${deg} * pi / 180`, rule: 'Degree to Radian', explanation: 'Multiply by π/180.' },
        { step: 2, expression: rad, rule: 'Reduce Fraction', explanation: `Exact value is ${rad}.` },
      ],
      hints: ['Multiply degrees by π/180.'],
      relevant_formulas: [{ name: 'Degree to Radian', latex: 'R = D \\times \\frac{\\pi}{180}' }],
      explanation: `${deg}° = ${rad} radians.`,
    });
  },
  'ch-2-2': (difficulty, qtype) => {
    const [p, b, h] = pick([[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25]]);
    return makeQ({
      chapter_id: 'ch-2-2',
      unit_id: 'g9-unit-2',
      subtopic: 'Finding Remaining Ratios from One Given Ratio',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `In a right-angled triangle, if $\\sin\\theta = \\frac{${p}}{${h}}$ ($\\theta$ acute), find $\\cos\\theta$.`,
      prompt_np: `समकोण त्रिभुजमा $\\sin\\theta = \\frac{${p}}{${h}}$ भए $\\cos\\theta$ पत्ता लगाउनुहोस्।`,
      prompt_latex: `\\sin\\theta = \\frac{${p}}{${h}}`,
      options: null,
      correct_answer: `${b}/${h}`,
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `b = sqrt(${h}^2 - ${p}^2) = ${b}`, rule: 'Pythagoras Theorem', explanation: `Compute base b = ${b}.` },
        { step: 2, expression: `${b}/${h}`, rule: 'Cosine Ratio', explanation: `cos θ = b/h = ${b}/${h}.` },
      ],
      hints: ['Use h² = p² + b² to find b, then cos θ = b/h.'],
      relevant_formulas: [{ name: 'Pythagoras', latex: 'b = \\sqrt{h^2 - p^2}' }],
      explanation: `b = ${b}, so cos θ = ${b}/${h}.`,
    });
  },
  'ch-2-3': (difficulty, qtype) => {
    const [expr, latex, ans, hint] = pick([
      ['(1 - cos(theta)^2) / sin(theta)', '\\frac{1 - \\cos^2\\theta}{\\sin\\theta}', 'sin(theta)', 'Replace 1 - cos²θ with sin²θ.'],
      ['(sec(theta)^2 - 1) / tan(theta)', '\\frac{\\sec^2\\theta - 1}{\\tan\\theta}', 'tan(theta)', 'Replace sec²θ - 1 with tan²θ.'],
      ['sin(theta) * cot(theta)', '\\sin\\theta \\cdot \\cot\\theta', 'cos(theta)', 'Write cot θ = cos θ / sin θ.'],
    ]);
    return makeQ({
      chapter_id: 'ch-2-3',
      unit_id: 'g9-unit-2',
      subtopic: 'Proving Algebraic-Trigonometric Identities',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'proof',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 3,
      prompt_en: `Simplify $${latex}$ into a single trigonometric ratio (write \`theta\` for $\\theta$).`,
      prompt_np: `त्रिकोणमितीय अभिव्यञ्जक $${latex}$ लाई सरल गर्नुहोस्।`,
      prompt_latex: latex,
      options: null,
      correct_answer: ans,
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: expr, rule: 'Given Expression', explanation: 'Start from LHS.' },
        { step: 2, expression: ans, rule: 'Fundamental Identity', explanation: hint },
      ],
      hints: [hint],
      relevant_formulas: [{ name: 'Pythagorean Identity', latex: '\\sin^2\\theta + \\cos^2\\theta = 1' }],
      explanation: hint,
    });
  },
  'ch-2-4': (difficulty, qtype) => {
    const acute = randInt(16, 78);
    const q4 = 360 - acute;
    return makeQ({
      chapter_id: 'ch-2-4',
      unit_id: 'g9-unit-2',
      subtopic: 'Reducing Any Angle to an Acute Angle & Finding Quadrant Angles',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'HA',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Find the fourth-quadrant angle (in degrees) whose cosine equals $\\cos(${acute}^\\circ)$.`,
      prompt_np: `$\\cos(${acute}^\\circ)$ सँग बराबर मान हुने चौथो चतुर्थांशको कोण निकाल्नुहोस्।`,
      prompt_latex: `\\cos\\theta = \\cos(${acute}^\\circ)`,
      options: null,
      correct_answer: String(q4),
      accepted_equivalents: [`${q4}°`],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `360 - ${acute}`, rule: 'Q4 Cosine Rule', explanation: 'cos(360° - θ) = cos θ.' },
        { step: 2, expression: String(q4), rule: 'Subtraction', explanation: `360° - ${acute}° = ${q4}°.` },
      ],
      hints: ['In Quadrant IV, use 360° - θ.'],
      relevant_formulas: [{ name: 'Q4 Allied Angle', latex: '\\cos(360^\\circ - \\theta) = \\cos\\theta' }],
      explanation: `360° - ${acute}° = ${q4}°.`,
    });
  },
  'ch-3-1': (difficulty, qtype) => {
    const [dx, dy, dist] = pick([[3, 4, 5], [6, 8, 10], [5, 12, 13]]);
    const x1 = randInt(-3, 4), y1 = randInt(-3, 4);
    const x2 = x1 + dx, y2 = y1 + dy;
    return makeQ({
      chapter_id: 'ch-3-1',
      unit_id: 'g9-unit-3',
      subtopic: 'Distance Formula Between Two Points',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'numerical',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Find the distance between $A(${x1}, ${y1})$ and $B(${x2}, ${y2})$.`,
      prompt_np: `बिन्दुहरू $A(${x1}, ${y1})$ र $B(${x2}, ${y2})$ बीचको दूरी पत्ता लगाउनुहोस्।`,
      prompt_latex: `A(${x1}, ${y1}), B(${x2}, ${y2})`,
      options: null,
      correct_answer: String(dist),
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `sqrt((${x2}-(${x1}))^2 + (${y2}-(${y1}))^2)`, rule: 'Distance Formula', explanation: 'Apply √((x₂-x₁)² + (y₂-y₁)²).' },
        { step: 2, expression: String(dist), rule: 'Evaluate Root', explanation: `√(${dx * dx + dy * dy}) = ${dist}.` },
      ],
      hints: ['Use d = √((x₂ - x₁)² + (y₂ - y₁)²).'],
      relevant_formulas: [{ name: 'Distance Formula', latex: 'd = \\sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}' }],
      explanation: `Distance AB = ${dist} units.`,
    });
  },
  'ch-3-2': (difficulty, qtype) => {
    const px = randInt(-5, 6) || 2, py = randInt(-5, 6) || 3;
    return makeQ({
      chapter_id: 'ch-3-2',
      unit_id: 'g9-unit-3',
      subtopic: 'Rotation (+90° Anticlockwise about Origin)',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Find the image of $P(${px}, ${py})$ under $+90^\\circ$ anticlockwise rotation about the origin. (Format: \`(x, y)\`)`,
      prompt_np: `बिन्दु $P(${px}, ${py})$ लाई उद्गम बिन्दुबाट $+90^\\circ$ घडीको विपरीत दिशामा परिक्रमण गर्दा बन्ने प्रतिबिम्ब पत्ता लगाउनुहोस्।`,
      prompt_latex: `P(${px}, ${py}) \\xrightarrow{+90^\\circ} P'`,
      options: null,
      correct_answer: `(${-py}, ${px})`,
      accepted_equivalents: [],
      verifier_type: 'tuple',
      verified_solution_steps: [
        { step: 1, expression: '(x, y) -> (-y, x)', rule: '+90° Rotation Rule', explanation: 'Swap coordinates and negate the new x-coordinate.' },
        { step: 2, expression: `(${-py}, ${px})`, rule: 'Evaluate', explanation: `Image is (${-py}, ${px}).` },
      ],
      hints: ['Apply (x, y) → (-y, x).'],
      relevant_formulas: [{ name: '+90° Rotation', latex: 'P(x, y) \\to P\'(-y, x)' }],
      explanation: `Image is (${-py}, ${px}).`,
    });
  },
  'ch-4-1': (difficulty, qtype) => {
    const [dx, dy, mag] = pick([[3, 4, 5], [-3, 4, 5], [6, -8, 10], [5, 12, 13]]);
    const ax = randInt(-3, 4), ay = randInt(-3, 4);
    const bx = ax + dx, by = ay + dy;
    return makeQ({
      chapter_id: 'ch-4-1',
      unit_id: 'g9-unit-4',
      subtopic: 'Magnitude and Direction of Vectors',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'numerical',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Find the magnitude $|\\overrightarrow{AB}|$ for $A(${ax}, ${ay})$ and $B(${bx}, ${by})$.`,
      prompt_np: `$A(${ax}, ${ay})$ र $B(${bx}, ${by})$ जोड्ने भेक्टरको परिमाण पत्ता लगाउनुहोस्।`,
      prompt_latex: `|\\overrightarrow{AB}|`,
      options: null,
      correct_answer: String(mag),
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `AB = (${dx}, ${dy})`, rule: 'Terminal − Initial', explanation: 'Subtract A from B.' },
        { step: 2, expression: String(mag), rule: 'Magnitude', explanation: `√(${dx}² + ${dy}²) = ${mag}.` },
      ],
      hints: ['First find AB = B - A, then compute √(x² + y²).'],
      relevant_formulas: [{ name: 'Vector Magnitude', latex: '|\\vec{v}| = \\sqrt{a^2 + b^2}' }],
      explanation: `|AB| = ${mag}.`,
    });
  },
  'ch-5-1': (difficulty, qtype) => {
    const start = randInt(8, 20), step = pick([2, 3, 4]);
    const sorted = Array.from({ length: 7 }, (_, i) => start + i * step);
    const shuffled = [...sorted].sort(() => Math.random() - 0.5);
    const q3 = sorted[5];
    return makeQ({
      chapter_id: 'ch-5-1',
      unit_id: 'g9-unit-5',
      subtopic: 'Quartiles of Individual Data',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'numerical',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 2,
      prompt_en: `Find the upper quartile ($Q_3$) of: \`${shuffled.join(', ')}\`.`,
      prompt_np: `तथ्याङ्क \`${shuffled.join(', ')}\` को माथिल्लो चतुर्थांश ($Q_3$) पत्ता लगाउनुहोस्।`,
      prompt_latex: `Q_3`,
      options: null,
      correct_answer: String(q3),
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: sorted.join(', '), rule: 'Sort Ascending', explanation: 'Order the 7 values smallest to largest.' },
        { step: 2, expression: String(q3), rule: 'Q3 Position = 3(7+1)/4 = 6th item', explanation: `The 6th sorted value is ${q3}.` },
      ],
      hints: ['Sort ascending first, then read the 6th item.'],
      relevant_formulas: [{ name: 'Upper Quartile', latex: 'Q_3 = \\left(\\frac{3(N+1)}{4}\\right)^{\\text{th}}' }],
      explanation: `Sorted: ${sorted.join(', ')}; Q3 = ${q3}.`,
    });
  },
  'ch-6-1': (difficulty, qtype) => {
    const a = pick([2, 3, 4, 5, 6]);
    return makeQ({
      chapter_id: 'ch-6-1',
      unit_id: 'g9-unit-6',
      subtopic: 'Evaluating Limits Algebraically',
      difficulty,
      question_type: qtype !== 'mixed' ? qtype : 'short_answer',
      cognitive_level: 'A',
      exam_group: 'WCA',
      marks: 3,
      prompt_en: `Evaluate $\\lim_{x \\to ${a}} \\frac{x^2 - ${a * a}}{x - ${a}}$.`,
      prompt_np: `सीमान्तमान पत्ता लगाउनुहोस्: $\\lim_{x \\to ${a}} \\frac{x^2 - ${a * a}}{x - ${a}}$।`,
      prompt_latex: `\\lim_{x \\to ${a}} \\frac{x^2 - ${a * a}}{x - ${a}}`,
      options: null,
      correct_answer: String(2 * a),
      accepted_equivalents: [],
      verifier_type: 'sympy_expr',
      verified_solution_steps: [
        { step: 1, expression: `(x - ${a})*(x + ${a}) / (x - ${a})`, rule: 'Factor Numerator', explanation: 'Factor difference of squares to avoid 0/0.' },
        { step: 2, expression: `x + ${a}`, rule: 'Cancel (x - a)', explanation: `Cancel (x - ${a}) since x → ${a} means x ≠ ${a}.` },
        { step: 3, expression: String(2 * a), rule: 'Direct Substitution', explanation: `${a} + ${a} = ${2 * a}.` },
      ],
      hints: [`Factor x² - ${a * a} as (x - ${a})(x + ${a}) first.`],
      relevant_formulas: [{ name: 'Difference of Squares', latex: 'x^2 - a^2 = (x-a)(x+a)' }],
      explanation: `Limit evaluates to ${2 * a}.`,
    });
  },
};

export function generateStaticQuestions(chapterId?: string | null, difficulty?: number | null, count = 5, qtype = 'mixed'): Question[] {
  const keys = chapterId && GENERATORS[chapterId] ? [chapterId] : Object.keys(GENERATORS);
  const out: Question[] = [];
  for (let i = 0; i < count; i++) {
    const ch = keys[i % keys.length];
    const diff = difficulty || randInt(1, 5);
    out.push(GENERATORS[ch](diff, qtype));
  }
  return out;
}
