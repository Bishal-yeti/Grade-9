import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  LineChart,
  Line,
  CartesianGrid,
} from 'recharts';
import type { DashboardAnalytics } from '../types';

interface ProgressPageProps {
  data: DashboardAnalytics | null;
  onStartWeaknessPractice: (chapterId?: string) => void;
}

export const ProgressPage: React.FC<ProgressPageProps> = ({ data, onStartWeaknessPractice }) => {
  if (!data) {
    return <div className="h-64 rounded-xl bg-[var(--bg-subtle)] animate-pulse" />;
  }

  const { summary, chapter_mastery, improvement_over_time, error_categories, exam_scores, recommended_next } = data;
  const errorData = Object.entries(error_categories).map(([name, count]) => ({ name, count }));

  return (
    <div className="space-y-6" data-testid="progress-page">
      <header>
        <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
          Performance-Verified Analytics
        </p>
        <h1 className="text-2xl font-extrabold tracking-tight">Progress & Chapter Mastery</h1>
        <p className="text-sm text-[var(--text-secondary)]">
          Mastery requires verified accuracy across multiple attempted questions (3+ questions at ≥80%) — opening a lesson alone never inflates mastery.
        </p>
      </header>

      {/* Summary Stats */}
      <section className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="yeti-card p-4">
          <p className="text-xs text-[var(--text-muted)]">Questions Attempted</p>
          <p className="text-2xl font-extrabold mt-1">{summary.questions_attempted}</p>
        </div>
        <div className="yeti-card p-4">
          <p className="text-xs text-[var(--text-muted)]">Solved Correctly</p>
          <p className="text-2xl font-extrabold mt-1 text-[var(--status-success)]">{summary.questions_correct}</p>
        </div>
        <div className="yeti-card p-4">
          <p className="text-xs text-[var(--text-muted)]">Accuracy</p>
          <p className="text-2xl font-extrabold mt-1 text-[var(--accent-primary)]">{summary.accuracy_pct}%</p>
        </div>
        <div className="yeti-card p-4">
          <p className="text-xs text-[var(--text-muted)]">Avg Solving Time</p>
          <p className="text-2xl font-extrabold mt-1">{summary.avg_solving_time_seconds}s</p>
        </div>
      </section>

      {/* Chapter-wise Mastery Chart */}
      <section className="yeti-card p-5 space-y-3">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
          Chapter-Wise Mastery Chart (All 13 Official Grade 9 Chapters)
        </h2>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chapter_mastery} margin={{ top: 10, right: 16, left: 0, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
              <XAxis dataKey="chapter_code" fontSize={11} stroke="var(--text-muted)" />
              <YAxis domain={[0, 100]} fontSize={11} stroke="var(--text-muted)" />
              <Tooltip
                contentStyle={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 8, fontSize: 12 }}
                formatter={(value: any, _name: any, props: any) => [`${value}% (${props.payload.questions_correct}/${props.payload.questions_attempted} Qs)`, props.payload.title_en]}
              />
              <Bar dataKey="mastery_score" name="Mastery %" fill="#0f766e" radius={[5, 5, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      {/* Improvement Over Time & Error Categories */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="yeti-card p-5 space-y-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
            Accuracy Improvement Over Time
          </h2>
          {improvement_over_time.length === 0 ? (
            <p className="text-xs text-[var(--text-muted)] py-10 text-center">
              Complete practice or workspace checks to plot your accuracy trend.
            </p>
          ) : (
            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={improvement_over_time}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                  <XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} fontSize={11} stroke="var(--text-muted)" />
                  <YAxis domain={[0, 100]} fontSize={11} stroke="var(--text-muted)" />
                  <Tooltip contentStyle={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 8, fontSize: 12 }} />
                  <Line type="monotone" dataKey="accuracy_pct" name="Accuracy %" stroke="#0f766e" strokeWidth={2.5} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="yeti-card p-5 space-y-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
            Repeated Error Categories
          </h2>
          {errorData.length === 0 ? (
            <p className="text-xs text-[var(--text-muted)] py-10 text-center">
              No unresolved mistakes recorded right now.
            </p>
          ) : (
            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={errorData} layout="vertical" margin={{ left: 20 }}>
                  <XAxis type="number" allowDecimals={false} fontSize={11} stroke="var(--text-muted)" />
                  <YAxis type="category" dataKey="name" width={135} fontSize={11} stroke="var(--text-muted)" />
                  <Tooltip contentStyle={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 8, fontSize: 12 }} />
                  <Bar dataKey="count" name="Open Mistakes" fill="#c2410c" radius={[0, 5, 5, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </section>

      {/* Personalized Recommendation & Exam Scores */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="yeti-card p-5 space-y-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
            Personalized Learning Recommendation
          </h2>
          {recommended_next ? (
            <div className="space-y-2 text-sm">
              <p className="font-bold text-[var(--accent-primary)]">{recommended_next.lesson_title}</p>
              <p className="text-xs text-[var(--text-secondary)]">{recommended_next.reason}</p>
              <button
                type="button"
                onClick={() => onStartWeaknessPractice(recommended_next.chapter_id)}
                className="yeti-btn-primary px-4 py-2 text-xs"
              >
                Launch Targeted Practice
              </button>
            </div>
          ) : (
            <p className="text-xs text-[var(--text-muted)]">Start practicing to receive personalized guidance.</p>
          )}
        </div>

        <div className="yeti-card p-5 space-y-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">
            Examination Scores
          </h2>
          {exam_scores.length === 0 ? (
            <p className="text-xs text-[var(--text-muted)]">No submitted CDC 75-mark exams yet.</p>
          ) : (
            <div className="space-y-2">
              {exam_scores.map((ex) => (
                <div key={ex.id} className="rounded-lg border border-[var(--border-subtle)] p-2.5 flex items-center justify-between text-xs">
                  <span className="font-medium truncate">{ex.title}</span>
                  <span className="font-mono font-bold text-[var(--accent-primary)]">
                    {ex.marks_obtained}/{ex.full_marks} ({ex.percentage}%)
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>
    </div>
  );
};
