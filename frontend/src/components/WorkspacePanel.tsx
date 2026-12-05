import React, { useEffect, useRef, useState } from 'react';
import {
  CheckCircle2,
  XCircle,
  Save,
  Sparkles,
  Plus,
  ArrowUp,
  ArrowDown,
  Trash2,
  FileDown,
  History,
  BookOpen,
  Lightbulb,
  Edit3,
  Check,
  X,
  RotateCcw,
  Eye,
} from 'lucide-react';
import { api } from '../api/client';
import type { CanvasPage, CorrectionAnnotation, OcrReviewItem, TypedStep, WorkspaceDetail } from '../types';
import { EquationEditor } from './EquationEditor';
import { HandwritingCanvas } from './HandwritingCanvas';
import { MathBlock, MathText } from './MathRenderer';

interface WorkspacePanelProps {
  workspace: WorkspaceDetail;
  onWorkspaceChange: (ws: WorkspaceDetail) => void;
  showNepali?: boolean;
}

export const WorkspacePanel: React.FC<WorkspacePanelProps> = ({
  workspace,
  onWorkspaceChange,
  showNepali = true,
}) => {
  const [leftWidthPct, setLeftWidthPct] = useState(34);
  const draggingDivider = useRef(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  const [pages, setPages] = useState<CanvasPage[]>(workspace.canvas_pages);
  const [steps, setSteps] = useState<TypedStep[]>(workspace.typed_steps || []);
  const [finalAnswer, setFinalAnswer] = useState(workspace.final_answer || '');
  const [ocrItems, setOcrItems] = useState<OcrReviewItem[]>(workspace.ocr_transcription || []);
  const [activeTab, setActiveTab] = useState<'both' | 'handwriting' | 'typed'>('both');
  const [showEqEditor, setShowEqEditor] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [showFullSolution, setShowFullSolution] = useState(false);
  const [revealedHints, setRevealedHints] = useState(0);

  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');
  const [inspecting, setInspecting] = useState(false);
  const [editingAnnId, setEditingAnnId] = useState<string | null>(null);
  const [editingAnnExpr, setEditingAnnExpr] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  const startTimeRef = useRef(Date.now());
  const dirtyRef = useRef(false);

  // Sync local state when workspace ID switches
  useEffect(() => {
    setPages(workspace.canvas_pages);
    setSteps(workspace.typed_steps || []);
    setFinalAnswer(workspace.final_answer || '');
    setOcrItems(workspace.ocr_transcription || []);
    setShowFullSolution(false);
    setRevealedHints(0);
    startTimeRef.current = Date.now();
    dirtyRef.current = false;
  }, [workspace.id]);

  // Autosave debounced every 2.5s when modified
  useEffect(() => {
    if (!dirtyRef.current) return;
    const timer = setTimeout(async () => {
      try {
        setSaving(true);
        const updated = await api.saveWorkspace(workspace.id, {
          canvas_pages: pages,
          typed_steps: steps,
          ocr_transcription: ocrItems,
          final_answer: finalAnswer,
          create_revision: false,
        });
        dirtyRef.current = false;
        onWorkspaceChange(updated);
        setSaveMessage('Auto-saved');
      } catch {
        // Silent retry on next manual save
      } finally {
        setSaving(false);
      }
    }, 2500);
    return () => clearTimeout(timer);
  }, [pages, steps, ocrItems, finalAnswer, workspace.id]);

  // Resizable split pane drag handlers
  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (!draggingDivider.current || !containerRef.current) return;
      const rect = containerRef.current.getBoundingClientRect();
      const pct = ((e.clientX - rect.left) / rect.width) * 100;
      setLeftWidthPct(Math.max(24, Math.min(55, pct)));
    };
    const onUp = () => {
      draggingDivider.current = false;
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    return () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
  }, []);

  const markDirty = () => {
    dirtyRef.current = true;
    setSaveMessage('Unsaved changes');
  };

  const handleManualSave = async () => {
    setErrorMsg('');
    try {
      setSaving(true);
      const updated = await api.saveWorkspace(workspace.id, {
        canvas_pages: pages,
        typed_steps: steps,
        ocr_transcription: ocrItems,
        final_answer: finalAnswer,
        create_revision: true,
      });
      dirtyRef.current = false;
      onWorkspaceChange(updated);
      setSaveMessage('Saved revision snapshot');
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to save workspace');
    } finally {
      setSaving(false);
    }
  };

  const handleInspect = async () => {
    setErrorMsg('');
    try {
      setInspecting(true);
      // Save latest working first so inspection evaluates current state
      await api.saveWorkspace(workspace.id, {
        canvas_pages: pages,
        typed_steps: steps,
        ocr_transcription: ocrItems,
        final_answer: finalAnswer,
        create_revision: false,
      });
      const elapsed = Math.max(5, Math.round((Date.now() - startTimeRef.current) / 1000));
      const inspected = await api.inspectWorkspace(workspace.id, {
        time_taken_seconds: elapsed,
        record_attempt: true,
      });
      dirtyRef.current = false;
      setOcrItems(inspected.ocr_transcription || []);
      onWorkspaceChange(inspected);
      setSaveMessage('Checked & saved');
    } catch (err: any) {
      setErrorMsg(err.message || 'Inspection failed');
    } finally {
      setInspecting(false);
    }
  };

  const addStep = (initialExpr = '') => {
    const next: TypedStep = {
      id: `step-${Date.now()}-${Math.random().toString(36).slice(2, 5)}`,
      order: steps.length + 1,
      expression: initialExpr,
      equation_latex: initialExpr,
      explanation: '',
    };
    setSteps([...steps, next]);
    markDirty();
  };

  const updateStep = (id: string, field: keyof TypedStep, value: string) => {
    setSteps((prev) =>
      prev.map((s) => {
        if (s.id !== id) return s;
        if (field === 'expression') return { ...s, expression: value, equation_latex: value };
        return { ...s, [field]: value };
      })
    );
    markDirty();
  };

  const moveStep = (index: number, dir: -1 | 1) => {
    const target = index + dir;
    if (target < 0 || target >= steps.length) return;
    const copy = [...steps];
    [copy[index], copy[target]] = [copy[target], copy[index]];
    setSteps(copy.map((s, idx) => ({ ...s, order: idx + 1 })));
    markDirty();
  };

  const deleteStep = (id: string) => {
    setSteps((prev) => prev.filter((s) => s.id !== id).map((s, idx) => ({ ...s, order: idx + 1 })));
    markDirty();
  };

  const handleAnnotationAction = async (
    ann: CorrectionAnnotation,
    status: 'accepted' | 'rejected' | 'edited',
    editedExpr?: string
  ) => {
    try {
      const updated = await api.updateAnnotation(workspace.id, ann.id, {
        status,
        student_edited_expression: editedExpr,
      });
      setSteps(updated.typed_steps || []);
      setFinalAnswer(updated.final_answer || '');
      onWorkspaceChange(updated);
      setEditingAnnId(null);
    } catch (err: any) {
      setErrorMsg(err.message || 'Could not update correction');
    }
  };

  const updateOcrLine = (pageId: string, text: string) => {
    markDirty();
    setOcrItems((prev) => {
      const exists = prev.some((i) => i.page_id === pageId);
      if (exists) {
        return prev.map((i) =>
          i.page_id === pageId ? { ...i, student_edited_text: text, uncertain: !text.trim() } : i
        );
      }
      return [
        ...prev,
        { page_id: pageId, raw_text: text, student_edited_text: text, confidence: 1, uncertain: false },
      ];
    });
  };

  const q = workspace.question;
  const inspection = workspace.last_inspection;

  return (
    <div ref={containerRef} className="flex flex-col lg:flex-row gap-3 min-h-[680px]">
      {/* LEFT PANEL: Question-Linked Context */}
      {q && (
        <>
          <aside
            className="yeti-card p-5 space-y-4 overflow-y-auto shrink-0"
            style={{ width: typeof window !== 'undefined' && window.innerWidth >= 1024 ? `${leftWidthPct}%` : '100%' }}
            data-testid="workspace-question-panel"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="px-2.5 py-1 rounded-md text-xs font-semibold bg-[var(--accent-soft)] text-[var(--accent-primary)]">
                {q.exam_group} · {q.marks} {q.marks === 1 ? 'Mark' : 'Marks'}
              </span>
              <span className="text-xs text-[var(--text-muted)] font-mono">
                {q.difficulty_label} · {q.cognitive_level}
              </span>
            </div>

            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)] mb-1">
                {q.subtopic}
              </p>
              <div className="text-base font-medium text-[var(--text-primary)] leading-relaxed">
                <MathText text={q.prompt_en} />
              </div>
              {showNepali && q.prompt_np && (
                <div className="mt-2 text-sm text-[var(--text-secondary)] font-nepali border-l-2 border-[var(--border-strong)] pl-3">
                  <MathText text={q.prompt_np} />
                </div>
              )}
            </div>

            {q.options && q.options.length > 0 && (
              <div className="space-y-1.5">
                <p className="text-xs font-semibold text-[var(--text-muted)]">Options (click to select):</p>
                {q.options.map((opt) => (
                  <button
                    key={opt}
                    type="button"
                    onClick={() => {
                      setFinalAnswer(opt);
                      markDirty();
                    }}
                    className={`w-full text-left px-3 py-2 rounded-lg border text-sm transition-colors ${
                      finalAnswer === opt
                        ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)] font-semibold'
                        : 'border-[var(--border-subtle)] bg-[var(--bg-subtle)] hover:border-[var(--border-strong)]'
                    }`}
                  >
                    <MathText text={opt} />
                  </button>
                ))}
              </div>
            )}

            {/* Instructions */}
            <div className="rounded-lg bg-[var(--bg-subtle)] p-3 text-xs text-[var(--text-secondary)] space-y-1">
              <p className="font-semibold text-[var(--text-primary)]">Workspace Instructions</p>
              <p>Show your complete working step-by-step using either the digital handwriting canvas, the typed step editor, or both. Click <strong>Check Solution</strong> for symbolic inspection & direct annotations.</p>
            </div>

            {/* Relevant Formulas */}
            {q.relevant_formulas && q.relevant_formulas.length > 0 && (
              <div className="space-y-2">
                <p className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)] flex items-center gap-1.5">
                  <BookOpen className="w-3.5 h-3.5" /> Relevant Formulas
                </p>
                {q.relevant_formulas.map((f, idx) => (
                  <div key={idx} className="rounded-lg border border-[var(--border-subtle)] p-2.5 bg-[var(--bg-surface)]">
                    <p className="text-xs font-medium text-[var(--text-secondary)] mb-1">{f.name}</p>
                    <MathBlock latex={f.latex} />
                  </div>
                ))}
              </div>
            )}

            {/* Progressive Hints */}
            {q.hints && q.hints.length > 0 && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-[var(--text-muted)] flex items-center gap-1">
                    <Lightbulb className="w-3.5 h-3.5 text-amber-500" /> Progressive Hints
                  </span>
                  {revealedHints < q.hints.length && (
                    <button
                      type="button"
                      onClick={() => setRevealedHints((h) => h + 1)}
                      className="text-xs font-semibold text-[var(--accent-primary)] hover:underline"
                    >
                      Reveal Hint {revealedHints + 1}/{q.hints.length}
                    </button>
                  )}
                </div>
                {q.hints.slice(0, revealedHints).map((h, i) => (
                  <div key={i} className="text-xs rounded-lg bg-[var(--status-warn-bg)] text-[var(--status-warn)] p-2.5">
                    Hint {i + 1}: {h}
                  </div>
                ))}
              </div>
            )}

            {/* Verified Complete Solution Toggle */}
            <div className="pt-2 border-t border-[var(--border-subtle)]">
              <button
                type="button"
                onClick={() => setShowFullSolution((v) => !v)}
                className="yeti-btn-secondary w-full py-2 text-xs flex items-center justify-center gap-1.5"
              >
                <Eye className="w-3.5 h-3.5" />
                {showFullSolution ? 'Hide Complete Verified Solution' : 'Show Complete Verified Solution'}
              </button>
              {showFullSolution && (
                <div className="mt-3 space-y-2 rounded-lg border border-[var(--border-subtle)] p-3 bg-[var(--bg-subtle)] text-xs">
                  {q.verified_solution_steps.map((st) => (
                    <div key={st.step} className="border-b border-[var(--border-subtle)] pb-2 last:border-0 last:pb-0">
                      <p className="font-semibold text-[var(--accent-primary)]">
                        Step {st.step} ({st.rule})
                      </p>
                      <div className="my-1 font-mono text-[var(--text-primary)]">{st.expression}</div>
                      <p className="text-[var(--text-secondary)]">{st.explanation}</p>
                    </div>
                  ))}
                  <p className="font-bold text-[var(--status-success)] pt-1">
                    Verified Final Answer: {q.correct_answer}
                  </p>
                </div>
              )}
            </div>
          </aside>

          {/* Resizable Drag Divider (Desktop) */}
          <div
            role="separator"
            aria-orientation="vertical"
            title="Drag to resize panels"
            onMouseDown={() => {
              draggingDivider.current = true;
            }}
            className="hidden lg:flex w-1.5 cursor-col-resize items-center justify-center rounded-full hover:bg-[var(--accent-primary)]/40 transition-colors"
          >
            <div className="h-12 w-1 rounded-full bg-[var(--border-strong)]" />
          </div>
        </>
      )}

      {/* RIGHT PANEL: Active Mathematics Workspace */}
      <div className="flex-1 yeti-card p-5 space-y-4 min-w-0">
        {/* Top Action Bar */}
        <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--border-subtle)]">
          <div>
            <h2 className="text-base font-bold text-[var(--text-primary)]">{workspace.title}</h2>
            <p className="text-xs text-[var(--text-muted)]">
              Status: <span className="font-semibold capitalize">{workspace.status.replace('_', ' ')}</span>
              {saveMessage && ` · ${saveMessage}`}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <div className="flex rounded-lg border border-[var(--border-subtle)] overflow-hidden text-xs">
              {(['both', 'handwriting', 'typed'] as const).map((tab) => (
                <button
                  key={tab}
                  type="button"
                  onClick={() => setActiveTab(tab)}
                  className={`px-2.5 py-1.5 capitalize font-medium ${
                    activeTab === tab
                      ? 'bg-[var(--accent-primary)] text-white dark:text-[#06211e]'
                      : 'bg-[var(--bg-subtle)] text-[var(--text-secondary)]'
                  }`}
                >
                  {tab === 'both' ? 'Combined' : tab}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={() => setShowEqEditor((v) => !v)}
              className="yeti-btn-secondary px-3 py-1.5 text-xs"
            >
              {showEqEditor ? 'Hide Equation Editor' : 'Equation Editor'}
            </button>

            <button
              type="button"
              onClick={() => setShowHistory((v) => !v)}
              className="yeti-btn-secondary px-2.5 py-1.5 text-xs flex items-center gap-1"
            >
              <History className="w-3.5 h-3.5" /> History ({workspace.revisions.length})
            </button>

            <button
              type="button"
              onClick={handleManualSave}
              disabled={saving}
              className="yeti-btn-secondary px-3 py-1.5 text-xs flex items-center gap-1"
              data-testid="workspace-save-btn"
            >
              <Save className="w-3.5 h-3.5" /> {saving ? 'Saving...' : 'Save'}
            </button>

            {import.meta.env.VITE_STATIC_MODE === 'true' ? (
              <button
                type="button"
                onClick={() => api.downloadWorkspacePdf({ ...workspace, canvas_pages: pages, typed_steps: steps, final_answer: finalAnswer })}
                className="yeti-btn-secondary px-2.5 py-1.5 text-xs flex items-center gap-1"
                data-testid="workspace-pdf-btn"
              >
                <FileDown className="w-3.5 h-3.5" /> PDF
              </button>
            ) : (
              <a
                href={api.workspacePdfUrl(workspace.id)}
                target="_blank"
                rel="noreferrer"
                className="yeti-btn-secondary px-2.5 py-1.5 text-xs flex items-center gap-1"
                data-testid="workspace-pdf-link"
              >
                <FileDown className="w-3.5 h-3.5" /> PDF
              </a>
            )}

            <button
              type="button"
              onClick={handleInspect}
              disabled={inspecting}
              className="yeti-btn-primary px-4 py-1.5 text-xs flex items-center gap-1.5"
              data-testid="workspace-check-btn"
            >
              <Sparkles className="w-3.5 h-3.5" /> {inspecting ? 'Inspecting...' : 'Check Solution'}
            </button>
          </div>
        </div>

        {errorMsg && (
          <div className="rounded-lg bg-[var(--status-error-bg)] text-[var(--status-error)] px-3 py-2 text-xs">
            {errorMsg}
          </div>
        )}

        {/* Collapsible Visual LaTeX Equation Editor */}
        {showEqEditor && (
          <EquationEditor
            insertLabel="Insert as New Step"
            onInsert={(latex) => {
              addStep(latex);
            }}
          />
        )}

        {/* Revision History Drawer */}
        {showHistory && (
          <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)] p-3 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)]">
                Solution Revision History (Original & Corrected Versions Preserved)
              </span>
              <button type="button" onClick={() => setShowHistory(false)} className="text-xs text-[var(--text-muted)]">
                Close
              </button>
            </div>
            {workspace.revisions.length === 0 ? (
              <p className="text-xs text-[var(--text-muted)]">No saved revisions yet. Click Save or Check Solution.</p>
            ) : (
              <div className="space-y-1.5 max-h-44 overflow-y-auto">
                {workspace.revisions.map((rev) => (
                  <div key={rev.id} className="flex items-center justify-between rounded-lg bg-[var(--bg-surface)] px-3 py-2 text-xs border border-[var(--border-subtle)]">
                    <div>
                      <span className="font-semibold">Rev #{rev.revision_number}</span>{' '}
                      <span className="px-1.5 py-0.5 rounded bg-[var(--bg-subtle)] text-[var(--text-muted)]">{rev.snapshot_type}</span>{' '}
                      · {rev.typed_steps_snapshot.length} steps · Ans: <code className="font-mono">{rev.final_answer_snapshot || '(blank)'}</code>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setSteps(rev.typed_steps_snapshot || []);
                        setFinalAnswer(rev.final_answer_snapshot || '');
                        markDirty();
                      }}
                      className="text-[var(--accent-primary)] font-semibold hover:underline flex items-center gap-1"
                    >
                      <RotateCcw className="w-3 h-3" /> Restore
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Digital Handwriting Canvas */}
        {(activeTab === 'both' || activeTab === 'handwriting') && (
          <div className="space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)]">
              A. Digital Handwriting Canvas (Mouse / Touch / Stylus)
            </h3>
            <HandwritingCanvas
              pages={pages}
              annotations={workspace.annotations}
              onChangePages={(next) => {
                setPages(next);
                markDirty();
              }}
              onExportPdf={() => api.downloadWorkspacePdf({ ...workspace, canvas_pages: pages, typed_steps: steps, final_answer: finalAnswer })}
            />

            {/* Handwriting OCR Review Box — never silently guesses unclear handwriting */}
            {pages.some((p) => p.strokes.length > 0) && (
              <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)] p-3 space-y-2">
                <p className="text-xs font-semibold text-[var(--text-primary)]">
                  Handwriting Transcription & OCR Review (Confirm handwritten expressions before symbolic check)
                </p>
                {pages
                  .filter((p) => p.strokes.length > 0)
                  .map((pg) => {
                    const ocr = ocrItems.find((o) => o.page_id === pg.page_id);
                    return (
                      <div key={pg.page_id} className="space-y-1">
                        <label className="text-[11px] font-medium text-[var(--text-secondary)] block">
                          {pg.name} ({pg.strokes.length} strokes) {ocr?.uncertain ? '— Please confirm symbols:' : '— Confirmed:'}
                        </label>
                        <textarea
                          rows={2}
                          value={ocr?.student_edited_text || ''}
                          onChange={(e) => updateOcrLine(pg.page_id, e.target.value)}
                          placeholder="Type one mathematical line per row matching your handwriting (e.g. 2x + 3 = 0) so SymPy inspects it accurately without guessing..."
                          className="yeti-input w-full text-xs font-mono"
                        />
                      </div>
                    );
                  })}
              </div>
            )}
          </div>
        )}

        {/* Typed Step-by-Step Solution Workspace */}
        {(activeTab === 'both' || activeTab === 'typed') && (
          <div className="space-y-2.5" data-testid="typed-steps-section">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)]">
                B. Structured Step-by-Step Solution Editor
              </h3>
              <button
                type="button"
                onClick={() => addStep('')}
                className="yeti-btn-secondary px-2.5 py-1 text-xs flex items-center gap-1"
                data-testid="add-step-btn"
              >
                <Plus className="w-3.5 h-3.5" /> Add Step
              </button>
            </div>

            {steps.length === 0 ? (
              <div className="rounded-xl border border-dashed border-[var(--border-strong)] p-5 text-center text-xs text-[var(--text-muted)]">
                No typed steps yet. Click <strong>Add Step</strong> or use the <strong>Equation Editor</strong> to write line-by-line mathematics.
              </div>
            ) : (
              <div className="space-y-2">
                {steps.map((step, idx) => {
                  const stepAnn = workspace.annotations.find((a) => a.target_id === step.id);
                  const borderStyle =
                    stepAnn?.severity === 'error'
                      ? 'border-[var(--status-error)] bg-[var(--status-error-bg)]'
                      : stepAnn?.severity === 'correct'
                      ? 'border-[var(--status-success)] bg-[var(--status-success-bg)]'
                      : 'border-[var(--border-subtle)] bg-[var(--bg-subtle)]';

                  return (
                    <div key={step.id} className={`rounded-xl border p-3 space-y-2 transition-colors ${borderStyle}`}>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-bold font-mono text-[var(--text-muted)] w-14">Step {idx + 1}</span>
                        <input
                          type="text"
                          aria-label={`Step ${idx + 1} expression`}
                          value={step.expression}
                          onChange={(e) => updateStep(step.id, 'expression', e.target.value)}
                          placeholder="Mathematical expression or equation (e.g. 2x = -3)"
                          className="yeti-input flex-1 min-w-[200px] font-mono text-sm"
                        />
                        <input
                          type="text"
                          aria-label={`Step ${idx + 1} explanation`}
                          value={step.explanation}
                          onChange={(e) => updateStep(step.id, 'explanation', e.target.value)}
                          placeholder="Rule / reason (optional)"
                          className="yeti-input w-48 text-xs"
                        />
                        <div className="flex items-center gap-1">
                          <button type="button" onClick={() => moveStep(idx, -1)} disabled={idx === 0} title="Move Up" className="p-1.5 rounded bg-[var(--bg-surface)] disabled:opacity-30">
                            <ArrowUp className="w-3.5 h-3.5" />
                          </button>
                          <button type="button" onClick={() => moveStep(idx, 1)} disabled={idx === steps.length - 1} title="Move Down" className="p-1.5 rounded bg-[var(--bg-surface)] disabled:opacity-30">
                            <ArrowDown className="w-3.5 h-3.5" />
                          </button>
                          <button type="button" onClick={() => deleteStep(step.id)} title="Delete Step" className="p-1.5 rounded bg-[var(--bg-surface)] text-[var(--status-error)]">
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>

                      {step.expression.trim() && (
                        <div className="pl-16 text-sm overflow-x-auto">
                          <MathBlock latex={step.expression} />
                        </div>
                      )}

                      {/* Direct Inline AI Annotation with Accept / Reject / Edit / Retry Controls */}
                      {stepAnn && (
                        <div className="ml-0 sm:ml-14 rounded-lg bg-[var(--bg-surface)] border border-[var(--border-subtle)] p-2.5 text-xs space-y-2" data-testid={`annotation-${stepAnn.severity}`}>
                          <div className="flex items-start justify-between gap-2">
                            <div className="flex items-start gap-2">
                              {stepAnn.severity === 'correct' ? (
                                <CheckCircle2 className="w-4 h-4 text-[var(--status-success)] shrink-0 mt-0.5" />
                              ) : (
                                <XCircle className="w-4 h-4 text-[var(--status-error)] shrink-0 mt-0.5" />
                              )}
                              <div>
                                <p className="font-semibold text-[var(--text-primary)]">
                                  {stepAnn.error_category || (stepAnn.severity === 'correct' ? 'Verified Step' : 'Review Needed')}
                                  <span className="ml-2 text-[10px] uppercase px-1.5 py-0.5 rounded bg-[var(--bg-subtle)] text-[var(--text-muted)]">
                                    {stepAnn.status}
                                  </span>
                                </p>
                                <p className="text-[var(--text-secondary)] mt-0.5">{stepAnn.comment}</p>
                              </div>
                            </div>
                          </div>

                          {stepAnn.severity !== 'correct' && (
                            <div className="space-y-2 pt-1 border-t border-[var(--border-subtle)]">
                              {editingAnnId === stepAnn.id ? (
                                <div className="flex items-center gap-2">
                                  <input
                                    type="text"
                                    value={editingAnnExpr}
                                    onChange={(e) => setEditingAnnExpr(e.target.value)}
                                    className="yeti-input flex-1 font-mono text-xs"
                                  />
                                  <button
                                    type="button"
                                    onClick={() => handleAnnotationAction(stepAnn, 'accepted', editingAnnExpr)}
                                    className="yeti-btn-primary px-2.5 py-1 text-xs"
                                  >
                                    Apply Edited
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => setEditingAnnId(null)}
                                    className="yeti-btn-secondary px-2 py-1 text-xs"
                                  >
                                    Cancel
                                  </button>
                                </div>
                              ) : (
                                <>
                                  {stepAnn.suggested_expression && (
                                    <div className="rounded bg-[var(--status-success-bg)] px-2.5 py-1.5 text-[var(--status-success)] font-mono">
                                      Suggested step: {stepAnn.student_edited_expression || stepAnn.suggested_expression}
                                    </div>
                                  )}
                                  <div className="flex flex-wrap gap-1.5">
                                    <button
                                      type="button"
                                      onClick={() => handleAnnotationAction(stepAnn, 'accepted')}
                                      className="px-2.5 py-1 rounded-md bg-[var(--status-success)] text-white font-semibold flex items-center gap-1"
                                    >
                                      <Check className="w-3 h-3" /> Accept Correction
                                    </button>
                                    <button
                                      type="button"
                                      onClick={() => {
                                        setEditingAnnId(stepAnn.id);
                                        setEditingAnnExpr(stepAnn.student_edited_expression || stepAnn.suggested_expression || step.expression);
                                      }}
                                      className="yeti-btn-secondary px-2.5 py-1 flex items-center gap-1"
                                    >
                                      <Edit3 className="w-3 h-3" /> Edit Correction
                                    </button>
                                    <button
                                      type="button"
                                      onClick={() => handleAnnotationAction(stepAnn, 'rejected')}
                                      className="yeti-btn-secondary px-2.5 py-1 flex items-center gap-1"
                                    >
                                      <X className="w-3 h-3" /> Reject
                                    </button>
                                    <button
                                      type="button"
                                      onClick={() => updateStep(step.id, 'expression', '')}
                                      className="yeti-btn-secondary px-2.5 py-1 flex items-center gap-1"
                                    >
                                      <RotateCcw className="w-3 h-3" /> Retry Step
                                    </button>
                                  </div>
                                </>
                              )}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}

            {/* Final Answer Input */}
            <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)] p-3 flex flex-col sm:flex-row sm:items-center gap-2.5">
              <label htmlFor="final-answer-input" className="text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)] shrink-0">
                Final Answer:
              </label>
              <input
                id="final-answer-input"
                data-testid="final-answer-input"
                type="text"
                value={finalAnswer}
                onChange={(e) => {
                  setFinalAnswer(e.target.value);
                  markDirty();
                }}
                placeholder="Enter your final answer (e.g. -3/2, (x+2)(x+3), [[4,-6],[5,4]], (6/5, 8/5))"
                className="yeti-input flex-1 font-mono text-sm"
              />
              {finalAnswer.trim() && (
                <div className="px-2 py-1 rounded bg-[var(--bg-surface)] border border-[var(--border-subtle)] text-sm">
                  <MathBlock latex={finalAnswer} />
                </div>
              )}
            </div>
          </div>
        )}

        {/* Structured 8-Part AI & SymPy Inspection Report */}
        {inspection && (
          <div
            className={`rounded-xl border p-4 space-y-3 ${
              inspection.is_correct
                ? 'border-[var(--status-success)] bg-[var(--status-success-bg)]'
                : 'border-[var(--accent-warm)] bg-[var(--accent-warm-soft)]'
            }`}
            data-testid="inspection-report"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                {inspection.is_correct ? (
                  <CheckCircle2 className="w-5 h-5 text-[var(--status-success)]" />
                ) : (
                  <XCircle className="w-5 h-5 text-[var(--status-error)]" />
                )}
                <h4 className="text-sm font-bold text-[var(--text-primary)]">
                  Solution Inspection Report · {String(inspection.reasoning_status || '').replace(/_/g, ' ')}
                </h4>
              </div>
              <span className="text-xs font-mono px-2 py-0.5 rounded bg-[var(--bg-surface)] text-[var(--text-secondary)]">
                Engine: {inspection.engine_used} · Marks: {inspection.marks_awarded}/{inspection.max_marks}
              </span>
            </div>

            <p className="text-sm text-[var(--text-primary)]">{inspection.overall_assessment}</p>
            {inspection.pedagogical_tip && (
              <p className="text-xs italic text-[var(--text-secondary)]">Tip: {inspection.pedagogical_tip}</p>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="rounded-lg bg-[var(--bg-surface)] p-3 border border-[var(--border-subtle)]">
                <p className="font-bold text-[var(--status-success)] mb-1">
                  Correct Steps ({(inspection.correct_steps || []).length})
                </p>
                {(inspection.correct_steps || []).length === 0 ? (
                  <p className="text-[var(--text-muted)]">None verified yet.</p>
                ) : (
                  <ul className="space-y-1">
                    {inspection.correct_steps.map((s: any, i: number) => (
                      <li key={i} className="font-mono">
                        Step {s.step_number}: {s.expression} — <span className="font-sans text-[var(--text-secondary)]">{s.note}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="rounded-lg bg-[var(--bg-surface)] p-3 border border-[var(--border-subtle)]">
                <p className="font-bold text-[var(--status-error)] mb-1">
                  Incorrect Steps ({(inspection.incorrect_steps || []).length})
                </p>
                {(inspection.incorrect_steps || []).length === 0 ? (
                  <p className="text-[var(--text-muted)]">No errors detected.</p>
                ) : (
                  <ul className="space-y-1.5">
                    {inspection.incorrect_steps.map((s: any, i: number) => (
                      <li key={i}>
                        <span className="font-semibold">{s.location} ({s.error_category}):</span>{' '}
                        <code className="text-[var(--status-error)]">{s.original_expression}</code> →{' '}
                        <code className="text-[var(--status-success)]">{s.corrected_expression}</code>
                        <p className="text-[var(--text-secondary)]">{s.why_incorrect}</p>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>

            <div className="rounded-lg bg-[var(--bg-surface)] p-3 border border-[var(--border-subtle)] text-xs space-y-1">
              <p><strong>Suggested Next Step:</strong> {inspection.suggested_next_step}</p>
              <p><strong>Final Verified Answer:</strong> <code className="font-mono text-[var(--accent-primary)]">{inspection.final_verified_answer}</code></p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
