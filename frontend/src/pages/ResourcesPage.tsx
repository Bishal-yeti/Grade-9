import React, { useState } from 'react';
import { ExternalLink, Calculator } from 'lucide-react';
import { api } from '../api/client';
import { MathBlock } from '../components/MathRenderer';

const FORMULA_COMPENDIUM = [
  {
    unit: 'Unit 1: Algebra',
    formulas: [
      { name: 'Equal Ordered Pairs', latex: '(a, b) = (c, d) \\iff a = c,\\; b = d' },
      { name: 'Cartesian Product Size', latex: 'n(A \\times B) = n(A) \\cdot n(B)' },
      { name: 'Polynomial Remainder', latex: 'f(x) \\div (x - a) \\implies R = f(a)' },
      { name: 'Fractional Index ↔ Surd', latex: 'x^{m/n} = \\sqrt[n]{x^m}' },
      { name: 'Binomial Rationalisation', latex: '\\frac{1}{a - \\sqrt{b}} = \\frac{a + \\sqrt{b}}{a^2 - b}' },
    ],
  },
  {
    unit: 'Unit 2: Trigonometry',
    formulas: [
      { name: 'Angle System Conversion', latex: '\\frac{D}{90} = \\frac{G}{100} = \\frac{2R}{\\pi}' },
      { name: 'Circular Arc Length', latex: 'l = r\\theta \\quad (\\theta \\text{ in radians})' },
      { name: 'Pythagorean Identities', latex: '\\sin^2\\theta + \\cos^2\\theta = 1,\\; \\sec^2\\theta - \\tan^2\\theta = 1,\\; \\csc^2\\theta - \\cot^2\\theta = 1' },
      { name: 'Allied Angles (Key)', latex: '\\sin(90^\\circ+\\theta)=\\cos\\theta,\\; \\cos(90^\\circ+\\theta)=-\\sin\\theta,\\; \\cos(360^\\circ-\\theta)=\\cos\\theta' },
    ],
  },
  {
    unit: 'Unit 3: Geometry',
    formulas: [
      { name: 'Distance Formula', latex: 'd = \\sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}' },
      { name: 'Internal Section Formula', latex: 'P = \\left(\\frac{m_1x_2+m_2x_1}{m_1+m_2},\\; \\frac{m_1y_2+m_2y_1}{m_1+m_2}\\right)' },
      { name: 'Straight Line Forms', latex: 'y = mx + c,\\quad \\frac{x}{a} + \\frac{y}{b} = 1,\\quad x\\cos\\alpha + y\\sin\\alpha = p' },
      { name: 'Origin Rotations', latex: '+90^\\circ: (-y, x),\\; -90^\\circ: (y, -x),\\; 180^\\circ: (-x, -y)' },
    ],
  },
  {
    unit: 'Units 4–6: Vector, Statistics & Limit',
    formulas: [
      { name: 'Vector Magnitude & Unit Vector', latex: '|\\vec{v}| = \\sqrt{a^2 + b^2},\\quad \\hat{v} = \\frac{\\vec{v}}{|\\vec{v}|}' },
      { name: 'Quartiles & QD', latex: 'Q_1 = \\left(\\frac{N+1}{4}\\right)^{\\text{th}},\\; Q_3 = \\left(\\frac{3(N+1)}{4}\\right)^{\\text{th}},\\; \\text{QD} = \\frac{Q_3 - Q_1}{2}' },
      { name: 'Standard Deviation', latex: '\\sigma = \\sqrt{\\frac{\\sum (x - \\bar{x})^2}{N}} \\ge 0' },
      { name: 'Continuity at x = a', latex: '\\lim_{x \\to a^-} f(x) = \\lim_{x \\to a^+} f(x) = f(a)' },
    ],
  },
];

export const ResourcesPage: React.FC = () => {
  const [expr1, setExpr1] = useState('(x + 2)(x + 3)');
  const [expr2, setExpr2] = useState('x^2 + 5x + 6');
  const [checkRes, setCheckRes] = useState<any>(null);

  const runEquivCheck = async () => {
    const res = await api.verifyExpression({ student_expression: expr1, expected_expression: expr2 });
    setCheckRes(res);
  };

  return (
    <div className="space-y-6" data-testid="resources-page">
      <header>
        <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
          Reference Handbook & Symbolic Lab
        </p>
        <h1 className="text-2xl font-extrabold tracking-tight">Formula Compendium & Official CDC Resources</h1>
      </header>

      {/* Interactive SymPy Equivalence Lab */}
      <section className="yeti-card p-5 space-y-3">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--accent-primary)] flex items-center gap-1.5">
          <Calculator className="w-4 h-4" /> SymPy Equivalence Sandbox
        </h2>
        <p className="text-xs text-[var(--text-secondary)]">
          Test whether two mathematical expressions are algebraically or trigonometrically equivalent using our deterministic SymPy engine.
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <input value={expr1} onChange={(e) => setExpr1(e.target.value)} className="yeti-input font-mono text-sm" placeholder="Expression 1" />
          <input value={expr2} onChange={(e) => setExpr2(e.target.value)} className="yeti-input font-mono text-sm" placeholder="Expression 2" />
        </div>
        <button type="button" onClick={runEquivCheck} className="yeti-btn-primary px-4 py-2 text-xs">
          Check Equivalence via SymPy
        </button>
        {checkRes && (
          <div className={`rounded-lg p-3 text-xs font-medium ${checkRes.is_equivalent ? 'bg-[var(--status-success-bg)] text-[var(--status-success)]' : 'bg-[var(--status-error-bg)] text-[var(--status-error)]'}`}>
            {checkRes.is_equivalent ? 'Equivalent! ' : 'Not Equivalent. '} {checkRes.details}
          </div>
        )}
      </section>

      {/* Formula Compendium */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {FORMULA_COMPENDIUM.map((grp) => (
          <div key={grp.unit} className="yeti-card p-5 space-y-3">
            <h2 className="text-base font-bold text-[var(--accent-primary)]">{grp.unit}</h2>
            {grp.formulas.map((f) => (
              <div key={f.name} className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-subtle)]/40 p-3">
                <p className="text-xs font-semibold text-[var(--text-secondary)] mb-1">{f.name}</p>
                <div className="overflow-x-auto"><MathBlock latex={f.latex} /></div>
              </div>
            ))}
          </div>
        ))}
      </section>

      {/* Official CDC Links */}
      <section className="yeti-card p-5 space-y-2.5">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
          Official Government of Nepal CDC Portals
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
          {[
            { name: 'CDC Main Portal', url: 'https://moecdc.gov.np/' },
            { name: 'Optional Mathematics Grade 9 Textbook (2082)', url: 'https://moecdc.gov.np/content/570/optional-/' },
            { name: 'CDC E-Library Catalog', url: 'https://lib.moecdc.gov.np/' },
            { name: 'Specification Grid & Sample Questions (2082/04/16)', url: 'https://moecdc.gov.np/content/10/specification-schedule-and-sample-questions--class-9/' },
          ].map((link) => (
            <a
              key={link.url}
              href={link.url}
              target="_blank"
              rel="noreferrer"
              className="rounded-lg border border-[var(--border-subtle)] p-3 flex items-center justify-between hover:border-[var(--accent-primary)] transition-colors"
            >
              <span className="font-semibold">{link.name}</span>
              <ExternalLink className="w-3.5 h-3.5 text-[var(--accent-primary)]" />
            </a>
          ))}
        </div>
      </section>
    </div>
  );
};
