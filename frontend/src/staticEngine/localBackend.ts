/**
 * Full-Featured Local Browser Backend (localStorage + jsPDF) for Static Mode (Hugging Face sdk: static).
 * Implements every single API contract identically to the FastAPI backend so the entire
 * YETI MATH LAB application works 100% online with zero server compute required.
 */
import { jsPDF } from 'jspdf';
import seedData from './seedData.json';
import { verifyAnswerStatic, verifyStepTransitionStatic } from './mathVerifier';
import { generateStaticQuestions } from './questionGenerator';
import type {
  CanvasPage,
  CorrectionAnnotation,
  CurriculumUnit,
  DashboardAnalytics,
  LessonDetail,
  MistakeNotebookData,
  Question,
  TypedStep,
  WorkspaceDetail,
  WorkspaceSummary,
} from '../types';

const STORAGE_KEY = 'yeti_math_lab_static_db_v1';

interface LocalDbState {
  preferences: Record<string, any>;
  lessonProgress: Record<string, { lesson_id: string; chapter_id: string; completed: boolean; time_spent_seconds: number; last_visited_at: string }>;
  generatedQuestions: Record<string, Question>;
  workspaces: Record<string, WorkspaceDetail>;
  practiceSessions: Array<any>;
  attempts: Array<any>;
  mistakes: Array<any>;
  exams: Array<any>;
  activities: Array<{ activity_date: string; activity_type: string; chapter_id?: string; duration_seconds: number; questions_count: number; correct_count: number }>;
}

const DEFAULT_PREFS = {
  theme: 'light',
  show_nepali_terms: true,
  autosave_interval_ms: 2000,
  default_paper_style: 'grid',
  ai_provider_override: 'deterministic',
};

function defaultState(): LocalDbState {
  return {
    preferences: { ...DEFAULT_PREFS },
    lessonProgress: {},
    generatedQuestions: {},
    workspaces: {},
    practiceSessions: [],
    attempts: [],
    mistakes: [],
    exams: [],
    activities: [],
  };
}

function loadDb(): LocalDbState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaultState();
    return { ...defaultState(), ...JSON.parse(raw) };
  } catch {
    return defaultState();
  }
}

function saveDb(state: LocalDbState) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Ignore quota errors gracefully
  }
}

function allQuestionsMap(db: LocalDbState): Record<string, Question> {
  const map: Record<string, Question> = {};
  for (const q of seedData.questions as unknown as Question[]) {
    map[q.id] = { ...q, is_generated: false, is_verified: true };
  }
  for (const [id, q] of Object.entries(db.generatedQuestions)) {
    map[id] = q;
  }
  return map;
}

function defaultPages(): CanvasPage[] {
  return [{ page_id: 'page-1', name: 'Page 1', paper_style: 'grid', strokes: [], objects: [] }];
}

function nowIso(): string {
  return new Date().toISOString();
}

function todayDate(): string {
  return new Date().toISOString().slice(0, 10);
}

