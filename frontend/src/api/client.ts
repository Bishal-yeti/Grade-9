import type {
  CurriculumUnit,
  DashboardAnalytics,
  LessonDetail,
  MistakeNotebookData,
  Question,
  WorkspaceDetail,
  WorkspaceSummary,
} from '../types';
import { exportWorkspacePdfClient, localBackend } from '../staticEngine/localBackend';

const BASE = '';
export const IS_STATIC_MODE = import.meta.env.VITE_STATIC_MODE === 'true';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options?.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed (${res.status})`);
  }
  return res.json();
}

const serverApi = {
  health: () => request<{ status: string; app: string; version: string }>('/api/health'),
  getUnits: (category?: string) =>
    request<CurriculumUnit[]>(`/api/curriculum/units${category ? `?category=${encodeURIComponent(category)}` : ''}`),
  getSpecGrid: () => request<Record<string, any>>('/api/curriculum/spec-grid'),
  getCurriculumReport: () =>
    request<{ spec_grid: Record<string, any>; report_markdown: string }>('/api/curriculum/report'),
  getLesson: (lessonId: string) => request<LessonDetail>(`/api/curriculum/lessons/${lessonId}`),
  completeLesson: (lessonId: string, completed: boolean, timeSpentSeconds = 120) =>
    request<{ lesson_id: string; completed: boolean }>(`/api/curriculum/lessons/${lessonId}/complete`, {
      method: 'POST',
      body: JSON.stringify({ completed, time_spent_seconds: timeSpentSeconds }),
    }),
  listQuestions: (params?: { chapter_id?: string; difficulty?: number; question_type?: string }) => {
    const qs = new URLSearchParams();
    if (params?.chapter_id) qs.set('chapter_id', params.chapter_id);
    if (params?.difficulty) qs.set('difficulty', String(params.difficulty));
    if (params?.question_type && params.question_type !== 'mixed') qs.set('question_type', params.question_type);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<Question[]>(`/api/questions${suffix}`);
  },
  generateQuestions: (body: {
    chapter_id?: string | null;
    subtopic?: string | null;
    difficulty?: number | null;
    count: number;
    question_type: string;
    practice_mode?: string;
  }) =>
    request<Question[]>('/api/questions/generate', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  verifyExpression: (body: {
    student_expression: string;
    expected_expression: string;
    verifier_type?: string;
  }) =>
    request<{
      is_equivalent: boolean;
      confidence: string;
      verifier_used: string;
      details: string;
      error_category: string;
    }>('/api/questions/verify', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  verifyStep: (body: {
    question_id?: string;
    step_index: number;
    previous_expression?: string;
    current_expression: string;
  }) =>
    request<{
      step_index: number;
      is_valid: boolean;
      reached_final: boolean;
      feedback: string;
      error_category: string;
    }>('/api/questions/verify-step', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  listWorkspaces: () => request<WorkspaceSummary[]>('/api/workspaces'),
  createWorkspace: (body: { title?: string; question_id?: string; chapter_id?: string }) =>
    request<WorkspaceDetail>('/api/workspaces', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  openQuestionWorkspace: (questionId: string) =>
    request<WorkspaceDetail>(`/api/workspaces/for-question/${questionId}`, { method: 'POST' }),
  getWorkspace: (id: string) => request<WorkspaceDetail>(`/api/workspaces/${id}`),
  saveWorkspace: (id: string, body: Record<string, any>) =>
    request<WorkspaceDetail>(`/api/workspaces/${id}`, {
      method: 'PUT',
      body: JSON.stringify(body),
    }),
  deleteWorkspace: (id: string) =>
    request<{ deleted: boolean }>(`/api/workspaces/${id}`, { method: 'DELETE' }),
  inspectWorkspace: (id: string, body?: { time_taken_seconds?: number; record_attempt?: boolean }) =>
    request<WorkspaceDetail>(`/api/workspaces/${id}/inspect`, {
      method: 'POST',
      body: JSON.stringify(body || { time_taken_seconds: 30, record_attempt: true }),
    }),
  updateAnnotation: (
    workspaceId: string,
    annotationId: string,
    body: { status: string; student_edited_expression?: string }
  ) =>
    request<WorkspaceDetail>(`/api/workspaces/${workspaceId}/annotations/${annotationId}`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    }),
  startPractice: (body: {
    mode: string;
    chapter_id?: string | null;
    difficulty?: number | null;
    count: number;
    question_type: string;
    time_limit_seconds?: number | null;
  }) =>
    request<{
      session_id: string;
      mode: string;
      total_questions: number;
      max_marks: number;
      time_limit_seconds: number | null;
      questions: Question[];
    }>('/api/practice/start', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  submitPractice: (
    sessionId: string,
    body: {
      question_id: string;
      student_answer: string;
      typed_steps?: any[];
      workspace_id?: string | null;
      time_taken_seconds?: number;
    }
  ) =>
    request<Record<string, any>>(`/api/practice/${sessionId}/submit`, {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  startExam: () => request<Record<string, any>>('/api/exams/start', { method: 'POST' }),
  listExams: () => request<any[]>('/api/exams'),
  submitExam: (examId: string, body: { responses: Record<string, any>; elapsed_seconds: number }) =>
    request<Record<string, any>>(`/api/exams/${examId}/submit`, {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  getMistakes: (params?: { chapter_id?: string; error_category?: string; include_resolved?: boolean }) => {
    const qs = new URLSearchParams();
    if (params?.chapter_id) qs.set('chapter_id', params.chapter_id);
    if (params?.error_category) qs.set('error_category', params.error_category);
    if (params?.include_resolved === false) qs.set('include_resolved', 'false');
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<MistakeNotebookData>(`/api/mistakes${suffix}`);
  },
  toggleMistakeResolved: (id: string, resolved: boolean) =>
    request<{ id: string; resolved: boolean }>(`/api/mistakes/${id}/resolve`, {
      method: 'PATCH',
      body: JSON.stringify({ resolved }),
    }),
  getDashboard: () => request<DashboardAnalytics>('/api/progress/dashboard'),
  getSettings: () => request<Record<string, any>>('/api/settings'),
  updateSettings: (body: Record<string, any>) =>
    request<Record<string, any>>('/api/settings', {
      method: 'PUT',
      body: JSON.stringify(body),
    }),
  exportData: () => request<Record<string, any>>('/api/settings/export-data'),
  importData: (payload: Record<string, any>) =>
    request<{ restored: boolean; counts: Record<string, number> }>('/api/settings/import-data', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  deletePersonalData: () => request<{ cleared: boolean; message: string }>('/api/settings/personal-data', { method: 'DELETE' }),
};

export const api = {
  ...(IS_STATIC_MODE ? localBackend : serverApi),
  workspacePdfUrl: (workspaceId: string) => `/api/workspaces/${workspaceId}/export-pdf`,
  downloadWorkspacePdf: (ws: WorkspaceDetail) => {
    if (IS_STATIC_MODE) {
      exportWorkspacePdfClient(ws);
    } else {
      window.open(`/api/workspaces/${ws.id}/export-pdf`, '_blank');
    }
  },
};
