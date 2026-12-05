import React, { useEffect, useState } from 'react';
import { ClipboardCheck, Timer, Send, CheckCircle2, XCircle, PenTool } from 'lucide-react';
import { api } from '../api/client';
import { MathText } from '../components/MathRenderer';

interface ExaminationPageProps {
  onOpenQuestionInWorkspace: (questionId: string) => void;
  onProgressUpdated: () => void;
}

export const ExaminationPage: React.FC<ExaminationPageProps> = ({
  onOpenQuestionInWorkspace,
  onProgressUpdated,
}) => {
  const [pastExams, setPastExams] = useState<any[]>([]);
  const [activeExam, setActiveExam] = useState<Record<string, any> | null>(null);
  const [responses, setResponses] = useState<Record<string, { answer: string }>>({});
  const [secondsLeft, setSecondsLeft] = useState<number>(180 * 60);
  const [result, setResult] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.listExams().then(setPastExams);
  }, []);

  useEffect(() => {
    if (!activeExam || result || secondsLeft <= 0) return;
    const id = setInterval(() => setSecondsLeft((s) => Math.max(0, s - 1)), 1000);
    return () => clearInterval(id);
  }, [activeExam, result, secondsLeft]);

  const startExam = async () => {
    setLoading(true);
    setResult(null);
    setResponses({});
    try {
      const ex = await api.startExam();
      setActiveExam(ex);
      setSecondsLeft((ex.time_limit_minutes || 180) * 60);
    } finally {
      setLoading(false);
    }
  };

  const submitExam = async () => {
    if (!activeExam) return;
    setLoading(true);
    try {
      const elapsed = (activeExam.time_limit_minutes || 180) * 60 - secondsLeft;
      const graded = await api.submitExam(activeExam.id, {
        responses,
        elapsed_seconds: Math.max(30, elapsed),
      });
      setResult(graded);
      const updated = await api.listExams();
      setPastExams(updated);
      onProgressUpdated();
    } finally {
      setLoading(false);
    }
  };

  const fmtTime = (secs: number) => {
    const h = Math.floor(secs / 3600);
    const m = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  };

  return (
    <div className="space-y-6" data-testid="examination-page">
      <header className="yeti-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
            Official CDC Specification Grid · Decision 2082/04/16 BS
          </p>
          <h1 className="text-2xl font-extrabold tracking-tight mt-0.5">Grade 9 Optional Mathematics Examination</h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            Full Marks: <strong>75</strong> · Time: <strong>3 Hours</strong> · Group A (11 Objective = 11m) · Group B (12 WCA = 40m) · Group C (4 CCA = 24m).
          </p>
        </div>
        {!activeExam || result ? (
          <button
            type="button"
            id="start-cdc-exam-btn"
            disabled={loading}
            onClick={startExam}
            className="yeti-btn-primary px-5 py-2.5 text-sm flex items-center gap-2 shrink-0"
          >
            <ClipboardCheck className="w-4 h-4" /> {loading ? 'Preparing Paper...' : 'Start 75-Mark Exam'}
          </button>
        ) : (
          <div className="flex items-center gap-3 shrink-0">
            <span className="px-3 py-2 rounded-lg bg-[var(--accent-warm-soft)] text-[var(--accent-warm)] font-mono font-bold text-sm flex items-center gap-1.5">
              <Timer className="w-4 h-4" /> {fmtTime(secondsLeft)}
            </span>
            <button
              type="button"
              id="submit-cdc-exam-btn"
              disabled={loading}
              onClick={submitExam}
              className="yeti-btn-primary px-4 py-2 text-sm flex items-center gap-1.5"
            >
              <Send className="w-4 h-4" /> Submit Paper
            </button>
          </div>
        )}
      </header>

      {/* Graded Exam Result */}
      {result && (
        <section className="yeti-card p-6 space-y-4 border-2 border-[var(--accent-primary)]" data-testid="exam-result-card">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-extrabold">Examination Graded (SymPy Verified)</h2>
              <p className="text-xs text-[var(--text-secondary)]">Wrong answers have been automatically added to your Mistake Notebook.</p>
            </div>
            <div className="text-right">
              <div className="text-3xl font-extrabold text-[var(--accent-primary)]">
                {result.marks_obtained} / {result.full_marks}
              </div>
              <div className="text-sm font-semibold">{result.percentage}%</div>
            </div>
          </div>

          <div className="space-y-2 max-h-96 overflow-y-auto">
            {(result.grading_report || []).map((row: any, i: number) => (
              <div
                key={row.question_id}
                className={`rounded-lg border p-3 text-xs flex flex-wrap items-center justify-between gap-2 ${
                  row.is_correct
                    ? 'border-[var(--status-success)] bg-[var(--status-success-bg)]'
                    : 'border-[var(--border-subtle)] bg-[var(--bg-subtle)]'
                }`}
              >
                <div className="flex items-center gap-2">
                  {row.is_correct ? (
                    <CheckCircle2 className="w-4 h-4 text-[var(--status-success)]" />
                  ) : (
                    <XCircle className="w-4 h-4 text-[var(--status-error)]" />
                  )}
                  <span>
                    <strong>Q{i + 1} [Group {row.group}]</strong> {row.subtopic} · Your answer:{' '}
                    <code className="font-mono">{row.student_answer || '(unanswered)'}</code> · Expected:{' '}
                    <code className="font-mono text-[var(--accent-primary)]">{row.correct_answer}</code>
                  </span>
                </div>
                <span className="font-mono font-bold">
                  {row.marks_awarded}/{row.max_marks}m
                </span>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Active Exam Paper */}
      {activeExam && !result && (
        <div className="space-y-6">
          {(activeExam.groups || []).map((grp: any) => (
            <section key={grp.group} className="yeti-card p-5 space-y-4">
              <h2 className="text-base font-extrabold text-[var(--accent-primary)] border-b border-[var(--border-subtle)] pb-2">
                {grp.title}
              </h2>
              <div className="space-y-4">
                {grp.questions.map((q: any, idx: number) => (
                  <div key={q.id} className="rounded-xl border border-[var(--border-subtle)] p-4 space-y-3 bg-[var(--bg-subtle)]/35">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-mono font-bold text-[var(--text-secondary)]">
                        Group {grp.group} · #{idx + 1} · {q.marks} {q.marks === 1 ? 'Mark' : 'Marks'} ({q.cognitive_level})
                      </span>
                      <button
                        type="button"
                        onClick={() => onOpenQuestionInWorkspace(q.id)}
                        className="yeti-btn-secondary px-2.5 py-1 text-[11px] flex items-center gap-1"
                      >
                        <PenTool className="w-3 h-3" /> Rough Work in Workspace
                      </button>
                    </div>
                    <div className="text-sm font-medium"><MathText text={q.prompt_en} /></div>
                    {q.prompt_np && <div className="text-xs font-nepali text-[var(--text-secondary)]"><MathText text={q.prompt_np} /></div>}

                    {q.options && q.options.length > 0 ? (
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                        {q.options.map((opt: string) => (
                          <button
                            key={opt}
                            type="button"
                            onClick={() => setResponses((r) => ({ ...r, [q.id]: { answer: opt } }))}
                            className={`text-left px-3 py-2 rounded-lg border text-xs ${
                              responses[q.id]?.answer === opt
                                ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)] font-semibold'
                                : 'border-[var(--border-subtle)] bg-[var(--bg-surface)]'
                            }`}
                          >
                            <MathText text={opt} />
                          </button>
                        ))}
                      </div>
                    ) : (
                      <input
                        type="text"
                        value={responses[q.id]?.answer || ''}
                        onChange={(e) => setResponses((r) => ({ ...r, [q.id]: { answer: e.target.value } }))}
                        placeholder="Write your final mathematical answer..."
                        className="yeti-input w-full font-mono text-sm"
                      />
                    )}
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}

      {/* Past Exam Scores */}
      <section className="yeti-card p-5 space-y-3">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
          Past Examination History
        </h2>
        {pastExams.length === 0 ? (
          <p className="text-xs text-[var(--text-muted)]">No examinations attempted yet.</p>
        ) : (
          <div className="space-y-2">
            {pastExams.map((ex) => (
              <div key={ex.id} className="rounded-lg border border-[var(--border-subtle)] p-3 flex items-center justify-between text-xs">
                <div>
                  <p className="font-semibold">{ex.title}</p>
                  <p className="text-[var(--text-muted)]">{ex.spec_grid_version} · Status: {ex.status}</p>
                </div>
                <span className="font-mono font-bold text-[var(--accent-primary)]">
                  {ex.marks_obtained !== null ? `${ex.marks_obtained}/${ex.full_marks} (${ex.percentage}%)` : 'In Progress'}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