function inspectSolutionStatic(ws: WorkspaceDetail, question: Question | null) {
  const effectiveSteps: TypedStep[] = [...(ws.typed_steps || [])];
  const ocrReview = (ws.canvas_pages || [])
    .filter((p) => (p.strokes || []).length > 0 || (p.objects || []).length > 0)
    .map((p) => {
      const prev = (ws.ocr_transcription || []).find((o) => o.page_id === p.page_id);
      const edited = (prev?.student_edited_text || '').trim();
      if (edited) {
        edited.split('\n').map((l) => l.trim()).filter(Boolean).forEach((line, idx) => {
          if (!effectiveSteps.some((s) => s.expression.trim() === line)) {
            effectiveSteps.push({
              id: `ocr-${p.page_id}-${idx}`,
              order: effectiveSteps.length + 1,
              expression: line,
              equation_latex: line,
              explanation: `Transcribed from ${p.name}`,
            });
          }
        });
      }
      return {
        page_id: p.page_id,
        stroke_count: (p.strokes || []).length,
        raw_text: edited,
        student_edited_text: edited,
        confidence: edited ? 1.0 : 0.0,
        uncertain: !edited && (p.strokes || []).length > 0,
        note: edited
          ? 'Student-reviewed handwriting transcription used for verification.'
          : 'Handwritten strokes detected. Enter your expression in the OCR Review box so symbols are never guessed.',
      };
    });

  const effectiveFinal = (ws.final_answer || '').trim() || (effectiveSteps.length ? effectiveSteps[effectiveSteps.length - 1].expression.trim() : '');
  const refSteps = question?.verified_solution_steps || [];
  const correctSteps: any[] = [];
  const incorrectSteps: any[] = [];
  const annotations: CorrectionAnnotation[] = [];
  const errorCategories: string[] = [];

  let prevExpr: string | null = null;
  let hasStepErrors = false;
  let matchesRefPath = false;
  let lastMatchedRefIdx = -1;

  effectiveSteps.forEach((step, i) => {
    const expr = (step.equation_latex || step.expression || '').trim();
    if (!expr) return;

    let matchedRef = false;
    refSteps.forEach((rstep, rIdx) => {
      if (!matchedRef && rstep.expression) {
        const vr = verifyAnswerStatic(expr, rstep.expression, rstep.expression.includes('=') ? 'equation' : 'sympy_expr');
        if (vr.is_equivalent) {
          matchedRef = true;
          matchesRefPath = true;
          lastMatchedRefIdx = Math.max(lastMatchedRefIdx, rIdx);
        }
      }
    });

    if (i === 0) {
      correctSteps.push({ step_id: step.id, step_number: 1, expression: expr, note: matchedRef ? 'Correct setup / initial mathematical formulation.' : 'Initial working step recorded.' });
      annotations.push({
        id: `ann-${Math.random().toString(36).slice(2, 10)}`,
        workspace_id: ws.id,
        target_type: 'step',
        target_id: step.id,
        severity: 'correct',
        error_category: '',
        original_expression: expr,
        suggested_expression: expr,
        comment: 'Valid initial step recorded.',
        bbox: { x: 40, y: 40, width: 320, height: 48, arrow_from_x: 380, arrow_from_y: 64 },
        status: 'pending',
        created_at: nowIso(),
      });
    } else {
      const tr = verifyStepTransitionStatic(prevExpr || '', expr);
      if (tr.valid === true || matchedRef) {
        correctSteps.push({ step_id: step.id, step_number: i + 1, expression: expr, note: tr.reason });
        annotations.push({
          id: `ann-${Math.random().toString(36).slice(2, 10)}`,
          workspace_id: ws.id,
          target_type: 'step',
          target_id: step.id,
          severity: 'correct',
          error_category: '',
          original_expression: expr,
          suggested_expression: expr,
          comment: 'Verified valid transformation.',
          bbox: { x: 40, y: 40 + i * 70, width: 320, height: 48, arrow_from_x: 380, arrow_from_y: 64 + i * 70 },
          status: 'pending',
          created_at: nowIso(),
        });
      } else if (tr.valid === false) {
        hasStepErrors = true;
        const errCat = tr.error_category || 'Algebraic manipulation';
        errorCategories.push(errCat);
        const nextIdx = lastMatchedRefIdx >= 0 ? lastMatchedRefIdx + 1 : i;
        const suggested = refSteps.length ? refSteps[Math.min(nextIdx, refSteps.length - 1)].expression : (prevExpr || '');
        incorrectSteps.push({
          step_id: step.id,
          step_number: i + 1,
          location: `Step ${i + 1}`,
          original_expression: expr,
          error_category: errCat,
          why_incorrect: tr.reason,
          corrected_expression: suggested,
        });
        annotations.push({
          id: `ann-${Math.random().toString(36).slice(2, 10)}`,
          workspace_id: ws.id,
          target_type: 'step',
          target_id: step.id,
          severity: 'error',
          error_category: errCat,
          original_expression: expr,
          suggested_expression: suggested,
          comment: `${errCat}: ${tr.reason}`,
          bbox: { x: 40, y: 40 + i * 70, width: 340, height: 52, arrow_from_x: 400, arrow_from_y: 66 + i * 70 },
          status: 'pending',
          created_at: nowIso(),
        });
      } else {
        correctSteps.push({ step_id: step.id, step_number: i + 1, expression: expr, note: tr.reason });
      }
    }
    prevExpr = expr;
  });

  let isFinalCorrect = false;
  let finalCheck = null;
  if (question) {
    finalCheck = verifyAnswerStatic(effectiveFinal, question.correct_answer, question.verifier_type, question.accepted_equivalents || []);
    isFinalCorrect = finalCheck.is_equivalent;
    if (!isFinalCorrect && effectiveFinal) {
      const errCat = finalCheck.error_category || 'Calculation errors';
      if (!errorCategories.includes(errCat)) errorCategories.push(errCat);
      const lastId = effectiveSteps.length ? effectiveSteps[effectiveSteps.length - 1].id : 'final_answer';
      if (!annotations.some((a) => a.target_id === lastId && a.severity === 'error')) {
        incorrectSteps.push({
          step_id: lastId,
          step_number: effectiveSteps.length || 1,
          location: 'Final Answer',
          original_expression: effectiveFinal,
          error_category: errCat,
          why_incorrect: finalCheck.details,
          corrected_expression: question.correct_answer,
        });
        annotations.push({
          id: `ann-${Math.random().toString(36).slice(2, 10)}`,
          workspace_id: ws.id,
          target_type: 'step',
          target_id: lastId,
          severity: 'error',
          error_category: errCat,
          original_expression: effectiveFinal,
          suggested_expression: question.correct_answer,
          comment: `${errCat}: ${finalCheck.details}`,
          bbox: { x: 40, y: 40 + effectiveSteps.length * 70, width: 340, height: 52, arrow_from_x: 400, arrow_from_y: 66 + effectiveSteps.length * 70 },
          status: 'pending',
          created_at: nowIso(),
        });
      }
    }
  }

  let reasoningStatus = 'incorrect';
  let overall = '';
  if (!question) {
    reasoningStatus = hasStepErrors ? (correctSteps.length ? 'wrong_answer_partial_reasoning' : 'incorrect') : 'completely_correct';
    overall = hasStepErrors ? 'Some algebraic transitions contain errors. Review the red annotations.' : 'All verifiable transitions are algebraically consistent.';
  } else if (isFinalCorrect && !hasStepErrors) {
    if (!effectiveSteps.length && question.marks > 1) {
      reasoningStatus = 'correct_answer_wrong_reasoning';
      errorCategories.push('Missing steps');
      overall = 'Your final answer is correct, but intermediate working steps are missing. Show steps for full exam marks.';
    } else if (effectiveSteps.length && !matchesRefPath) {
      reasoningStatus = 'correct_alternative';
      overall = 'Excellent! Your solution uses a valid alternative method and reaches the verified answer.';
    } else {
      reasoningStatus = 'completely_correct';
      overall = 'Completely correct! Both your step-by-step working and final answer are verified.';
    }
  } else if (isFinalCorrect && hasStepErrors) {
    reasoningStatus = 'correct_answer_wrong_reasoning';
    overall = 'Your final answer matches, but an intermediate step has a mathematical error. Review the red highlight.';
  } else if (!isFinalCorrect && correctSteps.length) {
    reasoningStatus = 'wrong_answer_partial_reasoning';
    overall = 'You have valid partial working, but your final answer is not equivalent to the verified answer.';
  } else {
    reasoningStatus = 'incorrect';
    overall = 'Your current solution does not match the verified answer. Review the highlighted step and formula.';
  }

  const maxMarks = question ? question.marks : 0;
  const marksAwarded =
    reasoningStatus === 'completely_correct' || reasoningStatus === 'correct_alternative'
      ? maxMarks
      : reasoningStatus === 'correct_answer_wrong_reasoning'
      ? Number((maxMarks * 0.6).toFixed(2))
      : reasoningStatus === 'wrong_answer_partial_reasoning'
      ? Number((maxMarks * 0.4).toFixed(2))
      : 0;

  return {
    engine_used: 'browser_deterministic_static',
    verification_confidence: finalCheck?.confidence || 'verified',
    reasoning_status: reasoningStatus,
    is_correct: isFinalCorrect && !hasStepErrors && (reasoningStatus === 'completely_correct' || reasoningStatus === 'correct_alternative'),
    is_final_answer_correct: isFinalCorrect,
    marks_awarded: marksAwarded,
    max_marks: maxMarks,
    overall_assessment: overall,
    pedagogical_tip: null,
    correct_steps: correctSteps,
    incorrect_steps: incorrectSteps,
    error_locations: incorrectSteps.map((s) => s.location),
    explanations: incorrectSteps.map((s) => ({ location: s.location, why_incorrect: s.why_incorrect, error_category: s.error_category })),
    corrected_expressions: incorrectSteps.map((s) => ({ location: s.location, original: s.original_expression, corrected: s.corrected_expression })),
    suggested_next_step:
      isFinalCorrect && !hasStepErrors
        ? 'Solution complete! Try a harder difficulty or a Cross Content Area (CCA) problem next.'
        : refSteps.length
        ? `Apply ${refSteps[Math.min(correctSteps.length, refSteps.length - 1)].rule}: ${refSteps[Math.min(correctSteps.length, refSteps.length - 1)].explanation}`
        : 'Double-check signs and substitute your answer back into the original equation.',
    final_verified_answer: question?.correct_answer || effectiveFinal,
    error_categories: Array.from(new Set(errorCategories)),
    ocr_review: ocrReview,
    annotations,
  };
}

