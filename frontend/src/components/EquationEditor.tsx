import React, { useState } from 'react';
import { MathBlock } from './MathRenderer';

interface EquationEditorProps {
  initialValue?: string;
  onInsert: (latex: string) => void;
  insertLabel?: string;
}

const TEMPLATE_GROUPS: Array<{
  name: string;
  items: Array<{ label: string; snippet: string; preview?: string }>;
}> = [
  {
    name: 'Basic & Powers',
    items: [
      { label: 'Fraction', snippet: '\\frac{a}{b}', preview: '\\frac{a}{b}' },
      { label: 'Power', snippet: 'x^{2}', preview: 'x^2' },
      { label: 'Subscript', snippet: 'x_{1}', preview: 'x_1' },
      { label: 'Square Root', snippet: '\\sqrt{x}', preview: '\\sqrt{x}' },
      { label: 'Cube Root', snippet: '\\sqrt[3]{x}', preview: '\\sqrt[3]{x}' },
      { label: 'nth Root', snippet: '\\sqrt[n]{x^m}', preview: '\\sqrt[n]{x^m}' },
    ],
  },
  {
    name: 'Trig & Limits',
    items: [
      { label: 'sin θ', snippet: '\\sin\\theta', preview: '\\sin\\theta' },
      { label: 'cos θ', snippet: '\\cos\\theta', preview: '\\cos\\theta' },
      { label: 'tan θ', snippet: '\\tan\\theta', preview: '\\tan\\theta' },
      { label: 'sec θ', snippet: '\\sec\\theta', preview: '\\sec\\theta' },
      { label: 'Limit x→a', snippet: '\\lim_{x \\to a} f(x)', preview: '\\lim_{x\\to a}' },
      { label: 'Limit n→∞', snippet: '\\lim_{n \\to \\infty} \\frac{1}{n+1}', preview: '\\lim_{n\\to\\infty}' },
    ],
  },
  {
    name: 'Matrix & Vector',
    items: [
      { label: '2×2 Matrix', snippet: '\\begin{pmatrix} a & b \\\\ c & d \\end{pmatrix}', preview: '\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}' },
      { label: 'Column Vec', snippet: '\\begin{pmatrix} x \\\\ y \\end{pmatrix}', preview: '\\begin{pmatrix}x\\\\y\\end{pmatrix}' },
      { label: 'Vector AB', snippet: '\\overrightarrow{AB}', preview: '\\overrightarrow{AB}' },
      { label: 'Magnitude', snippet: '|\\vec{v}| = \\sqrt{x^2 + y^2}', preview: '|\\vec{v}|' },
    ],
  },
  {
    name: 'Calc & Symbols',
    items: [
      { label: 'Summation', snippet: '\\sum_{i=1}^{n} x_i', preview: '\\sum' },
      { label: 'Integral', snippet: '\\int_{a}^{b} f(x)\\,dx', preview: '\\int' },
      { label: '≤', snippet: '\\le ', preview: '\\le' },
      { label: '≥', snippet: '\\ge ', preview: '\\ge' },
      { label: '≠', snippet: '\\ne ', preview: '\\ne' },
      { label: '±', snippet: '\\pm ', preview: '\\pm' },
      { label: 'π', snippet: '\\pi', preview: '\\pi' },
      { label: 'θ', snippet: '\\theta', preview: '\\theta' },
      { label: '°', snippet: '^\\circ', preview: '^\\circ' },
      { label: '∞', snippet: '\\infty', preview: '\\infty' },
      { label: '⇒', snippet: '\\implies ', preview: '\\implies' },
      { label: '∴', snippet: '\\therefore ', preview: '\\therefore' },
    ],
  },
];

export const EquationEditor: React.FC<EquationEditorProps> = ({
  initialValue = '',
  onInsert,
  insertLabel = 'Insert Equation',
}) => {
  const [latex, setLatex] = useState(initialValue);
  const [activeGroup, setActiveGroup] = useState(0);

  const appendSnippet = (snippet: string) => {
    setLatex((prev) => (prev ? `${prev} ${snippet}` : snippet));
  };

  return (
    <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)] p-3 space-y-2.5" data-testid="equation-editor">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-xs font-semibold uppercase tracking-wider text-[var(--text-secondary)]">
          LaTeX Equation Editor
        </span>
        <div className="flex flex-wrap gap-1">
          {TEMPLATE_GROUPS.map((g, idx) => (
            <button
              key={g.name}
              type="button"
              onClick={() => setActiveGroup(idx)}
              className={`px-2 py-1 text-xs rounded-md font-medium transition-colors ${
                activeGroup === idx
                  ? 'bg-[var(--accent-primary)] text-white dark:text-[#06211e]'
                  : 'bg-[var(--bg-surface)] text-[var(--text-secondary)] border border-[var(--border-subtle)]'
              }`}
            >
              {g.name}
            </button>
          ))}
        </div>
      </div>

      <div className="flex flex-wrap gap-1.5">
        {TEMPLATE_GROUPS[activeGroup].items.map((item) => (
          <button
            key={item.label}
            type="button"
            title={item.label}
            onClick={() => appendSnippet(item.snippet)}
            className="px-2.5 py-1.5 text-xs rounded-lg bg-[var(--bg-surface)] border border-[var(--border-subtle)] hover:border-[var(--accent-primary)] transition-colors flex items-center gap-1"
          >
            {item.preview ? <MathBlock latex={item.preview} /> : item.label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        <div>
          <label className="block text-[11px] font-medium text-[var(--text-muted)] mb-1">
            LaTeX / Expression Input
          </label>
          <input
            type="text"
            aria-label="Equation LaTeX input"
            value={latex}
            onChange={(e) => setLatex(e.target.value)}
            placeholder="e.g. \frac{1}{1 - \sqrt{3}} or 2x + 3 = 0"
            className="yeti-input w-full font-mono text-sm"
          />
        </div>
        <div>
          <span className="block text-[11px] font-medium text-[var(--text-muted)] mb-1">
            Live Rendered Preview
          </span>
          <div
            className="min-h-[40px] rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1.5 flex items-center overflow-x-auto"
            data-testid="equation-preview"
          >
            {latex.trim() ? (
              <MathBlock latex={latex} />
            ) : (
              <span className="text-xs text-[var(--text-muted)]">Click symbols or type LaTeX to preview</span>
            )}
          </div>
        </div>
      </div>

      <div className="flex items-center justify-end gap-2">
        <button
          type="button"
          onClick={() => setLatex('')}
          className="yeti-btn-secondary px-2.5 py-1 text-xs"
        >
          Clear
        </button>
        <button
          type="button"
          disabled={!latex.trim()}
          onClick={() => {
            if (latex.trim()) {
              onInsert(latex.trim());
              setLatex('');
            }
          }}
          className="yeti-btn-primary px-3 py-1.5 text-xs disabled:opacity-40"
        >
          {insertLabel}
        </button>
      </div>
    </div>
  );
};
