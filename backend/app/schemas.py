from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


# --- Curriculum & Lessons ---

class ChapterSummary(BaseModel):
    id: str
    unit_id: str
    order_index: int
    chapter_code: str
    title_en: str
    title_np: str
    category: str
    subtopics: list[str]
    learning_objectives: list[str]
    prerequisites: list[str]
    assessment_categories: list[str]
    official_source: str
    source_year: str
    summary: str
    lesson_count: int = 0
    completed_lessons: int = 0


class UnitOut(BaseModel):
    id: str
    grade: str
    category: str
    subject: str
    unit_number: int
    title_en: str
    title_np: str
    working_hours: int
    exam_marks_total: int
    exam_marks_obj: int
    exam_marks_wca: int
    exam_marks_cca: int
    textbook_start_page: int | None
    official_source: str
    source_year: str
    description: str
    chapters: list[ChapterSummary] = Field(default_factory=list)


class LessonOut(BaseModel):
    id: str
    chapter_id: str
    order_index: int
    subtopic_name: str
    title_en: str
    title_np: str
    introduction: str
    learning_objectives: list[str]
    prerequisites: list[str]
    basics_explanation: list[dict[str, Any]]
    definitions: list[dict[str, Any]]
    formulas: list[dict[str, Any]]
    worked_examples: list[dict[str, Any]]
    visual_config: dict[str, Any] | None = None
    common_mistakes: list[dict[str, Any]]
    practice_questions: list[dict[str, Any]]
    revision_summary: list[str]
    nepali_glossary: list[dict[str, Any]]
    official_source: str
    source_year: str
    completed: bool = False
    time_spent_seconds: int = 0


class LessonCompleteRequest(BaseModel):
    completed: bool = True
    time_spent_seconds: int = 0


# --- Questions & Math Verification ---

class QuestionOut(BaseModel):
    id: str
    chapter_id: str
    unit_id: str
    subtopic: str
    difficulty: int
    difficulty_label: str
    question_type: str
    cognitive_level: str
    exam_group: str
    marks: int
    prompt_en: str
    prompt_np: str
    prompt_latex: str
    options: list[str] | None = None
    correct_answer: str
    verifier_type: str
    verified_solution_steps: list[dict[str, Any]]
    hints: list[str]
    relevant_formulas: list[dict[str, Any]]
    explanation: str
    is_generated: bool
    is_verified: bool
    official_source: str


class QuestionGenerateRequest(BaseModel):
    chapter_id: str | None = None
    subtopic: str | None = None
    difficulty: int | None = Field(default=None, ge=1, le=5)
    count: int = Field(default=5, ge=1, le=20)
    question_type: str = "mixed"  # mcq, short_answer, long_answer, numerical, proof, graph, application, mixed
    practice_mode: str = "independent"


class VerifyExpressionRequest(BaseModel):
    student_expression: str
    expected_expression: str
    verifier_type: str = "sympy_expr"
    accepted_equivalents: list[str] = Field(default_factory=list)


class VerifyStepRequest(BaseModel):
    question_id: str | None = None
    step_index: int
    previous_expression: str | None = None
    current_expression: str
    expected_answer: str | None = None


# --- Mathematics Workspace & AI Inspection ---

class TypedStep(BaseModel):
    id: str
    order: int
    expression: str = ""
    equation_latex: str = ""
    explanation: str = ""


class WorkspaceCreateRequest(BaseModel):
    title: str | None = None
    question_id: str | None = None
    chapter_id: str | None = None


class WorkspaceUpdateRequest(BaseModel):
    title: str | None = None
    canvas_pages: list[dict[str, Any]] | None = None
    typed_steps: list[dict[str, Any]] | None = None
    ocr_transcription: list[dict[str, Any]] | None = None
    final_answer: str | None = None
    create_revision: bool = False


class AnnotationUpdateRequest(BaseModel):
    status: str  # accepted | rejected | edited | pending
    student_edited_expression: str | None = None


class InspectWorkspaceRequest(BaseModel):
    include_canvas_ocr: bool = True
    time_taken_seconds: int = 0
    record_attempt: bool = True


class AnnotationOut(BaseModel):
    id: str
    workspace_id: str
    target_type: str
    target_id: str
    severity: str
    error_category: str
    original_expression: str
    suggested_expression: str
    comment: str
    bbox: dict[str, Any] | None = None
    status: str
    student_edited_expression: str | None = None
    created_at: datetime


class RevisionOut(BaseModel):
    id: str
    revision_number: int
    snapshot_type: str
    typed_steps_snapshot: list[dict[str, Any]]
    final_answer_snapshot: str
    inspection_snapshot: dict[str, Any] | None = None
    created_at: datetime


class WorkspaceOut(BaseModel):
    id: str
    title: str
    question_id: str | None = None
    chapter_id: str | None = None
    canvas_pages: list[dict[str, Any]]
    typed_steps: list[dict[str, Any]]
    ocr_transcription: list[dict[str, Any]]
    final_answer: str
    last_inspection: dict[str, Any] | None = None
    status: str
    created_at: datetime
    updated_at: datetime
    annotations: list[AnnotationOut] = Field(default_factory=list)
    revisions: list[RevisionOut] = Field(default_factory=list)
    question: QuestionOut | None = None


# --- Practice & Examination ---

class PracticeStartRequest(BaseModel):
    mode: str = "independent"  # guided, independent, step_by_step, weakness, revision, timed
    chapter_id: str | None = None
    subtopic: str | None = None
    difficulty: int | None = None
    count: int = Field(default=5, ge=1, le=20)
    question_type: str = "mixed"
    time_limit_seconds: int | None = None


class PracticeSubmitRequest(BaseModel):
    question_id: str
    student_answer: str
    typed_steps: list[dict[str, Any]] = Field(default_factory=list)
    workspace_id: str | None = None
    time_taken_seconds: int = 0


class ExamSubmitRequest(BaseModel):
    responses: dict[str, dict[str, Any]]  # question_id -> {answer, steps, workspace_id}
    elapsed_seconds: int = 0


# --- Settings & Data Export ---

class SettingsUpdateRequest(BaseModel):
    theme: str | None = None
    show_nepali_terms: bool | None = None
    autosave_interval_ms: int | None = None
    default_paper_style: str | None = None
    ai_provider_override: str | None = None