export function exportWorkspacePdfClient(ws: WorkspaceDetail) {
  const doc = new jsPDF({ unit: 'pt', format: 'a4' });
  const pageW = doc.internal.pageSize.getWidth();
  let y = 46;

  doc.setFont('helvetica', 'bold');
  doc.setFontSize(14);
  doc.text('YETI MATH LAB - Nepal Grade 9 Optional Mathematics', 40, y);
  y += 18;
  doc.setFont('helvetica', 'normal');
  doc.setFontSize(9);
  doc.text(`Workspace: ${ws.title} | Exported: ${new Date().toISOString().slice(0, 16)} UTC`, 40, y);
  y += 12;
  doc.line(40, y, pageW - 40, y);
  y += 22;

  if (ws.question) {
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(11);
    doc.text(`Question (${ws.question.marks} Marks - ${ws.question.subtopic}):`, 40, y);
    y += 16;
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(10);
    const lines = doc.splitTextToSize(ws.question.prompt_en.replace(/\$/g, ''), pageW - 90);
    doc.text(lines, 44, y);
    y += lines.length * 14 + 12;
  }

  doc.setFont('helvetica', 'bold');
  doc.setFontSize(11);
  doc.text('Typed Solution Steps:', 40, y);
  y += 16;
  doc.setFont('helvetica', 'normal');
  doc.setFontSize(10);
  if (!ws.typed_steps.length) {
    doc.text('(No typed steps recorded)', 46, y);
    y += 16;
  } else {
    ws.typed_steps.forEach((st, idx) => {
      doc.text(`Step ${idx + 1}: ${st.expression}`, 46, y);
      y += 15;
      if (st.explanation) {
        doc.setFontSize(9);
        doc.text(`   Note: ${st.explanation}`, 52, y);
        doc.setFontSize(10);
        y += 13;
      }
    });
  }

  y += 8;
  doc.setFont('helvetica', 'bold');
  doc.text(`Final Answer: ${ws.final_answer || '(blank)'}`, 40, y);

  // Render handwritten canvas strokes onto separate pages
  (ws.canvas_pages || []).forEach((pg) => {
    if (!pg.strokes.length && !pg.objects.length) return;
    doc.addPage();
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(12);
    doc.text(`Handwritten Canvas - ${pg.name}`, 40, 44);
    const fx = 40, fy = 64, fw = pageW - 80, fh = 360;
    doc.setDrawColor(200);
    doc.rect(fx, fy, fw, fh);
    const sx = fw / 860;
    const sy = fh / 520;
    pg.strokes.forEach((st) => {
      if (st.tool === 'eraser' || st.points.length < 4) return;
      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(Math.max(0.7, st.strokeWidth * 0.45));
      for (let i = 0; i < st.points.length - 3; i += 2) {
        doc.line(fx + st.points[i] * sx, fy + st.points[i + 1] * sy, fx + st.points[i + 2] * sx, fy + st.points[i + 3] * sy);
      }
    });
  });

  doc.save(`yeti-math-workspace-${ws.id}.pdf`);
}

