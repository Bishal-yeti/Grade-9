import React from 'react';
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Clock,
  Target,
  AlertCircle,
  PenTool,
  ClipboardCheck,
} from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';
import type { DashboardAnalytics, NavSection } from '../types';

interface DashboardPageProps {
  data: DashboardAnalytics | null;
  loading: boolean;
  onNavigate: (section: NavSection) => void;
  onOpenLesson: (lessonId: string) => void;
  onStartWeaknessPractice: (chapterId?: string) => void;
}

export const DashboardPage: React.FC<DashboardPageProps> = ({
  data,
  loading,
  onNavigate,
  onOpenLesson,
  onStartWeaknessPractice,
}) => {
  if (loading || !data) {
    return (
      <div className="space-y-4">
        <div className="h-24 rounded-xl bg-[var(--bg-subtle)] animate-pulse" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-28 rounded-xl bg-[var(--bg-subtle)] animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  const { summary, chapter_mastery, weak_concepts, daily_activity, recent_sessions, recommended_next, continue_lesson } = data;

  return (
    <div className="space-y-6" data-testid="dashboard-page">
      {/* Header Banner */}
      <header className="yeti-card p-6 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
            Nepal CDC Grade 9 Optional Mathematics (2081/2082)
          </p>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-[var(--text-primary)] mt-1">
            YETI MATH LAB Dashboard
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            All progress, mastery, and accuracy metrics below are computed live from your real study activity.
          </p>
        </div>

        <div className="flex flex-wrap gap-2.5">
          {continue_lesson && (
            <button
              type="button"
              id="continue-learning-btn"
              onClick={() => onOpenLesson(continue_lesson.lesson_id)}
              className="yeti-btn-primary px-4 py-2.5 text-sm flex items-center gap-2"
            >
              <BookOpen className="w-4 h-4" /> Continue Learning <ArrowRight className="w-4 h-4" />
            </button>
          )}
          <button
            type="button"
            onClick={() => onNavigate('workspace')}
            className="yeti-btn-secondary px-4 py-2.5 text-sm flex items-center gap-2"
          >
            <PenTool className="w-4 h-4" /> Open Workspace
          </button>
          <button
            type="button"
            onClick={() => onNavigate('examination')}
            className="yeti-btn-secondary px-4 py-2.5 text-sm flex items-center gap-2"
          >
            <ClipboardCheck className="w-4 h-4" /> 75-Mark Exam
          </button>
        </div>
      </header>

      {/* Primary KPI Row (100% real data) */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="yeti-card p-5">
          <div className="flex items-center justify-between text-xs text-[var(--text-muted)] font-semibold uppercase">
            <span>Chapters Completed</span>
            <CheckCircle2 className="w-4 h-4 text-[var(--accent-primary)]" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold">{summary.completed_chapters}</span>
            <span className="text-sm text-[var(--text-muted)]">/ {summary.total_chapters} official chapters</span>
          </div>
          <p className="text-xs text-[var(--text-secondary)] mt-1">
            {summary.pending_chapters} pending · {summary.mastered_chapters} mastered by practice
          </p>
        </div>

        <div className="yeti-card p-5">
          <div className="flex items-center justify-between text-xs text-[var(--text-muted)] font-semibold uppercase">
            <span>Overall Accuracy</span>
            <Target className="w-4 h-4 text-[var(--status-success)]" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold" data-testid="dashboard-accuracy">
              {summary.accuracy_pct}%
            </span>
          </div>
          <p className="text-xs text-[var(--text-secondary)] mt-1">
            {summary.questions_correct} correct out of {summary.questions_attempted} attempted
          </p>
        </div>

        <div className="yeti-card p-5">
          <div className="flex items-center justify-between text-xs text-[var(--text-muted)] font-semibold uppercase">
            <span>Overall Mastery</span>
            <Clock className="w-4 h-4 text-[var(--accent-primary)]" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold">{summary.overall_mastery_pct}%</span>
          </div>
          <p className="text-xs text-[var(--text-secondary)] mt-1">
            Avg solving time: {summary.avg_solving_time_seconds}s / question
          </p>
        </div>

        <div className="yeti-card p-5">
          <div className="flex items-center justify-between text-xs text-[var(--text-muted)] font-semibold uppercase">
            <span>Open Mistakes</span>
            <AlertCircle className="w-4 h-4 text-[var(--accent-warm)]" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold">{summary.open_mistakes}</span>
          </div>
          <p className="text-xs text-[var(--text-secondary)] mt-1">
            {summary.exams_completed} CDC model exams completed
          </p>
        </div>
      </section>

      {/* Recommended Next Step + Weak Concepts */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 yeti-card p-5 space-y-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
            Recommended Next Study Step
          </h2>
          {recommended_next ? (
            <div className="rounded-xl bg-[var(--accent-soft)] border border-[var(--accent-primary)]/30 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <span className="text-xs font-mono font-bold text-[var(--accent-primary)]">
                  {recommended_next.chapter_code} · {recommended_next.chapter_title}
                </span>
                <h3 className="text-base font-bold text-[var(--text-primary)] mt-0.5">
                  {recommended_next.lesson_title}
                </h3>
                <p className="text-xs text-[var(--text-secondary)] mt-1">{recommended_next.reason}</p>
              </div>
              <button
                type="button"
                onClick={() => {
                  if (recommended_next.lesson_id) onOpenLesson(recommended_next.lesson_id);
                  else if (recommended_next.type === 'weakness_practice') onStartWeaknessPractice(recommended_next.chapter_id);
                  else onNavigate('examination');
                }}
                className="yeti-btn-primary px-4 py-2 text-xs shrink-0 flex items-center gap-1.5"
              >
                Start Now <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          ) : (
            <p className="text-sm text-[var(--text-muted)]">Start Chapter 1.1 from the Curriculum tab.</p>
          )}

          {/* Daily Study Activity Chart (14 days) */}
          <div className="pt-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--text-muted)] mb-2">
              Daily Study Activity (Last 14 Days — Questions Practiced)
            </h3>
            <div className="h-44 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={daily_activity}>
                  <XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} fontSize={11} stroke="var(--text-muted)" />
                  <YAxis allowDecimals={false} fontSize={11} stroke="var(--text-muted)" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'var(--bg-surface)',
                      border: '1px solid var(--border-subtle)',
                      borderRadius: 8,
                      fontSize: 12,
                    }}
                  />
                  <Bar dataKey="questions" name="Questions" fill="#0f766e" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Weak Concepts & Recent Sessions */}
        <div className="space-y-4">
          <div className="yeti-card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
                Weak Concepts
              </h2>
              {weak_concepts.length > 0 && (
                <button
                  type="button"
                  onClick={() => onStartWeaknessPractice(weak_concepts[0].chapter_id)}
                  className="text-xs font-semibold text-[var(--accent-warm)] hover:underline"
                >
                  Practice Weakest
                </button>
              )}
            </div>
            {weak_concepts.length === 0 ? (
              <p className="text-xs text-[var(--text-muted)]">
                No weak chapters identified yet. Attempt practice questions so the engine can diagnose weaknesses accurately.
              </p>
            ) : (
              <div className="space-y-2">
                {weak_concepts.slice(0, 4).map((wc) => (
                  <div key={wc.chapter_id} className="rounded-lg bg-[var(--accent-warm-soft)] p-2.5 flex items-center justify-between text-xs">
                    <div>
                      <p className="font-semibold text-[var(--text-primary)]">{wc.chapter_code} {wc.title_en}</p>
                      <p className="text-[var(--text-secondary)]">{wc.attempts} attempts · {wc.open_mistakes} open mistakes</p>
                    </div>
                    <span className="font-mono font-bold text-[var(--accent-warm)]">{wc.accuracy_pct}%</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="yeti-card p-5 space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
              Recent Practice Sessions
            </h2>
            {recent_sessions.length === 0 ? (
              <p className="text-xs text-[var(--text-muted)]">No practice sessions recorded yet.</p>
            ) : (
              <div className="space-y-2">
                {recent_sessions.slice(0, 4).map((s) => (
                  <div key={s.id} className="rounded-lg border border-[var(--border-subtle)] p-2.5 flex items-center justify-between text-xs">
                    <div>
                      <p className="font-semibold capitalize">{s.mode.replace('_', ' ')} Mode</p>
                      <p className="text-[var(--text-muted)]">{s.correct_count}/{s.total_questions} correct</p>
                    </div>
                    <span className="font-mono font-semibold text-[var(--accent-primary)]">
                      {s.score_marks}/{s.max_marks}m
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Grade 9 Chapter Status Overview */}
      <section className="yeti-card p-5 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
            Official Grade 9 Chapters (13 Verified Chapters)
          </h2>
          <button type="button" onClick={() => onNavigate('curriculum')} className="text-xs font-semibold text-[var(--accent-primary)] hover:underline">
            View Full Curriculum →
          </button>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
          {chapter_mastery.map((ch) => (
            <button
              key={ch.chapter_id}
              type="button"
              onClick={() => ch.first_lesson_id && onOpenLesson(ch.first_lesson_id)}
              className="text-left rounded-lg border border-[var(--border-subtle)] p-3 hover:border-[var(--accent-primary)] transition-colors bg-[var(--bg-subtle)]/50"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-mono font-bold text-[var(--accent-primary)]">{ch.chapter_code}</span>
                <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                  ch.is_mastered
                    ? 'bg-[var(--status-success-bg)] text-[var(--status-success)]'
                    : ch.lesson_completed
                    ? 'bg-[var(--accent-soft)] text-[var(--accent-primary)]'
                    : 'bg-[var(--bg-surface)] text-[var(--text-muted)]'
                }`}>
                  {ch.is_mastered ? 'Mastered' : ch.lesson_completed ? 'Lesson Done' : 'Pending'}
                </span>
              </div>
              <p className="text-sm font-semibold text-[var(--text-primary)] mt-1 truncate">{ch.title_en}</p>
              <div className="mt-2 h-1.5 w-full rounded-full bg-[var(--border-subtle)] overflow-hidden">
                <div
                  className="h-full bg-[var(--accent-primary)] transition-all"
                  style={{ width: `${ch.mastery_score}%` }}
                />
              </div>
              <p className="text-[11px] text-[var(--text-muted)] mt-1">
                Mastery: {ch.mastery_score}% ({ch.questions_correct}/{ch.questions_attempted} Qs)
              </p>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
};
