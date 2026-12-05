import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  BookOpen,
  AlertTriangle,
  Sparkles,
  Check,
  Dumbbell,
  ListChecks,
} from 'lucide-react';
import { api } from '../api/client';
import type { CurriculumUnit, LessonDetail } from '../types';
import { InteractiveGraph } from '../components/InteractiveGraph';
import { MathBlock, MathText } from '../components/MathRenderer';

interface LearnPageProps {
  selectedLessonId: string | null;
  onSelectLesson: (id: string) => void;
  onPracticeChapter: (chapterId: string) => void;
  onProgressUpdated: () => void;
  showNepali?: boolean;
}

export const LearnPage: React.FC<LearnPageProps> = ({
  selectedLessonId,
  onSelectLesson,
  onPracticeChapter,
  onProgressUpdated,
  showNepali = true,
}) => {
  const [units, setUnits] = useState<CurriculumUnit[]>([]);
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [toggling, setToggling] = useState(false);

  // Quick check inline verification state
  const [quickAnswers, setQuickAnswers] = useState<Record<number, string>>({});
  const [quickResults, setQuickResults] = useState<Record<number, { ok: boolean; details: string }>>({});

  useEffect(() => {
    api.getUnits().then((u) => {
      setUnits(u.filter((x) => x.category === 'official_g9' || x.category === 'enrichment'));
      if (!selectedLessonId) {
        const firstG9 = u.find((x) => x.category === 'official_g9');
        const firstLid = firstG9?.chapters?.[0]?.lesson_ids?.[0];
        if (firstLid) onSelectLesson(firstLid);
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedLessonId) return;
    setLoading(true);
    setQuickAnswers({});
    setQuickResults({});
    api
      .getLesson(selectedLessonId)
      .then((res) => setLesson(res))
      .finally(() => setLoading(false));
  }, [selectedLessonId]);

  const handleToggleComplete = async () => {
    if (!lesson) return;
    setToggling(true);
    try {
      const res = await api.completeLesson(lesson.id, !lesson.completed, 180);
      setLesson({ ...lesson, completed: res.completed });
      onProgressUpdated();
    } finally {
      setToggling(false);
    }
  };

  const checkQuickQuestion = async (idx: number, expected: string) => {
    const ans = (quickAnswers[idx] || '').trim();
    if (!ans) return;
    const v = await api.verifyExpression({ student_expression: ans, expected_expression: expected });
    setQuickResults((prev) => ({ ...prev, [idx]: { ok: v.is_equivalent, details: v.details } }));
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-5" data-testid="learn-page">
      {/* Chapter/Lesson Sidebar */}
      <aside className="lg:col-span-3 yeti-card p-4 space-y-3 h-fit lg:sticky lg:top-6">
        <h2 className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)]">
          Grade 9 Lessons
        </h2>
        <div className="space-y-3 max-h-[75vh] overflow-y-auto pr-1">
          {units.map((u) => (
            <div key={u.id} className="space-y-1">
              <p className="text-[11px] font-bold uppercase text-[var(--accent-primary)]">
                {u.category === 'enrichment' ? 'Enrichment' : `Unit ${u.unit_number}: ${u.title_en}`}
              </p>
              {u.chapters.map((ch) => {
                const lid = ch.lesson_ids?.[0];
                if (!lid) return null;
                const active = selectedLessonId === lid;
                return (
                  <button
                    key={ch.id}
                    type="button"
                    onClick={() => onSelectLesson(lid)}
                    className={`w-full text-left px-2.5 py-2 rounded-lg text-xs transition-colors flex items-center justify-between gap-2 ${
                      active
                        ? 'bg-[var(--accent-soft)] text-[var(--accent-primary)] font-semibold'
                        : 'hover:bg-[var(--bg-subtle)] text-[var(--text-secondary)]'
                    }`}
                  >
                    <span className="truncate">{ch.chapter_code} {ch.title_en}</span>
                    {ch.completed_lessons > 0 && <Check className="w-3.5 h-3.5 text-[var(--status-success)] shrink-0" />}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      </aside>

      {/* Main 11-Section Lesson Reader */}
      <article className="lg:col-span-9 space-y-5">
        {loading || !lesson ? (
          <div className="yeti-card p-8 h-96 animate-pulse bg-[var(--bg-subtle)]" />
        ) : (
          <>
            {/* 1. Header & Introduction */}
            <header className="yeti-card p-6 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <span className="px-2.5 py-1 rounded-md text-xs font-mono font-bold bg-[var(--accent-soft)] text-[var(--accent-primary)]">
                  Chapter {lesson.chapter_code} · {lesson.chapter_title_en}
                </span>
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    id="mark-lesson-complete-btn"
                    disabled={toggling}
                    onClick={handleToggleComplete}
                    className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                      lesson.completed
                        ? 'bg-[var(--status-success)] text-white'
                        : 'yeti-btn-secondary'
                    }`}
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    {lesson.completed ? 'Lesson Completed' : 'Mark Lesson Completed'}
                  </button>
                  <button
                    type="button"
                    onClick={() => onPracticeChapter(lesson.chapter_id)}
                    className="yeti-btn-primary px-3.5 py-1.5 text-xs flex items-center gap-1.5"
                  >
                    <Dumbbell className="w-3.5 h-3.5" /> Practice Chapter
                  </button>
                </div>
              </div>

              <h1 className="text-2xl font-extrabold text-[var(--text-primary)]">{lesson.title_en}</h1>
              {showNepali && lesson.title_np && (
                <p className="text-base font-nepali text-[var(--text-secondary)]">{lesson.title_np}</p>
              )}
              <p className="text-sm text-[var(--text-secondary)] leading-relaxed">{lesson.introduction}</p>
              <p className="text-[11px] text-[var(--text-muted)]">Official Source: {lesson.official_source} ({lesson.source_year})</p>
            </header>

            {/* 2 & 3. Learning Objectives & Prerequisites */}
            <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="yeti-card p-5 space-y-2">
                <h2 className="text-xs font-bold uppercase tracking-wider text-[var(--accent-primary)] flex items-center gap-1.5">
                  <ListChecks className="w-4 h-4" /> Learning Objectives
                </h2>
                <ul className="space-y-1.5 text-sm text-[var(--text-secondary)] list-disc pl-5">
                  {lesson.learning_objectives.map((o, i) => <li key={i}>{o}</li>)}
                </ul>
              </div>
              <div className="yeti-card p-5 space-y-2">
                <h2 className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)] flex items-center gap-1.5">
                  <BookOpen className="w-4 h-4" /> Prerequisite Concepts
                </h2>
                <ul className="space-y-1.5 text-sm text-[var(--text-secondary)] list-disc pl-5">
                  {lesson.prerequisites.map((p, i) => <li key={i}>{p}</li>)}
                </ul>
              </div>
            </section>

            {/* 4. Explanation from Absolute Basics */}
            <section className="yeti-card p-6 space-y-4">
              <h2 className="text-base font-bold text-[var(--text-primary)]">Concept Explanation (From First Principles)</h2>
              <div className="space-y-4">
                {lesson.basics_explanation.map((blk, i) => (
                  <div key={i} className="rounded-xl bg-[var(--bg-subtle)]/60 border border-[var(--border-subtle)] p-4 space-y-2">
                    <h3 className="text-sm font-bold text-[var(--text-primary)]">{blk.heading}</h3>
                    <p className="text-sm text-[var(--text-secondary)] leading-relaxed">{blk.body}</p>
                    {blk.rule_note && (
                      <div className="rounded-lg bg-[var(--accent-soft)] text-[var(--accent-primary)] px-3 py-2 text-xs font-medium">
                        <strong>Key Rule & Method:</strong> {blk.rule_note}
                      </div>
                    )}
                    {showNepali && blk.nepali_term && (
                      <p className="text-xs font-nepali text-[var(--text-muted)]">
                        नेपाली शब्दावली: {blk.nepali_term}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </section>

            {/* 5 & 6. Mathematical Definitions & Important Formulas */}
            <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="yeti-card p-5 space-y-3">
                <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">Mathematical Definitions</h2>
                {lesson.definitions.map((d, i) => (
                  <div key={i} className="rounded-lg border border-[var(--border-subtle)] p-3 space-y-1.5">
                    <div className="text-sm font-bold">
                      {d.term_en} {showNepali && d.term_np && <span className="font-nepali text-xs font-normal text-[var(--text-muted)]">({d.term_np})</span>}
                    </div>
                    <p className="text-xs text-[var(--text-secondary)]">{d.definition}</p>
                    <div className="pt-1 overflow-x-auto"><MathBlock latex={d.latex} /></div>
                  </div>
                ))}
              </div>

              <div className="yeti-card p-5 space-y-3">
                <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">Important Formulas</h2>
                {lesson.formulas.map((f, i) => (
                  <div key={i} className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-subtle)]/40 p-3 space-y-1">
                    <div className="text-xs font-bold text-[var(--accent-primary)]">{f.name}</div>
                    <div className="py-1 overflow-x-auto"><MathBlock latex={f.latex} /></div>
                    <p className="text-[11px] text-[var(--text-muted)]">When to use: {f.when_to_use}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* 8. Visual Diagram / Graph (when useful) */}
            {lesson.visual_config && (
              <section className="space-y-2">
                <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">Visual & Graphical Understanding</h2>
                <InteractiveGraph config={lesson.visual_config} />
              </section>
            )}

            {/* 7. Step-by-Step Worked Examples (zero skipped steps) */}
            <section className="yeti-card p-6 space-y-4">
              <h2 className="text-base font-bold text-[var(--text-primary)]">Step-by-Step Worked Examples (Zero Skipped Steps)</h2>
              {lesson.worked_examples.map((ex, i) => (
                <div key={i} className="rounded-xl border border-[var(--border-subtle)] p-4 space-y-3 bg-[var(--bg-surface)]">
                  <div>
                    <h3 className="text-sm font-bold text-[var(--accent-primary)]">{ex.title}</h3>
                    <p className="text-sm font-medium mt-1"><MathText text={ex.problem} /></p>
                  </div>
                  <div className="space-y-2">
                    {ex.steps.map((st, idx) => (
                      <div key={idx} className="rounded-lg bg-[var(--bg-subtle)]/60 p-3 grid grid-cols-1 md:grid-cols-12 gap-2 items-center">
                        <div className="md:col-span-3">
                          <span className="text-[11px] font-mono font-bold text-[var(--accent-primary)]">Step {idx + 1}</span>
                          <p className="text-xs font-semibold">{st.action}</p>
                          <p className="text-[10px] text-[var(--text-muted)]">Rule: {st.rule}</p>
                        </div>
                        <div className="md:col-span-5 overflow-x-auto bg-[var(--bg-surface)] rounded px-2.5 py-1.5 border border-[var(--border-subtle)]">
                          <MathBlock latex={st.expression} />
                        </div>
                        <div className="md:col-span-4 text-xs text-[var(--text-secondary)]">{st.why}</div>
                      </div>
                    ))}
                  </div>
                  <div className="rounded-lg bg-[var(--status-success-bg)] text-[var(--status-success)] px-3 py-2 text-xs">
                    <strong>How to Verify:</strong> {ex.verification} · <strong>Answer:</strong> <code className="font-mono">{ex.final_answer}</code>
                  </div>
                </div>
              ))}
            </section>

            {/* 9. Common Mistakes */}
            <section className="yeti-card p-5 space-y-3">
              <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--accent-warm)] flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4" /> Common Mistakes to Avoid
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {lesson.common_mistakes.map((m, i) => (
                  <div key={i} className="rounded-lg border border-[var(--accent-warm)]/40 bg-[var(--accent-warm-soft)] p-3 text-xs space-y-1">
                    <p className="font-bold text-[var(--status-error)]">Mistake: {m.mistake}</p>
                    <p className="text-[var(--text-secondary)]"><strong>Why wrong:</strong> {m.why_wrong}</p>
                    <p className="text-[var(--status-success)] font-medium"><strong>Fix:</strong> {m.correction}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* 10. Quick SymPy-Verified Practice Check */}
            <section className="yeti-card p-5 space-y-3">
              <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)] flex items-center gap-1.5">
                <Sparkles className="w-4 h-4 text-[var(--accent-primary)]" /> Quick SymPy Check
              </h2>
              <div className="space-y-3">
                {lesson.practice_questions.map((pq, idx) => (
                  <div key={idx} className="rounded-lg border border-[var(--border-subtle)] p-3 space-y-2">
                    <p className="text-sm font-medium">{idx + 1}. <MathText text={pq.prompt} /></p>
                    <div className="flex flex-wrap gap-2">
                      <input
                        type="text"
                        value={quickAnswers[idx] || ''}
                        onChange={(e) => setQuickAnswers({ ...quickAnswers, [idx]: e.target.value })}
                        placeholder="Type your answer..."
                        className="yeti-input flex-1 min-w-[180px] font-mono text-sm"
                      />
                      <button
                        type="button"
                        onClick={() => checkQuickQuestion(idx, pq.answer)}
                        className="yeti-btn-primary px-3.5 py-1.5 text-xs"
                      >
                        Verify
                      </button>
                    </div>
                    {quickResults[idx] && (
                      <p className={`text-xs font-medium ${quickResults[idx].ok ? 'text-[var(--status-success)]' : 'text-[var(--status-error)]'}`}>
                        {quickResults[idx].ok ? 'Correct! ' : 'Not quite: '} {quickResults[idx].details}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </section>

            {/* 11. Revision Summary & Bilingual Glossary */}
            <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="yeti-card p-5 space-y-2">
                <h2 className="text-xs font-bold uppercase tracking-wider text-[var(--accent-primary)]">Short Revision Summary</h2>
                <ul className="space-y-1.5 text-sm text-[var(--text-secondary)] list-disc pl-5">
                  {lesson.revision_summary.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
              {showNepali && lesson.nepali_glossary.length > 0 && (
                <div className="yeti-card p-5 space-y-2">
                  <h2 className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)]">English – Nepali Math Glossary</h2>
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    {lesson.nepali_glossary.map((g, i) => (
                      <div key={i} className="rounded bg-[var(--bg-subtle)] px-2.5 py-1.5">
                        <span className="font-semibold">{g.en}</span>
                        <div className="font-nepali text-[var(--accent-primary)]">{g.np} ({g.pronunciation})</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </section>
          </>
        )}
      </article>
    </div>
  );
};