export const localBackend = {
  health: async () => ({ status: 'ok', app: 'YETI MATH LAB – Static Browser Edition', version: '1.0.0-static' }),

  getUnits: async (category?: string): Promise<CurriculumUnit[]> => {
    const db = loadDb();
    const units = (seedData.units as any[]).filter((u) => !category || u.category === category);
    return units.map((u) => {
      const chs = (seedData.chapters as any[])
        .filter((c) => c.unit_id === u.id)
        .sort((a, b) => a.order_index - b.order_index)
        .map((c) => {
          const lesIds = (seedData.lessons as any[]).filter((l) => l.chapter_id === c.id).map((l) => l.id);
          const done = lesIds.filter((lid) => db.lessonProgress[lid]?.completed).length;
          return { ...c, lesson_count: lesIds.length, completed_lessons: done, lesson_ids: lesIds };
        });
      return { ...u, chapters: chs };
    });
  },

  getSpecGrid: async () => seedData.spec_grid,

  getCurriculumReport: async () => ({
    spec_grid: seedData.spec_grid,
    report_markdown: seedData.report_markdown,
  }),

  getLesson: async (lessonId: string): Promise<LessonDetail> => {
    const db = loadDb();
    const les = (seedData.lessons as any[]).find((l) => l.id === lessonId);
    if (!les) throw new Error('Lesson not found');
    const ch = (seedData.chapters as any[]).find((c) => c.id === les.chapter_id);
    const prev = db.lessonProgress[lessonId];
    db.lessonProgress[lessonId] = {
      lesson_id: lessonId,
      chapter_id: les.chapter_id,
      completed: prev?.completed || false,
      time_spent_seconds: prev?.time_spent_seconds || 0,
      last_visited_at: nowIso(),
    };
    saveDb(db);
    return {
      ...les,
      chapter_code: ch?.chapter_code || '',
      chapter_title_en: ch?.title_en || '',
      chapter_title_np: ch?.title_np || '',
      completed: db.lessonProgress[lessonId].completed,
      time_spent_seconds: db.lessonProgress[lessonId].time_spent_seconds,
    };
  },

  completeLesson: async (lessonId: string, completed: boolean, timeSpentSeconds = 120) => {
    const db = loadDb();
    const les = (seedData.lessons as any[]).find((l) => l.id === lessonId);
    if (!les) throw new Error('Lesson not found');
    const prev = db.lessonProgress[lessonId];
    db.lessonProgress[lessonId] = {
      lesson_id: lessonId,
      chapter_id: les.chapter_id,
      completed,
      time_spent_seconds: (prev?.time_spent_seconds || 0) + timeSpentSeconds,
      last_visited_at: nowIso(),
    };
    if (completed) {
      db.activities.push({
        activity_date: todayDate(),
        activity_type: 'lesson',
        chapter_id: les.chapter_id,
        duration_seconds: Math.max(60, timeSpentSeconds),
        questions_count: 0,
        correct_count: 0,
      });
    }
    saveDb(db);
    return { lesson_id: lessonId, completed };
  },

  listQuestions: async (params?: { chapter_id?: string; difficulty?: number; question_type?: string }): Promise<Question[]> => {
    const db = loadDb();
    let list = Object.values(allQuestionsMap(db));
    if (params?.chapter_id) list = list.filter((q) => q.chapter_id === params.chapter_id);
    if (params?.difficulty) list = list.filter((q) => q.difficulty === params.difficulty);
    if (params?.question_type && params.question_type !== 'mixed') list = list.filter((q) => q.question_type === params.question_type);
    return list;
  },

  generateQuestions: async (body: { chapter_id?: string | null; difficulty?: number | null; count: number; question_type: string }): Promise<Question[]> => {
    const db = loadDb();
    const gen = generateStaticQuestions(body.chapter_id, body.difficulty, body.count, body.question_type);
    gen.forEach((q) => {
      db.generatedQuestions[q.id] = q;
    });
    saveDb(db);
    return gen;
  },

  verifyExpression: async (body: { student_expression: string; expected_expression: string; verifier_type?: string }) =>
    verifyAnswerStatic(body.student_expression, body.expected_expression, body.verifier_type || 'sympy_expr'),

  verifyStep: async (body: { question_id?: string; step_index: number; previous_expression?: string; current_expression: string }) => {
    const db = loadDb();
    const q = body.question_id ? allQuestionsMap(db)[body.question_id] : null;
    if (q) {
      const fc = verifyAnswerStatic(body.current_expression, q.correct_answer, q.verifier_type, q.accepted_equivalents || []);
      if (fc.is_equivalent) {
        return { step_index: body.step_index, is_valid: true, reached_final: true, feedback: 'Verified! You reached the correct final answer.', error_category: '' };
      }
      for (const rs of q.verified_solution_steps) {
        if (verifyAnswerStatic(body.current_expression, rs.expression, rs.expression.includes('=') ? 'equation' : 'sympy_expr').is_equivalent) {
          return { step_index: body.step_index, is_valid: true, reached_final: false, feedback: `Correct step! Matches rule: ${rs.rule}.`, error_category: '' };
        }
      }
    }
    if (body.previous_expression) {
      const tr = verifyStepTransitionStatic(body.previous_expression, body.current_expression);
      return {
        step_index: body.step_index,
        is_valid: tr.valid === true,
        reached_final: false,
        feedback: tr.reason,
        error_category: tr.error_category || '',
      };
    }
    return { step_index: body.step_index, is_valid: true, reached_final: false, feedback: 'Initial step recorded.', error_category: '' };
  },

  listWorkspaces: async (): Promise<WorkspaceSummary[]> => {
    const db = loadDb();
    return Object.values(db.workspaces)
      .sort((a, b) => b.updated_at.localeCompare(a.updated_at))
      .map((w) => ({
        id: w.id,
        title: w.title,
        question_id: w.question_id,
        chapter_id: w.chapter_id,
        status: w.status,
        page_count: w.canvas_pages.length,
        step_count: w.typed_steps.length,
        final_answer: w.final_answer,
        updated_at: w.updated_at,
        created_at: w.created_at,
      }));
  },

  createWorkspace: async (body: { title?: string; question_id?: string; chapter_id?: string }): Promise<WorkspaceDetail> => {
    const db = loadDb();
    const q = body.question_id ? allQuestionsMap(db)[body.question_id] || null : null;
    const now = nowIso();
    const ws: WorkspaceDetail = {
      id: `ws-${Math.random().toString(36).slice(2, 10)}`,
      title: body.title || (q ? `${q.subtopic.slice(0, 50)} (${q.marks}m)` : 'Untitled Mathematics Notebook'),
      question_id: q?.id || null,
      chapter_id: body.chapter_id || q?.chapter_id || null,
      canvas_pages: defaultPages(),
      typed_steps: [],
      ocr_transcription: [],
      final_answer: '',
      last_inspection: null,
      status: 'in_progress',
      created_at: now,
      updated_at: now,
      annotations: [],
      revisions: [],
      question: q,
    };
    db.workspaces[ws.id] = ws;
    saveDb(db);
    return ws;
  },

  openQuestionWorkspace: async (questionId: string): Promise<WorkspaceDetail> => {
    const db = loadDb();
    const existing = Object.values(db.workspaces).find((w) => w.question_id === questionId);
    if (existing) {
      return { ...existing, question: allQuestionsMap(db)[questionId] || existing.question };
    }
    return localBackend.createWorkspace({ question_id: questionId });
  },

  getWorkspace: async (id: string): Promise<WorkspaceDetail> => {
    const db = loadDb();
    const ws = db.workspaces[id];
    if (!ws) throw new Error('Workspace not found');
    return { ...ws, question: ws.question_id ? allQuestionsMap(db)[ws.question_id] || ws.question : null };
  },

  saveWorkspace: async (id: string, body: Record<string, any>): Promise<WorkspaceDetail> => {
    const db = loadDb();
    const ws = db.workspaces[id];
    if (!ws) throw new Error('Workspace not found');
    if (body.title !== undefined) ws.title = body.title;
    if (body.canvas_pages !== undefined) ws.canvas_pages = body.canvas_pages;
    if (body.typed_steps !== undefined) ws.typed_steps = body.typed_steps;
    if (body.ocr_transcription !== undefined) ws.ocr_transcription = body.ocr_transcription;
    if (body.final_answer !== undefined) ws.final_answer = body.final_answer;
    ws.updated_at = nowIso();
    if (body.create_revision) {
      ws.revisions = [
        {
          id: `rev-${Math.random().toString(36).slice(2, 10)}`,
          revision_number: (ws.revisions[0]?.revision_number || 0) + 1,
          snapshot_type: 'save',
          typed_steps_snapshot: JSON.parse(JSON.stringify(ws.typed_steps)),
          final_answer_snapshot: ws.final_answer,
          inspection_snapshot: ws.last_inspection,
          created_at: nowIso(),
        },
        ...ws.revisions,
      ].slice(0, 20);
    }
    saveDb(db);
    return { ...ws, question: ws.question_id ? allQuestionsMap(db)[ws.question_id] || ws.question : null };
  },

  deleteWorkspace: async (id: string) => {
    const db = loadDb();
    delete db.workspaces[id];
    saveDb(db);
    return { deleted: true };
  },

  inspectWorkspace: async (id: string, body?: { time_taken_seconds?: number; record_attempt?: boolean }): Promise<WorkspaceDetail> => {
    const db = loadDb();
    const ws = db.workspaces[id];
    if (!ws) throw new Error('Workspace not found');
    const q = ws.question_id ? allQuestionsMap(db)[ws.question_id] || ws.question : null;
    const inspection = inspectSolutionStatic(ws, q);
    ws.last_inspection = inspection;
    ws.annotations = inspection.annotations;
    ws.ocr_transcription = inspection.ocr_review;
    ws.status = inspection.is_correct ? 'mastered' : 'checked';
    ws.updated_at = nowIso();
    ws.revisions = [
      {
        id: `rev-${Math.random().toString(36).slice(2, 10)}`,
        revision_number: (ws.revisions[0]?.revision_number || 0) + 1,
        snapshot_type: 'check',
        typed_steps_snapshot: JSON.parse(JSON.stringify(ws.typed_steps)),
        final_answer_snapshot: ws.final_answer,
        inspection_snapshot: inspection,
        created_at: nowIso(),
      },
      ...ws.revisions,
    ].slice(0, 20);

    if (q && body?.record_attempt !== false) {
      const secs = Math.max(5, body?.time_taken_seconds || 30);
      db.attempts.push({
        id: `att-${Math.random().toString(36).slice(2, 10)}`,
        question_id: q.id,
        workspace_id: ws.id,
        chapter_id: q.chapter_id,
        subtopic: q.subtopic,
        student_answer: ws.final_answer,
        is_correct: inspection.is_correct,
        reasoning_status: inspection.reasoning_status,
        marks_awarded: inspection.marks_awarded,
        max_marks: inspection.max_marks,
        time_taken_seconds: secs,
        error_categories: inspection.error_categories,
        created_at: nowIso(),
      });
      db.activities.push({
        activity_date: todayDate(),
        activity_type: 'workspace',
        chapter_id: q.chapter_id,
        duration_seconds: secs,
        questions_count: 1,
        correct_count: inspection.is_correct ? 1 : 0,
      });

      if (!inspection.is_correct) {
        const existingM = db.mistakes.find((m) => m.question_id === q.id && !m.resolved);
        const cat = inspection.error_categories[0] || 'Calculation errors';
        if (existingM) {
          existingM.previous_attempts += 1;
          existingM.student_answer = ws.final_answer || '(blank)';
          existingM.incorrect_working = ws.typed_steps;
          existingM.error_category = cat;
          existingM.explanation = inspection.overall_assessment;
          existingM.updated_at = nowIso();
        } else {
          db.mistakes.unshift({
            id: `mst-${Math.random().toString(36).slice(2, 10)}`,
            question_id: q.id,
            workspace_id: ws.id,
            chapter_id: q.chapter_id,
            subtopic: q.subtopic,
            original_question: q.prompt_en,
            student_answer: ws.final_answer || '(blank)',
            incorrect_working: ws.typed_steps,
            correct_working: q.verified_solution_steps,
            explanation: inspection.overall_assessment,
            error_category: cat,
            previous_attempts: 1,
            resolved: false,
            created_at: nowIso(),
            updated_at: nowIso(),
          });
        }
      } else {
        db.mistakes.forEach((m) => {
          if (m.question_id === q.id && !m.resolved) {
            m.resolved = true;
            m.updated_at = nowIso();
          }
        });
      }
    }
    saveDb(db);
    return { ...ws, question: q };
  },

  updateAnnotation: async (workspaceId: string, annotationId: string, body: { status: string; student_edited_expression?: string }): Promise<WorkspaceDetail> => {
    const db = loadDb();
    const ws = db.workspaces[workspaceId];
    if (!ws) throw new Error('Workspace not found');
    const ann = ws.annotations.find((a) => a.id === annotationId);
    if (!ann) throw new Error('Annotation not found');
    ann.status = body.status as any;
    if (body.student_edited_expression !== undefined) ann.student_edited_expression = body.student_edited_expression;

    if (body.status === 'accepted') {
      ws.revisions = [
        {
          id: `rev-${Math.random().toString(36).slice(2, 10)}`,
          revision_number: (ws.revisions[0]?.revision_number || 0) + 1,
          snapshot_type: 'accept_correction',
          typed_steps_snapshot: JSON.parse(JSON.stringify(ws.typed_steps)),
          final_answer_snapshot: ws.final_answer,
          inspection_snapshot: ws.last_inspection,
          created_at: nowIso(),
        },
        ...ws.revisions,
      ].slice(0, 20);
      const rep = (body.student_edited_expression || ann.suggested_expression || '').trim();
      if (rep) {
        ws.typed_steps = ws.typed_steps.map((s) => (s.id === ann.target_id ? { ...s, expression: rep, equation_latex: rep } : s));
        if (ann.target_id === 'final_answer') ws.final_answer = rep;
      }
      ws.updated_at = nowIso();
    }
    saveDb(db);
    return { ...ws, question: ws.question_id ? allQuestionsMap(db)[ws.question_id] || ws.question : null };
  },

  startPractice: async (body: { mode: string; chapter_id?: string | null; difficulty?: number | null; count: number; question_type: string; time_limit_seconds?: number | null }) => {
    const db = loadDb();
    let targetCh = body.chapter_id;
    if (body.mode === 'weakness' && !targetCh) {
      const openM = db.mistakes.find((m) => !m.resolved);
      if (openM) targetCh = openM.chapter_id;
    }
    const qs = await localBackend.generateQuestions({
      chapter_id: targetCh,
      difficulty: body.difficulty,
      count: body.count,
      question_type: body.question_type,
    });
    const maxMarks = qs.reduce((s, q) => s + q.marks, 0);
    const session = {
      id: `prac-${Math.random().toString(36).slice(2, 10)}`,
      mode: body.mode,
      chapter_id: targetCh || null,
      total_questions: qs.length,
      correct_count: 0,
      score_marks: 0,
      max_marks: maxMarks,
      time_limit_seconds: body.time_limit_seconds ?? (body.mode === 'timed' ? qs.length * 180 : null),
      status: 'active',
      started_at: nowIso(),
    };
    db.practiceSessions.unshift(session);
    saveDb(db);
    return {
      session_id: session.id,
      mode: session.mode,
      total_questions: session.total_questions,
      max_marks: session.max_marks,
      time_limit_seconds: session.time_limit_seconds,
      questions: qs,
    };
  },

  submitPractice: async (sessionId: string, body: { question_id: string; student_answer: string; typed_steps?: any[]; time_taken_seconds?: number }) => {
    const db = loadDb();
    const q = allQuestionsMap(db)[body.question_id];
    if (!q) throw new Error('Question not found');
    const v = verifyAnswerStatic(body.student_answer, q.correct_answer, q.verifier_type, q.accepted_equivalents || []);
    const secs = Math.max(5, body.time_taken_seconds || 20);
    db.attempts.push({
      id: `att-${Math.random().toString(36).slice(2, 10)}`,
      session_id: sessionId,
      question_id: q.id,
      chapter_id: q.chapter_id,
      subtopic: q.subtopic,
      student_answer: body.student_answer,
      is_correct: v.is_equivalent,
      reasoning_status: v.is_equivalent ? 'completely_correct' : 'incorrect',
      marks_awarded: v.is_equivalent ? q.marks : 0,
      max_marks: q.marks,
      time_taken_seconds: secs,
      error_categories: !v.is_equivalent && v.error_category ? [v.error_category] : [],
      created_at: nowIso(),
    });
    const sess = db.practiceSessions.find((s) => s.id === sessionId);
    if (sess && v.is_equivalent) {
      sess.correct_count += 1;
      sess.score_marks += q.marks;
    }
    db.activities.push({
      activity_date: todayDate(),
      activity_type: 'practice',
      chapter_id: q.chapter_id,
      duration_seconds: secs,
      questions_count: 1,
      correct_count: v.is_equivalent ? 1 : 0,
    });
    if (!v.is_equivalent) {
      db.mistakes.unshift({
        id: `mst-${Math.random().toString(36).slice(2, 10)}`,
        question_id: q.id,
        workspace_id: null,
        chapter_id: q.chapter_id,
        subtopic: q.subtopic,
        original_question: q.prompt_en,
        student_answer: body.student_answer || '(blank)',
        incorrect_working: body.typed_steps || [],
        correct_working: q.verified_solution_steps,
        explanation: v.details,
        error_category: v.error_category || 'Calculation errors',
        previous_attempts: 1,
        resolved: false,
        created_at: nowIso(),
        updated_at: nowIso(),
      });
    }
    saveDb(db);
    return {
      is_correct: v.is_equivalent,
      correct_answer: q.correct_answer,
      verified_solution_steps: q.verified_solution_steps,
      inspection: { overall_assessment: v.details, is_correct: v.is_equivalent },
    };
  },

  startExam: async () => {
    const db = loadDb();
    const curated = seedData.questions as unknown as Question[];
    const obj = curated.filter((q) => q.exam_group === 'OBJ').slice(0, 11);
    const wca = curated.filter((q) => q.exam_group === 'WCA').slice(0, 12);
    const cca = curated.filter((q) => q.exam_group === 'CCA').slice(0, 4);
    const groups = [
      { group: 'A', title: 'Group A: Objective Questions (11 × 1 = 11 Marks)', questions: obj },
      { group: 'B', title: 'Group B: Within Content Area – WCA (12 Questions = 40 Marks)', questions: wca },
      { group: 'C', title: 'Group C: Cross Content Area – CCA (4 Questions = 24 Marks)', questions: cca },
    ];
    const exam = {
      id: `exam-${Math.random().toString(36).slice(2, 10)}`,
      title: 'Grade 9 Optional Mathematics Examination (CDC 2082/04/16 Spec Grid)',
      spec_grid_version: 'CDC 2082/04/16 (75 Marks, 3 Hours)',
      full_marks: 75,
      time_limit_minutes: 180,
      groups,
      marks_obtained: null,
      percentage: null,
      status: 'in_progress',
      started_at: nowIso(),
    };
    db.exams.unshift(exam);
    saveDb(db);
    return exam;
  },

  listExams: async () => loadDb().exams,

  submitExam: async (examId: string, body: { responses: Record<string, any>; elapsed_seconds: number }) => {
    const db = loadDb();
    const exam = db.exams.find((e) => e.id === examId);
    if (!exam) throw new Error('Exam not found');
    let obtained = 0;
    let total = 0;
    const report: any[] = [];
    for (const grp of exam.groups) {
      for (const q of grp.questions) {
        total += q.marks;
        const ans = (body.responses[q.id]?.answer || '').trim();
        const v = verifyAnswerStatic(ans, q.correct_answer, q.verifier_type, q.accepted_equivalents || []);
        const awarded = v.is_equivalent ? q.marks : 0;
        obtained += awarded;
        report.push({
          question_id: q.id,
          group: grp.group,
          chapter_id: q.chapter_id,
          subtopic: q.subtopic,
          student_answer: ans,
          correct_answer: q.correct_answer,
          is_correct: v.is_equivalent,
          marks_awarded: awarded,
          max_marks: q.marks,
          details: v.details,
        });
        db.attempts.push({
          id: `att-${Math.random().toString(36).slice(2, 10)}`,
          question_id: q.id,
          chapter_id: q.chapter_id,
          subtopic: q.subtopic,
          student_answer: ans,
          is_correct: v.is_equivalent,
          marks_awarded: awarded,
          max_marks: q.marks,
          time_taken_seconds: Math.max(5, Math.round((body.elapsed_seconds || 180) / 27)),
          error_categories: v.is_equivalent ? [] : [v.error_category || 'Calculation errors'],
          created_at: nowIso(),
        });
      }
    }
    exam.marks_obtained = obtained;
    exam.percentage = Number(((obtained / Math.max(1, total)) * 100).toFixed(1));
    exam.grading_report = report;
    exam.status = 'submitted';
    exam.submitted_at = nowIso();
    saveDb(db);
    return exam;
  },

  getMistakes: async (params?: { chapter_id?: string; error_category?: string; include_resolved?: boolean }): Promise<MistakeNotebookData> => {
    const db = loadDb();
    const chMap = Object.fromEntries((seedData.chapters as any[]).map((c) => [c.id, c]));
    let entries = db.mistakes.map((m) => ({
      ...m,
      chapter_title: chMap[m.chapter_id] ? `${chMap[m.chapter_id].chapter_code} ${chMap[m.chapter_id].title_en}` : m.chapter_id,
    }));
    if (params?.chapter_id) entries = entries.filter((e) => e.chapter_id === params.chapter_id);
    if (params?.error_category) entries = entries.filter((e) => e.error_category === params.error_category);
    if (params?.include_resolved === false) entries = entries.filter((e) => !e.resolved);

    const open = entries.filter((e) => !e.resolved);
    const catCounts: Record<string, number> = {};
    const chCounts: Record<string, number> = {};
    open.forEach((e) => {
      catCounts[e.error_category] = (catCounts[e.error_category] || 0) + 1;
      chCounts[e.chapter_id] = (chCounts[e.chapter_id] || 0) + 1;
    });
    const alerts: any[] = [];
    Object.entries(catCounts).forEach(([cat, count]) => {
      if (count >= 2) alerts.push({ type: 'error_category', label: cat, count, recommendation: `Recurring '${cat}' (${count} open mistakes). Launch Weakness Practice.` });
    });
    Object.entries(chCounts).forEach(([cid, count]) => {
      if (count >= 2) alerts.push({ type: 'chapter', chapter_id: cid, label: chMap[cid]?.title_en || cid, count, recommendation: `Review worked examples in ${chMap[cid]?.title_en || cid}.` });
    });
    return { total_open: open.length, total_all: entries.length, category_breakdown: catCounts, recurring_alerts: alerts, entries };
  },

  toggleMistakeResolved: async (id: string, resolved: boolean) => {
    const db = loadDb();
    const m = db.mistakes.find((x) => x.id === id);
    if (m) {
      m.resolved = resolved;
      m.updated_at = nowIso();
      saveDb(db);
    }
    return { id, resolved };
  },

  getDashboard: async (): Promise<DashboardAnalytics> => {
    const db = loadDb();
    const g9Chapters = (seedData.chapters as any[]).filter((c) => c.category === 'official_g9').sort((a, b) => a.order_index - b.order_index);
    const totalAtt = db.attempts.length;
    const totalCorr = db.attempts.filter((a) => a.is_correct).length;
    const acc = totalAtt ? Number(((totalCorr / totalAtt) * 100).toFixed(1)) : 0;
    const avgTime = totalAtt ? Number((db.attempts.reduce((s, a) => s + (a.time_taken_seconds || 0), 0) / totalAtt).toFixed(1)) : 0;

    let completedChapters = 0;
    let masteredChapters = 0;
    const weakConcepts: any[] = [];
    let recommendedNext: any = null;

    const chapterMastery = g9Chapters.map((ch) => {
      const chLessons = (seedData.lessons as any[]).filter((l) => l.chapter_id === ch.id);
      const doneCount = chLessons.filter((l) => db.lessonProgress[l.id]?.completed).length;
      const doneFlag = chLessons.length > 0 && doneCount === chLessons.length;
      if (doneFlag) completedChapters++;

      const chAtts = db.attempts.filter((a) => a.chapter_id === ch.id);
      const chCorr = chAtts.filter((a) => a.is_correct).length;
      const chAcc = chAtts.length ? Number(((chCorr / chAtts.length) * 100).toFixed(1)) : 0;
      const masteryScore = Number((chAcc * Math.min(1, chAtts.length / 3)).toFixed(1));
      const isMastered = chAtts.length >= 3 && chAcc >= 80;
      if (isMastered) masteredChapters++;

      if (chAtts.length > 0 && chAcc < 70) {
        weakConcepts.push({
          chapter_id: ch.id,
          chapter_code: ch.chapter_code,
          title_en: ch.title_en,
          accuracy_pct: chAcc,
          attempts: chAtts.length,
          open_mistakes: db.mistakes.filter((m) => !m.resolved && m.chapter_id === ch.id).length,
        });
      }
      if (!recommendedNext && !doneFlag && chLessons[0]) {
        recommendedNext = {
          type: 'lesson',
          chapter_id: ch.id,
          chapter_code: ch.chapter_code,
          chapter_title: ch.title_en,
          lesson_id: chLessons[0].id,
          lesson_title: chLessons[0].title_en,
          reason: `Next uncompleted official Grade 9 chapter (${ch.chapter_code} ${ch.title_en}).`,
        };
      }
      return {
        chapter_id: ch.id,
        chapter_code: ch.chapter_code,
        title_en: ch.title_en,
        title_np: ch.title_np,
        unit_id: ch.unit_id,
        lessons_completed: doneCount,
        lessons_total: chLessons.length,
        lesson_completed: doneFlag,
        questions_attempted: chAtts.length,
        questions_correct: chCorr,
        accuracy_pct: chAcc,
        mastery_score: masteryScore,
        is_mastered: isMastered,
        first_lesson_id: chLessons[0]?.id || null,
      };
    });

    const daily: Record<string, { date: string; minutes: number; questions: number; correct: number }> = {};
    for (let offset = 13; offset >= 0; offset--) {
      const d = new Date(Date.now() - offset * 86400000).toISOString().slice(0, 10);
      daily[d] = { date: d, minutes: 0, questions: 0, correct: 0 };
    }
    db.activities.forEach((act) => {
      if (daily[act.activity_date]) {
        daily[act.activity_date].minutes += Number((act.duration_seconds / 60).toFixed(1));
        daily[act.activity_date].questions += act.questions_count;
        daily[act.activity_date].correct += act.correct_count;
      }
    });

    const errCounts: Record<string, number> = {};
    db.mistakes.filter((m) => !m.resolved).forEach((m) => {
      errCounts[m.error_category] = (errCounts[m.error_category] || 0) + 1;
    });

    const firstLesson = (seedData.lessons as any[])[0];
    const lastVisited = Object.values(db.lessonProgress).sort((a, b) => b.last_visited_at.localeCompare(a.last_visited_at))[0];
    const contLes = lastVisited ? (seedData.lessons as any[]).find((l) => l.id === lastVisited.lesson_id) : firstLesson;

    const overallMastery = Number((chapterMastery.reduce((s, c) => s + c.mastery_score, 0) / Math.max(1, g9Chapters.length)).toFixed(1));

    return {
      summary: {
        overall_mastery_pct: overallMastery,
        total_chapters: g9Chapters.length,
        completed_chapters: completedChapters,
        pending_chapters: g9Chapters.length - completedChapters,
        mastered_chapters: masteredChapters,
        questions_attempted: totalAtt,
        questions_correct: totalCorr,
        accuracy_pct: acc,
        avg_solving_time_seconds: avgTime,
        open_mistakes: db.mistakes.filter((m) => !m.resolved).length,
        exams_completed: db.exams.filter((e) => e.status === 'submitted').length,
      },
      chapter_mastery: chapterMastery,
      weak_concepts: weakConcepts,
      error_categories: errCounts,
      daily_activity: Object.values(daily),
      improvement_over_time: [],
      recent_sessions: db.practiceSessions.slice(0, 6),
      exam_scores: db.exams.filter((e) => e.status === 'submitted'),
      recommended_next: recommendedNext,
      continue_lesson: contLes ? { lesson_id: contLes.id, chapter_id: contLes.chapter_id, title_en: contLes.title_en } : null,
    };
  },

  getSettings: async () => {
    const db = loadDb();
    return {
      preferences: db.preferences,
      ai_provider: {
        active_provider: 'deterministic',
        mode: 'static_browser_local',
        configured: true,
        model: 'browser-deterministic-math-v1',
        vision_ocr_available: false,
        notice: 'Running in 100% Static Browser Edition (Hugging Face Static Space). All verification, handwriting, progress, and PDF exports run directly in your browser with zero backend required.',
      },
      privacy_notice: 'In Static Mode, all handwritten notebooks, revisions, progress, and mistakes are stored privately inside your own browser (localStorage). Use Export Study Data (JSON) to move or back up your study history across devices.',
    };
  },

  updateSettings: async (body: Record<string, any>) => {
    const db = loadDb();
    db.preferences = { ...db.preferences, ...body };
    saveDb(db);
    return localBackend.getSettings();
  },

  exportData: async () => {
    const db = loadDb();
    return {
      schema_version: '1.0',
      exported_at: nowIso(),
      preferences: db.preferences,
      lesson_progress: Object.values(db.lessonProgress),
      workspaces: Object.values(db.workspaces),
      attempts: db.attempts,
      mistakes: db.mistakes,
      exams: db.exams,
    };
  },

  importData: async (payload: Record<string, any>) => {
    if (!payload || !payload.schema_version) throw new Error('Invalid backup JSON');
    const db = loadDb();
    if (payload.preferences) db.preferences = { ...db.preferences, ...payload.preferences };
    let lpCount = 0;
    for (const lp of payload.lesson_progress || []) {
      if (lp.lesson_id) {
        db.lessonProgress[lp.lesson_id] = { ...lp, last_visited_at: nowIso() };
        lpCount++;
      }
    }
    let wsCount = 0;
    for (const ws of payload.workspaces || []) {
      if (ws.id) {
        db.workspaces[ws.id] = ws;
        wsCount++;
      }
    }
    saveDb(db);
    return { restored: true, counts: { lesson_progress: lpCount, workspaces: wsCount } };
  },

  deletePersonalData: async () => {
    localStorage.removeItem(STORAGE_KEY);
    return { cleared: true, message: 'All personal study history, workspaces, and mistakes have been cleared from browser storage.' };
  },
};
