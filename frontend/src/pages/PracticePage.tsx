import React, { useEffect, useRef, useState } from 'react';
import {
  Play,
  Lightbulb,
  CheckCircle2,
  XCircle,
  PenTool,
  Timer,
  ArrowRight,
  Layers,
} from 'lucide-react';
import { api } from '../api/client';
import type { CurriculumUnit, Question } from '../types';
import { MathText } from '../components/MathRenderer';

interface PracticePageProps {
  initialChapterId?: string | null;
  initialMode?: string | null;
  onOpenQuestionInWorkspace: (questionId: string) => void;
  onProgressUpdated: () => void;
}

const PRACTICE_MODES = [
  { id: 'guided', name: '1. Guided Practice', desc: 'One question at a time with progressive hints before revealing the solution.' },
  { id: 'independent', name: '2. Independent Practice', desc: 'Solve completely on your own and check only when requested.' },
  { id: 'step_by_step', name: '3. Step-by-Step Practice', desc: 'Enter and validate one mathematical step at a time before moving forward.' },
  { id: 'weakness', name: '4. Weakness Practice', desc: 'Auto-generates targeted problems from your Mistake Notebook weaknesses.' },
  { id: 'revision', name: '5. Revision Mode', desc: 'Generates review exercises from chapters you have already studied.' },
  { id: 'timed', name: '6. Timed Practice', desc: 'Live countdown timer tracking speed and accuracy under exam pressure.' },
];

