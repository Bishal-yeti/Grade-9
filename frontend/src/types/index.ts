export type NavSection =
  | 'dashboard'
  | 'curriculum'
  | 'learn'
  | 'practice'
  | 'workspace'
  | 'examination'
  | 'progress'
  | 'mistakes'
  | 'resources'
  | 'settings';

export interface ChapterSummary {
  id: string;
  unit_id: string;
  order_index: number;
  chapter_code: string;
  title_en: string;
  title_np: string;
  category: 'official_g9' | 'official_g10' | 'enrichment';
  subtopics: string[];
  learning_objectives: string[];
  prerequisites: string[];
  assessment_categories: string[];
  official_source: string;
  source_year: string;
  summary: string;
  lesson_count: number;
  completed_lessons: number;
  lesson_ids: string[];
}

export interface CurriculumUnit {
  id: string;
  grade: string;
  category: 'official_g9' | 'official_g10' | 'enrichment';
  subject: string;
  unit_number: number;
  title_en: string;
  title_np: string;
  working_hours: number;
  exam_marks_total: number;
  exam_marks_obj: number;
  exam_marks_wca: number;
  exam_marks_cca: number;
  textbook_start_page: number | null;
  official_source: string;
  source_year: string;
  description: string;
  chapters: ChapterSummary[];
}

export interface LessonDetail {
  id: string;
  chapter_id: string;
  chapter_code: string;
  chapter_title_en: string;
  chapter_title_np: string;
  order_index: number;
  subtopic_name: string;
  title_en: string;
  title_np: string;
  introduction: string;
  learning_objectives: string[];
  prerequisites: string[];
  basics_explanation: Array<{
    heading: string;
    body: string;
    rule_note: string;
    nepali_term: string;
  }>;
  definitions: Array<{
    term_en: string;
    term_np: string;
    definition: string;
    latex: string;
  }>;
  formulas: Array<{
    name: string;
    latex: string;
    when_to_use: string;
  }>;
  worked_examples: Array<{
    title: string;
    problem: string;
    steps: Array<{
      action: string;
      expression: string;
      why: string;
      rule: string;
    }>;
    verification: string;
    final_answer: string;
  }>;
  visual_config: Record<string, any> | null;
  common_mistakes: Array<{
    mistake: string;
    why_wrong: string;
    correction: string;
  }>;
  practice_questions: Array<{
    prompt: string;
    answer: string;
  }>;
  revision_summary: string[];
  nepali_glossary: Array<{
    en: string;
    np: string;
    pronunciation: string;
  }>;
  official_source: string;
  source_year: string;
  completed: boolean;
  time_spent_seconds: number;
}

export interface Question {
  id: string;
  chapter_id: string;
  unit_id: string;
  subtopic: string;
  difficulty: number;
  difficulty_label: string;
  question_type: string;
  cognitive_level: string;
  exam_group: string;
  marks: number;
  prompt_en: string;
  prompt_np: string;
  prompt_latex: string;
  options: string[] | null;
  correct_answer: string;
  accepted_equivalents?: string[];
  verifier_type: string;
  verified_solution_steps: Array<{
    step: number;
    expression: string;
    rule: string;
    explanation: string;
  }>;
  hints: string[];
  relevant_formulas: Array<{ name: string; latex: string }>;
  explanation: string;
  is_generated: boolean;
  is_verified: boolean;
  official_source: string;
}

export interface CanvasStroke {
  id: string;
  tool: 'pen' | 'eraser';
  color: string;
  strokeWidth: number;
  points: number[];
}

export interface CanvasObject {
  id: string;
  type: 'text' | 'rect' | 'line';
  x: number;
  y: number;
  width?: number;
  height?: number;
  text?: string;
  color: string;
  fontSize?: number;
}

export interface CanvasPage {
  page_id: string;
  name: string;
  paper_style: 'grid' | 'ruled' | 'blank';
  strokes: CanvasStroke[];
  objects: CanvasObject[];
}

export interface TypedStep {
  id: string;
  order: number;
  expression: string;
  equation_latex: string;
  explanation: string;
}

export interface OcrReviewItem {
  page_id: string;
  stroke_count?: number;
  raw_text: string;
  student_edited_text: string;
  confidence: number;
  uncertain: boolean;
  note?: string;
}

