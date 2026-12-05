import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle2, PenTool, Dumbbell } from 'lucide-react';
import { api } from '../api/client';
import type { MistakeNotebookData } from '../types';
import { MathText } from '../components/MathRenderer';

interface MistakeNotebookPageProps {
  onOpenQuestionInWorkspace: (questionId: string) => void;
  onStartWeaknessPractice: (chapterId?: string) => void;
  onProgressUpdated: () => void;
}

const CATEGORIES = [
  'All Categories',
  'Conceptual misunderstanding',
  'Formula selection',
  'Algebraic manipulation',
  'Arithmetic',
  'Sign errors',
  'Calculation errors',
  'Missing steps',
  'Misinterpretation',
];

export const MistakeNotebookPage: React.FC<MistakeNotebookPageProps> = ({
  onOpenQuestionInWorkspace,
  onStartWeaknessPractice,
  onProgressUpdated,
}) => {
  const [data, setData] = useState<MistakeNotebookData | null>(null);
  const [selectedCat, setSelectedCat] = useState('All Categories');
  const [showResolved, setShowResolved] = useState(true);

  const load = () => {
    api
      .getMistakes({
        error_category: selectedCat === 'All Categories' ? undefined : selectedCat,
        include_resolved: showResolved,
      })
      .then(setData);
  };

  useEffect(() => {
    load();
  }, [selectedCat, showResolved]);

  const toggleResolved = async (id: string, resolved: boolean) => {
    await api.toggleMistakeResolved(id, resolved);
    load();
    onProgressUpdated();
  };

  return (
    <div className="space-y-6" data-testid="mistakes-page">
      <header className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-warm)]">
            Automatic Error Tracking & Targeted Revision
          </p>
          <h1 className="text-2xl font-extrabold tracking-tight">Mistake Notebook</h1>
          <p className="text-sm text-[var(--text-secondary)]">
            Every mistake made during Practice, Workspace inspections, or Examinations is categorized automatically.
          </p>
        </div>
        <button
          type="button"
          onClick={() => onStartWeaknessPractice()}
          className="yeti-btn-primary px-4 py-2 text-xs flex items-center gap-1.5 shrink-0"
        >
          <Dumbbell className="w-3.5 h-3.5" /> Start Weakness Revision
        </button>
      </header>

      {/* Recurring Weakness Alerts */}
      {data && data.recurring_alerts.length > 0 && (
        <section className="space-y-2">
          {data.recurring_alerts.map((alert, i) => (
            <div
              key={i}
              className="rounded-xl border border-[var(--accent-warm)] bg-[var(--accent-warm-soft)] p-4 flex flex-wrap items-center justify-between gap-3 text-xs"
            >
              <div className="flex items-start gap-2.5">
                <AlertTriangle className="w-4 h-4 text-[var(--accent-warm)] shrink-0 mt-0.5" />
                <div>
                  <p className="font-bold text-[var(--text-primary)]">
                    Recurring Pattern: {alert.label} ({alert.count} times)
                  </p>
                  <p className="text-[var(--text-secondary)]">{alert.recommendation}</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => onStartWeaknessPractice(alert.chapter_id)}
                className="yeti-btn-secondary px-3 py-1.5 text-xs font-semibold"
              >
                Target This Weakness
              </button>
            </div>
          ))}
        </section>
      )}

      {/* Filter Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-1.5">
          {CATEGORIES.map((c) => (
            <button
              key={c}
              type="button"
              onClick={() => setSelectedCat(c)}
              className={`px-2.5 py-1 rounded-lg text-xs font-medium ${
                selectedCat === c
                  ? 'bg-[var(--accent-primary)] text-white dark:text-[#06211e]'
                  : 'bg-[var(--bg-surface)] border border-[var(--border-subtle)] text-[var(--text-secondary)]'
              }`}
            >
              {c}
            </button>
          ))}
        </div>
        <label className="text-xs flex items-center gap-2 text-[var(--text-secondary)] cursor-pointer">
          <input type="checkbox" checked={showResolved} onChange={(e) => setShowResolved(e.target.checked)} />
          Show resolved mistakes
        </label>
      </div>

      {/* Mistake Entries */}
      {!data ? (
        <div className="h-48 rounded-xl bg-[var(--bg-subtle)] animate-pulse" />
      ) : data.entries.length === 0 ? (
        <div className="yeti-card p-10 text-center space-y-2">
          <CheckCircle2 className="w-9 h-9 mx-auto text-[var(--status-success)]" />
          <h2 className="text-base font-bold">No Mistakes Recorded Here</h2>
          <p className="text-xs text-[var(--text-secondary)]">
            Solve questions in Practice or Mathematics Workspace — any sign errors, formula slips, or calculation mistakes will appear here with side-by-side corrections.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {data.entries.map((entry) => (
            <article key={entry.id} className="yeti-card p-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="px-2 py-0.5 rounded text-xs font-bold bg-[var(--accent-warm-soft)] text-[var(--accent-warm)]">
                    {entry.error_category}
                  </span>
                  <span className="text-xs font-mono text-[var(--text-muted)]">
                    {entry.chapter_title} · Attempts: {entry.previous_attempts}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => onOpenQuestionInWorkspace(entry.question_id)}
                    className="yeti-btn-primary px-3 py-1.5 text-xs flex items-center gap-1"
                  >
                    <PenTool className="w-3.5 h-3.5" /> Retry in Workspace
                  </button>
                  <button
                    type="button"
                    onClick={() => toggleResolved(entry.id, !entry.resolved)}
                    className="yeti-btn-secondary px-3 py-1.5 text-xs"
                  >
                    {entry.resolved ? 'Reopen' : 'Mark Resolved'}
                  </button>
                </div>
              </div>

              <div className="text-sm font-medium"><MathText text={entry.original_question} /></div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                <div className="rounded-lg border border-[var(--status-error)]/40 bg-[var(--status-error-bg)] p-3 space-y-1">
                  <p className="font-bold text-[var(--status-error)]">Your Original Answer & Working</p>
                  <p className="font-mono">Answer: {entry.student_answer}</p>
                  {entry.incorrect_working.map((s, idx) => (
                    <p key={idx} className="font-mono text-[var(--text-secondary)]">
                      Step {idx + 1}: {s.expression}
                    </p>
                  ))}
                  <p className="text-[var(--text-secondary)] pt-1">{entry.explanation}</p>
                </div>

                <div className="rounded-lg border border-[var(--status-success)]/40 bg-[var(--status-success-bg)] p-3 space-y-1">
                  <p className="font-bold text-[var(--status-success)]">Verified Correct Working</p>
                  {entry.correct_working.map((s) => (
                    <p key={s.step} className="font-mono text-[var(--text-primary)]">
                      {s.step}. {s.expression} <span className="font-sans text-[var(--text-secondary)]">({s.rule})</span>
                    </p>
                  ))}
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
};