export const PracticePage: React.FC<PracticePageProps> = ({
  initialChapterId = null,
  initialMode = null,
  onOpenQuestionInWorkspace,
  onProgressUpdated,
}) => {
  const [units, setUnits] = useState<CurriculumUnit[]>([]);
  const [mode, setMode] = useState(initialMode || 'guided');
  const [chapterId, setChapterId] = useState<string>(initialChapterId || '');
  const [difficulty, setDifficulty] = useState<string>('');
  const [count, setCount] = useState(4);
  const [qType, setQType] = useState('mixed');

  const [sessionId, setSessionId] = useState<string | null>(null);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answer, setAnswer] = useState('');
  const [revealedHints, setRevealedHints] = useState(0);
  const [feedback, setFeedback] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState(false);

  // Step-by-Step mode state
  const [stepHistory, setStepHistory] = useState<Array<{ expr: string; valid: boolean; msg: string }>>([]);
  const [currentStepInput, setCurrentStepInput] = useState('');

  // Timer state
  const [secondsLeft, setSecondsLeft] = useState<number | null>(null);
  const qStartRef = useRef(Date.now());

  useEffect(() => {
    api.getUnits('official_g9').then(setUnits);
  }, []);

  useEffect(() => {
    if (initialChapterId) setChapterId(initialChapterId);
    if (initialMode) setMode(initialMode);
  }, [initialChapterId, initialMode]);

  useEffect(() => {
    if (secondsLeft === null || secondsLeft <= 0 || !sessionId) return;
    const id = setInterval(() => {
      setSecondsLeft((s) => (s !== null && s > 0 ? s - 1 : 0));
    }, 1000);
    return () => clearInterval(id);
  }, [secondsLeft, sessionId]);

  const allChapters = units.flatMap((u) => u.chapters);
  const activeQ = questions[currentIdx] || null;

  const startSession = async () => {
    setLoading(true);
    setFeedback(null);
    setStepHistory([]);
    setCurrentStepInput('');
    setAnswer('');
    setRevealedHints(0);
    try {
      const res = await api.startPractice({
        mode,
        chapter_id: chapterId || null,
        difficulty: difficulty ? Number(difficulty) : null,
        count,
        question_type: qType,
      });
      setSessionId(res.session_id);
      setQuestions(res.questions);
      setCurrentIdx(0);
      setSecondsLeft(res.time_limit_seconds);
      qStartRef.current = Date.now();
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!sessionId || !activeQ) return;
    const elapsed = Math.max(3, Math.round((Date.now() - qStartRef.current) / 1000));
    const typedStepsPayload = stepHistory.map((s, idx) => ({
      id: `ps-${idx}`,
      order: idx + 1,
      expression: s.expr,
      equation_latex: s.expr,
      explanation: '',
    }));
    const res = await api.submitPractice(sessionId, {
      question_id: activeQ.id,
      student_answer: answer,
      typed_steps: typedStepsPayload,
      time_taken_seconds: elapsed,
    });
    setFeedback(res);
    onProgressUpdated();
  };

  const handleCheckStep = async () => {
    if (!activeQ || !currentStepInput.trim()) return;
    const prevExpr = stepHistory.length > 0 ? stepHistory[stepHistory.length - 1].expr : undefined;
    const res = await api.verifyStep({
      question_id: activeQ.id,
      step_index: stepHistory.length,
      previous_expression: prevExpr,
      current_expression: currentStepInput.trim(),
    });
    setStepHistory((prev) => [...prev, { expr: currentStepInput.trim(), valid: res.is_valid, msg: res.feedback }]);
    if (res.reached_final) {
      setAnswer(currentStepInput.trim());
    }
    setCurrentStepInput('');
  };

  const goNextQuestion = () => {
    if (currentIdx < questions.length - 1) {
      setCurrentIdx((i) => i + 1);
      setAnswer('');
      setFeedback(null);
      setRevealedHints(0);
      setStepHistory([]);
      setCurrentStepInput('');
      qStartRef.current = Date.now();
    }
  };

  const formatTimer = (secs: number) => `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}`;

  return (
    <div className="space-y-6" data-testid="practice-page">
      <header>
        <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
          SymPy-Verified Question Generation Engine
        </p>
        <h1 className="text-2xl font-extrabold tracking-tight">Practice Modes & Intelligent Generator</h1>
      </header>

      {/* Mode Selector Grid */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {PRACTICE_MODES.map((m) => (
          <button
            key={m.id}
            type="button"
            onClick={() => setMode(m.id)}
            className={`text-left p-4 rounded-xl border transition-colors ${
              mode === m.id
                ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)]'
                : 'border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:border-[var(--border-strong)]'
            }`}
          >
            <div className="text-sm font-bold text-[var(--text-primary)]">{m.name}</div>
            <p className="text-xs text-[var(--text-secondary)] mt-1">{m.desc}</p>
          </button>
        ))}
      </section>

      {/* Generator Filter Bar */}
      <section className="yeti-card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
        <div>
          <label className="block text-xs font-semibold text-[var(--text-secondary)] mb-1">Chapter</label>
          <select
            value={chapterId}
            onChange={(e) => setChapterId(e.target.value)}
            className="yeti-input w-full text-xs"
            aria-label="Select Chapter"
          >
            <option value="">All Grade 9 Chapters</option>
            {allChapters.map((ch) => (
              <option key={ch.id} value={ch.id}>
                {ch.chapter_code} {ch.title_en}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-[var(--text-secondary)] mb-1">Difficulty</label>
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
            className="yeti-input w-full text-xs"
            aria-label="Select Difficulty"
          >
            <option value="">Mixed (1–5)</option>
            <option value="1">1. Beginner</option>
            <option value="2">2. Easy</option>
            <option value="3">3. Intermediate</option>
            <option value="4">4. Advanced</option>
            <option value="5">5. Examination Level</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-[var(--text-secondary)] mb-1">Question Type</label>
          <select value={qType} onChange={(e) => setQType(e.target.value)} className="yeti-input w-full text-xs">
            <option value="mixed">Mixed Exercises</option>
            <option value="mcq">Multiple Choice</option>
            <option value="short_answer">Short Answer</option>
            <option value="long_answer">Long Answer</option>
            <option value="numerical">Numerical</option>
            <option value="proof">Proof-Based</option>
            <option value="graph">Graph-Based</option>
            <option value="application">Application</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-[var(--text-secondary)] mb-1">Number of Questions</label>
          <input
            type="number"
            min={1}
            max={15}
            value={count}
            onChange={(e) => setCount(Math.max(1, Math.min(15, Number(e.target.value) || 4)))}
            className="yeti-input w-full text-xs font-mono"
          />
        </div>

        <button
          type="button"
          id="start-practice-btn"
          disabled={loading}
          onClick={startSession}
          className="yeti-btn-primary py-2.5 px-4 text-xs flex items-center justify-center gap-1.5"
        >
          <Play className="w-3.5 h-3.5" /> {loading ? 'Generating...' : 'Generate & Start'}
        </button>
      </section>

      {/* Active Practice Runner */}
      {activeQ && (
        <section className="yeti-card p-6 space-y-4" data-testid="active-practice-card">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--border-subtle)]">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-1 rounded-md text-xs font-mono font-bold bg-[var(--accent-soft)] text-[var(--accent-primary)]">
                Question {currentIdx + 1} of {questions.length}
              </span>
              <span className="text-xs text-[var(--text-muted)]">
                {activeQ.subtopic} · {activeQ.difficulty_label} · {activeQ.marks} Marks
              </span>
            </div>
            <div className="flex items-center gap-2">
              {secondsLeft !== null && (
                <span className="px-2.5 py-1 rounded-md bg-[var(--accent-warm-soft)] text-[var(--accent-warm)] text-xs font-mono font-bold flex items-center gap-1">
                  <Timer className="w-3.5 h-3.5" /> {formatTimer(secondsLeft)}
                </span>
              )}
              <button
                type="button"
                id="open-in-workspace-btn"
                onClick={() => onOpenQuestionInWorkspace(activeQ.id)}
                className="yeti-btn-secondary px-3 py-1.5 text-xs flex items-center gap-1.5"
              >
                <PenTool className="w-3.5 h-3.5" /> Solve in Full Workspace
              </button>
            </div>
          </div>

          <div className="text-base font-medium leading-relaxed">
            <MathText text={activeQ.prompt_en} />
          </div>
          {activeQ.prompt_np && (
            <div className="text-sm font-nepali text-[var(--text-secondary)]">
              <MathText text={activeQ.prompt_np} />
            </div>
          )}

          {/* Step-by-Step Interactive Mode */}
          {mode === 'step_by_step' && (
            <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)] p-4 space-y-3">
              <p className="text-xs font-bold uppercase tracking-wider text-[var(--accent-primary)] flex items-center gap-1.5">
                <Layers className="w-4 h-4" /> Step-by-Step Evaluation (Check Each Step Before Moving Forward)
              </p>
              {stepHistory.map((st, idx) => (
                <div
                  key={idx}
                  className={`rounded-lg px-3 py-2 text-xs border ${
                    st.valid
                      ? 'border-[var(--status-success)] bg-[var(--status-success-bg)] text-[var(--status-success)]'
                      : 'border-[var(--status-error)] bg-[var(--status-error-bg)] text-[var(--status-error)]'
                  }`}
                >
                  <strong>Step {idx + 1}:</strong> <code className="font-mono">{st.expr}</code> — {st.msg}
                </div>
              ))}
              <div className="flex gap-2">
                <input
                  type="text"
                  value={currentStepInput}
                  onChange={(e) => setCurrentStepInput(e.target.value)}
                  placeholder={`Enter Step ${stepHistory.length + 1} expression...`}
                  className="yeti-input flex-1 font-mono text-sm"
                />
                <button type="button" onClick={handleCheckStep} className="yeti-btn-secondary px-3.5 py-2 text-xs font-semibold">
                  Validate Step
                </button>
              </div>
            </div>
          )}

          {/* MCQ Options or Direct Answer Input */}
          {activeQ.options && activeQ.options.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {activeQ.options.map((opt) => (
                <button
                  key={opt}
                  type="button"
                  onClick={() => setAnswer(opt)}
                  className={`p-3 rounded-lg border text-left text-sm ${
                    answer === opt
                      ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)] font-semibold'
                      : 'border-[var(--border-subtle)] bg-[var(--bg-subtle)]'
                  }`}
                >
                  <MathText text={opt} />
                </button>
              ))}
            </div>
          ) : (
            <div className="flex flex-col sm:flex-row gap-2">
              <input
                type="text"
                data-testid="practice-answer-input"
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Enter your final mathematical answer..."
                className="yeti-input flex-1 font-mono text-sm"
              />
            </div>
          )}

          {/* Progressive Hints (Guided Mode) */}
          {mode === 'guided' && activeQ.hints.length > 0 && (
            <div className="space-y-2">
              {revealedHints < activeQ.hints.length && (
                <button
                  type="button"
                  onClick={() => setRevealedHints((h) => h + 1)}
                  className="text-xs font-semibold text-[var(--accent-primary)] flex items-center gap-1 hover:underline"
                >
                  <Lightbulb className="w-3.5 h-3.5" /> Show Hint {revealedHints + 1} of {activeQ.hints.length}
                </button>
              )}
              {activeQ.hints.slice(0, revealedHints).map((h, i) => (
                <div key={i} className="rounded-lg bg-[var(--status-warn-bg)] text-[var(--status-warn)] px-3 py-2 text-xs">
                  Hint {i + 1}: {h}
                </div>
              ))}
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
            <button
              type="button"
              id="submit-practice-answer-btn"
              disabled={!answer.trim()}
              onClick={handleSubmitAnswer}
              className="yeti-btn-primary px-5 py-2 text-sm disabled:opacity-40"
            >
              Check Answer
            </button>
            {currentIdx < questions.length - 1 && (
              <button type="button" onClick={goNextQuestion} className="yeti-btn-secondary px-4 py-2 text-xs flex items-center gap-1">
                Next Question <ArrowRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          {feedback && (
            <div
              className={`rounded-xl border p-4 space-y-2 text-xs ${
                feedback.is_correct
                  ? 'border-[var(--status-success)] bg-[var(--status-success-bg)]'
                  : 'border-[var(--status-error)] bg-[var(--status-error-bg)]'
              }`}
              data-testid="practice-feedback"
            >
              <div className="flex items-center gap-2 font-bold text-sm">
                {feedback.is_correct ? (
                  <CheckCircle2 className="w-4 h-4 text-[var(--status-success)]" />
                ) : (
                  <XCircle className="w-4 h-4 text-[var(--status-error)]" />
                )}
                {feedback.is_correct ? 'Verified Correct!' : 'Needs Correction (Logged to Mistake Notebook)'}
              </div>
              <p className="text-[var(--text-primary)]">{feedback.inspection?.overall_assessment}</p>
              <p>
                <strong>Verified Answer:</strong> <code className="font-mono">{feedback.correct_answer}</code>
              </p>
              {feedback.verified_solution_steps?.length > 0 && (
                <div className="pt-2 border-t border-[var(--border-subtle)] space-y-1">
                  <p className="font-semibold">Step-by-Step Verified Solution:</p>
                  {feedback.verified_solution_steps.map((s: any) => (
                    <div key={s.step} className="font-mono">
                      {s.step}. {s.expression} <span className="font-sans text-[var(--text-secondary)]">({s.rule})</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>
      )}
    </div>
  );
};