export interface CorrectionAnnotation {
  id: string;
  workspace_id: string;
  target_type: 'step' | 'canvas';
  target_id: string;
  severity: 'correct' | 'error' | 'warning' | 'hint';
  error_category: string;
  original_expression: string;
  suggested_expression: string;
  comment: string;
  bbox?: {
    x: number;
    y: number;
    width: number;
    height: number;
    arrow_from_x?: number;
    arrow_from_y?: number;
  } | null;
  status: 'pending' | 'accepted' | 'rejected' | 'edited';
  student_edited_expression?: string | null;
  created_at: string;
}

export interface SolutionRevision {
  id: string;
  revision_number: number;
  snapshot_type: string;
  typed_steps_snapshot: TypedStep[];
  final_answer_snapshot: string;
  inspection_snapshot: Record<string, any> | null;
  created_at: string;
}

export interface WorkspaceDetail {
  id: string;
  title: string;
  question_id: string | null;
  chapter_id: string | null;
  canvas_pages: CanvasPage[];
  typed_steps: TypedStep[];
  ocr_transcription: OcrReviewItem[];
  final_answer: string;
  last_inspection: Record<string, any> | null;
  status: string;
  created_at: string;
  updated_at: string;
  annotations: CorrectionAnnotation[];
  revisions: SolutionRevision[];
  question: Question | null;
}

export interface WorkspaceSummary {
  id: string;
  title: string;
  question_id: string | null;
  chapter_id: string | null;
  status: string;
  page_count: number;
  step_count: number;
  final_answer: string;
  updated_at: string;
  created_at: string;
}

export interface DashboardAnalytics {
  summary: {
    overall_mastery_pct: number;
    total_chapters: number;
    completed_chapters: number;
    pending_chapters: number;
    mastered_chapters: number;
    questions_attempted: number;
    questions_correct: number;
    accuracy_pct: number;
    avg_solving_time_seconds: number;
    open_mistakes: number;
    exams_completed: number;
  };
  chapter_mastery: Array<{
    chapter_id: string;
    chapter_code: string;
    title_en: string;
    title_np: string;
    unit_id: string;
    lessons_completed: number;
    lessons_total: number;
    lesson_completed: boolean;
    questions_attempted: number;
    questions_correct: number;
    accuracy_pct: number;
    mastery_score: number;
    is_mastered: boolean;
    first_lesson_id: string | null;
  }>;
  weak_concepts: Array<{
    chapter_id: string;
    chapter_code: string;
    title_en: string;
    accuracy_pct: number;
    attempts: number;
    open_mistakes: number;
  }>;
  error_categories: Record<string, number>;
  daily_activity: Array<{
    date: string;
    minutes: number;
    questions: number;
    correct: number;
  }>;
  improvement_over_time: Array<{
    date: string;
    attempts: number;
    accuracy_pct: number;
  }>;
  recent_sessions: Array<{
    id: string;
    mode: string;
    chapter_id: string | null;
    total_questions: number;
    correct_count: number;
    score_marks: number;
    max_marks: number;
    status: string;
    started_at: string;
  }>;
  exam_scores: Array<{
    id: string;
    title: string;
    marks_obtained: number;
    full_marks: number;
    percentage: number;
    submitted_at: string;
  }>;
  recommended_next: {
    type: string;
    chapter_id: string;
    chapter_code: string;
    chapter_title: string;
    lesson_id: string | null;
    lesson_title: string;
    reason: string;
  } | null;
  continue_lesson: {
    lesson_id: string;
    chapter_id: string;
    title_en: string;
  } | null;
}

export interface MistakeNotebookData {
  total_open: number;
  total_all: number;
  category_breakdown: Record<string, number>;
  recurring_alerts: Array<{
    type: string;
    chapter_id?: string;
    label: string;
    count: number;
    recommendation: string;
  }>;
  entries: Array<{
    id: string;
    question_id: string;
    workspace_id: string | null;
    chapter_id: string;
    chapter_title: string;
    subtopic: string;
    original_question: string;
    student_answer: string;
    incorrect_working: TypedStep[];
    correct_working: Array<{ step: number; expression: string; rule: string; explanation: string }>;
    explanation: string;
    error_category: string;
    previous_attempts: number;
    resolved: boolean;
    created_at: string;
    updated_at: string;
  }>;
}
