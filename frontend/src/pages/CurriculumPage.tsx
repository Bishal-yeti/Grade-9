import React, { useEffect, useState } from 'react';
import { BookOpen, ShieldCheck, AlertOctagon, Sparkles, ExternalLink, FileText, CheckCircle2 } from 'lucide-react';
import { api } from '../api/client';
import type { CurriculumUnit } from '../types';

interface CurriculumPageProps {
  onOpenLesson: (lessonId: string) => void;
  onPracticeChapter: (chapterId: string) => void;
  showNepali?: boolean;
}

export const CurriculumPage: React.FC<CurriculumPageProps> = ({
  onOpenLesson,
  onPracticeChapter,
  showNepali = true,
}) => {
  const [units, setUnits] = useState<CurriculumUnit[]>([]);
  const [report, setReport] = useState<{ spec_grid: any; report_markdown: string } | null>(null);
  const [activeTab, setActiveTab] = useState<'official_g9' | 'official_g10' | 'enrichment' | 'report'>('official_g9');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getUnits(), api.getCurriculumReport()])
      .then(([u, r]) => {
        setUnits(u);
        setReport(r);
      })
      .finally(() => setLoading(false));
  }, []);

  const filteredUnits = units.filter((u) => u.category === activeTab);

  return (
    <div className="space-y-6" data-testid="curriculum-page">
      <header className="space-y-2">
        <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
          Verified Against Government of Nepal – Curriculum Development Centre (CDC)
        </p>
        <h1 className="text-2xl font-extrabold tracking-tight">Curriculum Explorer & Official Sources</h1>
        <p className="text-sm text-[var(--text-secondary)]">
          Strict separation between <strong>A. Official Grade 9</strong>, <strong>B. Official Grade 10</strong>, and <strong>C. Additional Enrichment</strong> so Grade 10 SEE topics are never mixed into your Grade 9 syllabus.
        </p>
      </header>

      {/* Category Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-[var(--border-subtle)] pb-3">
        {[
          { id: 'official_g9', label: 'A. Official Grade 9 (6 Units · 13 Chapters)', icon: ShieldCheck },
          { id: 'official_g10', label: 'B. Official Grade 10 Boundary (Not in G9)', icon: AlertOctagon },
          { id: 'enrichment', label: 'C. Additional Enrichment', icon: Sparkles },
          { id: 'report', label: 'CDC Research Report & 2082 Spec Grid', icon: FileText },
        ].map((tab) => {
          const Icon = tab.icon;
          const active = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-3.5 py-2 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                active
                  ? 'bg-[var(--accent-primary)] text-white dark:text-[#06211e]'
                  : 'bg-[var(--bg-surface)] text-[var(--text-secondary)] border border-[var(--border-subtle)] hover:border-[var(--border-strong)]'
              }`}
            >
              <Icon className="w-3.5 h-3.5" /> {tab.label}
            </button>
          );
        })}
      </div>

      {loading ? (
        <div className="h-48 rounded-xl bg-[var(--bg-subtle)] animate-pulse" />
      ) : activeTab === 'report' && report ? (
        <div className="space-y-5">
          {/* Specification Grid Table */}
          <div className="yeti-card p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-bold">Official CDC Specification Grid (Decision: {report.spec_grid.decision_date_bs} BS)</h2>
                <p className="text-xs text-[var(--text-secondary)]">
                  External Assessment: {report.spec_grid.external_full_marks} Marks · Time: 3 Hours · Working Hours: {report.spec_grid.total_working_hours} · Internal: {report.spec_grid.internal_marks} Marks
                </p>
              </div>
              <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-[var(--status-success-bg)] text-[var(--status-success)]">
                Verified Active Grid
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-[var(--bg-subtle)] text-[var(--text-secondary)]">
                    <th className="p-2.5 text-left border border-[var(--border-subtle)]">Content Area</th>
                    <th className="p-2.5 text-center border border-[var(--border-subtle)]">Hours</th>
                    <th className="p-2.5 text-center border border-[var(--border-subtle)]">Group A (Obj)</th>
                    <th className="p-2.5 text-center border border-[var(--border-subtle)]">Group B (WCA)</th>
                    <th className="p-2.5 text-center border border-[var(--border-subtle)]">Group C (CCA)</th>
                    <th className="p-2.5 text-center border border-[var(--border-subtle)]">Total Marks</th>
                  </tr>
                </thead>
                <tbody>
                  {report.spec_grid.areas.map((a: any) => (
                    <tr key={a.unit_id} className="hover:bg-[var(--bg-subtle)]/40">
                      <td className="p-2.5 border border-[var(--border-subtle)] font-semibold">
                        {a.area_en} {showNepali && <span className="font-nepali text-[var(--text-muted)]">({a.area_np})</span>}
                      </td>
                      <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">{a.hours}</td>
                      <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">{a.obj}</td>
                      <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">{a.wca} ({a.wca_qs} Qs)</td>
                      <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">{a.cca}</td>
                      <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono font-bold text-[var(--accent-primary)]">{a.total}</td>
                    </tr>
                  ))}
                  <tr className="bg-[var(--bg-subtle)] font-bold">
                    <td className="p-2.5 border border-[var(--border-subtle)]">Total</td>
                    <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">128</td>
                    <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">11</td>
                    <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">40</td>
                    <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono">24</td>
                    <td className="p-2.5 text-center border border-[var(--border-subtle)] font-mono text-[var(--accent-primary)]">75</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              {report.spec_grid.cognitive_distribution.map((c: any) => (
                <div key={c.code} className="rounded-lg border border-[var(--border-subtle)] p-3 bg-[var(--bg-subtle)]/50">
                  <div className="text-xs font-bold text-[var(--accent-primary)]">{c.code} · {c.name_en}</div>
                  <div className="text-lg font-extrabold mt-0.5">{c.percentage}% ({c.marks}m)</div>
                  {showNepali && <div className="text-[11px] font-nepali text-[var(--text-muted)]">{c.name_np}</div>}
                </div>
              ))}
            </div>
          </div>

          {/* Official Links */}
          <div className="yeti-card p-5 space-y-3">
            <h3 className="text-sm font-bold">Verified Official CDC References</h3>
            <div className="space-y-2">
              {report.spec_grid.official_sources.map((src: any, idx: number) => (
                <div key={idx} className="rounded-lg border border-[var(--border-subtle)] p-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
                  <div>
                    <p className="font-semibold text-[var(--text-primary)]">{src.title}</p>
                    <p className="text-[var(--text-muted)]">Publication Year: {src.year_bs} BS · {src.status}</p>
                  </div>
                  <a
                    href={src.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-[var(--accent-primary)] font-semibold flex items-center gap-1 shrink-0 hover:underline"
                  >
                    CDC Portal <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              ))}
            </div>
          </div>

          {/* Full Research Report Markdown */}
          <div className="yeti-card p-5">
            <h3 className="text-sm font-bold mb-2">Full Curriculum Research Log (CURRICULUM_SOURCES.md)</h3>
            <pre className="whitespace-pre-wrap text-xs text-[var(--text-secondary)] font-sans leading-relaxed bg-[var(--bg-subtle)] p-4 rounded-lg max-h-[420px] overflow-y-auto">
              {report.report_markdown}
            </pre>
          </div>
        </div>
      ) : (
        <div className="space-y-5">
          {activeTab === 'official_g10' && (
            <div className="rounded-xl border border-[var(--accent-warm)] bg-[var(--accent-warm-soft)] p-4 text-xs text-[var(--text-primary)]">
              <strong>Syllabus Boundary Notice:</strong> The topics below belong officially to <strong>Grade 10 Optional Mathematics</strong> under the 2081 CDC Curriculum. They are listed here solely so you do not confuse them with Grade 9 topics and are excluded from Grade 9 lessons and exams.
            </div>
          )}
          {activeTab === 'enrichment' && (
            <div className="rounded-xl border border-[var(--border-strong)] bg-[var(--bg-subtle)] p-4 text-xs text-[var(--text-primary)]">
              <strong>Enrichment Material:</strong> Optional conceptual extensions beyond the official CDC Grade 9 exam syllabus.
            </div>
          )}

          {filteredUnits.map((unit) => (
            <section key={unit.id} className="yeti-card p-5 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[var(--border-subtle)] pb-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 rounded text-xs font-mono font-bold bg-[var(--accent-soft)] text-[var(--accent-primary)]">
                      {unit.category === 'official_g9' ? `Unit ${unit.unit_number}` : unit.grade}
                    </span>
                    <h2 className="text-lg font-bold text-[var(--text-primary)]">
                      {unit.title_en}{' '}
                      {showNepali && unit.title_np && (
                        <span className="font-nepali text-base font-medium text-[var(--text-muted)]">({unit.title_np})</span>
                      )}
                    </h2>
                  </div>
                  <p className="text-xs text-[var(--text-secondary)] mt-1">{unit.description}</p>
                </div>
                {unit.category === 'official_g9' && (
                  <div className="text-xs font-mono text-right shrink-0 text-[var(--text-secondary)]">
                    <div className="font-bold text-[var(--accent-primary)]">{unit.exam_marks_total} Exam Marks</div>
                    <div>{unit.working_hours} hrs · Textbook p.{unit.textbook_start_page}</div>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
                {unit.chapters.map((ch) => (
                  <div key={ch.id} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)]/40 p-4 flex flex-col justify-between gap-3">
                    <div className="space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-mono font-bold text-[var(--accent-primary)]">
                          Chapter {ch.chapter_code}
                        </span>
                        {ch.completed_lessons > 0 && ch.completed_lessons === ch.lesson_count && (
                          <span className="flex items-center gap-1 text-[11px] font-semibold text-[var(--status-success)]">
                            <CheckCircle2 className="w-3.5 h-3.5" /> Completed
                          </span>
                        )}
                      </div>
                      <h3 className="text-base font-bold text-[var(--text-primary)]">
                        {ch.title_en}{' '}
                        {showNepali && ch.title_np && (
                          <span className="font-nepali text-sm font-normal text-[var(--text-muted)]">· {ch.title_np}</span>
                        )}
                      </h3>
                      <p className="text-xs text-[var(--text-secondary)]">{ch.summary}</p>
                      <div className="flex flex-wrap gap-1 pt-1">
                        {ch.subtopics.map((st) => (
                          <span key={st} className="text-[11px] px-2 py-0.5 rounded-md bg-[var(--bg-surface)] border border-[var(--border-subtle)] text-[var(--text-secondary)]">
                            {st}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[var(--border-subtle)]">
                      <span className="text-[10px] text-[var(--text-muted)]">Source: {ch.source_year}</span>
                      <div className="flex items-center gap-2">
                        {ch.lesson_ids && ch.lesson_ids.length > 0 && (
                          <button
                            type="button"
                            onClick={() => onOpenLesson(ch.lesson_ids[0])}
                            className="yeti-btn-primary px-3 py-1.5 text-xs flex items-center gap-1"
                            data-testid={`open-lesson-${ch.id}`}
                          >
                            <BookOpen className="w-3.5 h-3.5" /> Study Lesson
                          </button>
                        )}
                        {ch.category === 'official_g9' && (
                          <button
                            type="button"
                            onClick={() => onPracticeChapter(ch.id)}
                            className="yeti-btn-secondary px-3 py-1.5 text-xs"
                          >
                            Practice
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  );
};
