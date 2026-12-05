from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CurriculumUnit(Base):
    __tablename__ = "curriculum_units"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    grade: Mapped[str] = mapped_column(String(16), index=True)  # "Grade 9" | "Grade 10" | "Enrichment"
    category: Mapped[str] = mapped_column(String(32), index=True)  # "official_g9" | "official_g10" | "enrichment"
    subject: Mapped[str] = mapped_column(String(64), default="Optional Mathematics")
    unit_number: Mapped[int] = mapped_column(Integer)
    title_en: Mapped[str] = mapped_column(String(200))
    title_np: Mapped[str] = mapped_column(String(200), default="")
    working_hours: Mapped[int] = mapped_column(Integer, default=0)
    exam_marks_total: Mapped[int] = mapped_column(Integer, default=0)
    exam_marks_obj: Mapped[int] = mapped_column(Integer, default=0)
    exam_marks_wca: Mapped[int] = mapped_column(Integer, default=0)
    exam_marks_cca: Mapped[int] = mapped_column(Integer, default=0)
    textbook_start_page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    official_source: Mapped[str] = mapped_column(String(300))
    source_year: Mapped[str] = mapped_column(String(32))
    description: Mapped[str] = mapped_column(Text, default="")

    chapters: Mapped[list["CurriculumChapter"]] = relationship(
        back_populates="unit", cascade="all, delete-orphan", order_by="CurriculumChapter.order_index"
    )


class CurriculumChapter(Base):
    __tablename__ = "curriculum_chapters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    unit_id: Mapped[str] = mapped_column(ForeignKey("curriculum_units.id", ondelete="CASCADE"), index=True)
    order_index: Mapped[int] = mapped_column(Integer)
    chapter_code: Mapped[str] = mapped_column(String(16))  # e.g. "1.1"
    title_en: Mapped[str] = mapped_column(String(200))
    title_np: Mapped[str] = mapped_column(String(200), default="")
    category: Mapped[str] = mapped_column(String(32), default="official_g9", index=True)
    subtopics: Mapped[list] = mapped_column(JSON, default=list)
    learning_objectives: Mapped[list] = mapped_column(JSON, default=list)
    prerequisites: Mapped[list] = mapped_column(JSON, default=list)
    assessment_categories: Mapped[list] = mapped_column(JSON, default=list)  # ["K", "U", "A", "HA"]
    official_source: Mapped[str] = mapped_column(String(300))
    source_year: Mapped[str] = mapped_column(String(32))
    summary: Mapped[str] = mapped_column(Text, default="")

    unit: Mapped["CurriculumUnit"] = relationship(back_populates="chapters")
    lessons: Mapped[list["Lesson"]] = relationship(
        back_populates="chapter", cascade="all, delete-orphan", order_by="Lesson.order_index"
    )


class Lesson(Base):
    __tablename__ = "lessons"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    chapter_id: Mapped[str] = mapped_column(ForeignKey("curriculum_chapters.id", ondelete="CASCADE"), index=True)
    order_index: Mapped[int] = mapped_column(Integer)
    subtopic_name: Mapped[str] = mapped_column(String(200))
    title_en: Mapped[str] = mapped_column(String(250))
    title_np: Mapped[str] = mapped_column(String(250), default="")
    # Structured 11-section lesson payload
    introduction: Mapped[str] = mapped_column(Text)
    learning_objectives: Mapped[list] = mapped_column(JSON, default=list)
    prerequisites: Mapped[list] = mapped_column(JSON, default=list)
    basics_explanation: Mapped[list] = mapped_column(JSON, default=list)  # list of {heading, body, rule_note, nepali_term}
    definitions: Mapped[list] = mapped_column(JSON, default=list)  # list of {term_en, term_np, definition, latex}
    formulas: Mapped[list] = mapped_column(JSON, default=list)  # list of {name, latex, when_to_use}
    worked_examples: Mapped[list] = mapped_column(JSON, default=list)  # list of {title, problem, steps: [{action, expression, why, rule}], verification, final_answer}
    visual_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # Interactive graph/diagram configuration
    common_mistakes: Mapped[list] = mapped_column(JSON, default=list)  # list of {mistake, why_wrong, correction}
    practice_questions: Mapped[list] = mapped_column(JSON, default=list)  # list of embedded quick checks
    revision_summary: Mapped[list] = mapped_column(JSON, default=list)
    nepali_glossary: Mapped[list] = mapped_column(JSON, default=list)  # list of {en, np, pronunciation}
    official_source: Mapped[str] = mapped_column(String(300))
    source_year: Mapped[str] = mapped_column(String(32))

    chapter: Mapped["CurriculumChapter"] = relationship(back_populates="lessons")


class LessonProgress(Base):
    __tablename__ = "lesson_progress"

    lesson_id: Mapped[str] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"), primary_key=True)
    chapter_id: Mapped[str] = mapped_column(String(64), index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0)
    last_visited_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    chapter_id: Mapped[str] = mapped_column(String(64), index=True)
    unit_id: Mapped[str] = mapped_column(String(64), index=True)
    subtopic: Mapped[str] = mapped_column(String(200))
    difficulty: Mapped[int] = mapped_column(Integer, default=2)  # 1..5
    difficulty_label: Mapped[str] = mapped_column(String(32), default="Easy")
    question_type: Mapped[str] = mapped_column(String(32))  # mcq, short_answer, long_answer, numerical, proof, graph, application
    cognitive_level: Mapped[str] = mapped_column(String(8), default="A")  # K, U, A, HA
    exam_group: Mapped[str] = mapped_column(String(16), default="WCA")  # OBJ, WCA, CCA
    marks: Mapped[int] = mapped_column(Integer, default=2)
    prompt_en: Mapped[str] = mapped_column(Text)
    prompt_np: Mapped[str] = mapped_column(Text, default="")
    prompt_latex: Mapped[str] = mapped_column(Text, default="")
    options: Mapped[list | None] = mapped_column(JSON, nullable=True)  # for MCQ
    correct_answer: Mapped[str] = mapped_column(Text)  # canonical answer string / latex
    accepted_equivalents: Mapped[list] = mapped_column(JSON, default=list)
    verifier_type: Mapped[str] = mapped_column(String(32), default="sympy_expr")  # sympy_expr, equation, numeric, tuple, matrix, vector, mcq, proof_steps
    verified_solution_steps: Mapped[list] = mapped_column(JSON, default=list)  # [{step, expression, rule, explanation}]
    hints: Mapped[list] = mapped_column(JSON, default=list)
    relevant_formulas: Mapped[list] = mapped_column(JSON, default=list)
    explanation: Mapped[str] = mapped_column(Text, default="")
    is_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    official_source: Mapped[str] = mapped_column(String(300), default="CDC Nepal Grade 9 Optional Mathematics (2082 BS)")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SolutionWorkspace(Base):
    __tablename__ = "solution_workspaces"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(250))
    question_id: Mapped[str | None] = mapped_column(ForeignKey("questions.id", ondelete="SET NULL"), nullable=True, index=True)
    chapter_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    # Multi-page canvas JSON: [{page_id, name, paper_style, strokes: [...], objects: [...]}]
    canvas_pages: Mapped[list] = mapped_column(JSON, default=list)
    # Typed line-by-line solution steps: [{id, order, expression, explanation, equation_latex}]
    typed_steps: Mapped[list] = mapped_column(JSON, default=list)
    # Handwriting OCR draft & student-reviewed transcription
    ocr_transcription: Mapped[list] = mapped_column(JSON, default=list)  # [{page_id, raw_text, confidence, uncertain, student_edited_text}]
    final_answer: Mapped[str] = mapped_column(Text, default="")
    last_inspection: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="in_progress")  # in_progress | checked | mastered
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    revisions: Mapped[list["SolutionRevision"]] = relationship(
        back_populates="workspace", cascade="all, delete-orphan", order_by="SolutionRevision.revision_number.desc()"
    )
    annotations: Mapped[list["CorrectionAnnotation"]] = relationship(
        back_populates="workspace", cascade="all, delete-orphan", order_by="CorrectionAnnotation.created_at.asc()"
    )


class SolutionRevision(Base):
    __tablename__ = "solution_revisions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    workspace_id: Mapped[str] = mapped_column(ForeignKey("solution_workspaces.id", ondelete="CASCADE"), index=True)
    revision_number: Mapped[int] = mapped_column(Integer)
    snapshot_type: Mapped[str] = mapped_column(String(32), default="save")  # save | check | accept_correction
    typed_steps_snapshot: Mapped[list] = mapped_column(JSON, default=list)
    canvas_pages_snapshot: Mapped[list] = mapped_column(JSON, default=list)
    final_answer_snapshot: Mapped[str] = mapped_column(Text, default="")
    inspection_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    workspace: Mapped["SolutionWorkspace"] = relationship(back_populates="revisions")


class CorrectionAnnotation(Base):
    __tablename__ = "correction_annotations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    workspace_id: Mapped[str] = mapped_column(ForeignKey("solution_workspaces.id", ondelete="CASCADE"), index=True)
    target_type: Mapped[str] = mapped_column(String(16))  # "step" | "canvas"
    target_id: Mapped[str] = mapped_column(String(64))  # step id or page id
    severity: Mapped[str] = mapped_column(String(16))  # "correct" | "error" | "warning" | "hint"
    error_category: Mapped[str] = mapped_column(String(64), default="")
    original_expression: Mapped[str] = mapped_column(Text, default="")
    suggested_expression: Mapped[str] = mapped_column(Text, default="")
    comment: Mapped[str] = mapped_column(Text)
    # Coordinates for direct canvas overlay (red/green box + arrow)
    bbox: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # {x, y, width, height, arrow_from_x, arrow_from_y}
    status: Mapped[str] = mapped_column(String(24), default="pending")  # pending | accepted | rejected | edited
    student_edited_expression: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    workspace: Mapped["SolutionWorkspace"] = relationship(back_populates="annotations")


class PracticeSession(Base):
    __tablename__ = "practice_sessions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mode: Mapped[str] = mapped_column(String(32), index=True)  # guided, independent, step_by_step, weakness, revision, timed, exam
    chapter_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    subtopic: Mapped[str | None] = mapped_column(String(200), nullable=True)
    difficulty: Mapped[int | None] = mapped_column(Integer, nullable=True)
    question_ids: Mapped[list] = mapped_column(JSON, default=list)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    score_marks: Mapped[float] = mapped_column(Float, default=0.0)
    max_marks: Mapped[float] = mapped_column(Float, default=0.0)
    time_limit_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    elapsed_seconds: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(24), default="active")  # active | completed
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AttemptRecord(Base):
    __tablename__ = "attempt_records"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    session_id: Mapped[str | None] = mapped_column(ForeignKey("practice_sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), index=True)
    workspace_id: Mapped[str | None] = mapped_column(ForeignKey("solution_workspaces.id", ondelete="SET NULL"), nullable=True)
    chapter_id: Mapped[str] = mapped_column(String(64), index=True)
    subtopic: Mapped[str] = mapped_column(String(200), default="")
    student_answer: Mapped[str] = mapped_column(Text, default="")
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    reasoning_status: Mapped[str] = mapped_column(String(48), default="unassessed")
    # completely_correct | correct_alternative | correct_answer_wrong_reasoning | wrong_answer_partial_reasoning | incorrect
    marks_awarded: Mapped[float] = mapped_column(Float, default=0.0)
    max_marks: Mapped[float] = mapped_column(Float, default=1.0)
    time_taken_seconds: Mapped[int] = mapped_column(Integer, default=0)
    error_categories: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class MistakeEntry(Base):
    __tablename__ = "mistake_entries"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), index=True)
    workspace_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    chapter_id: Mapped[str] = mapped_column(String(64), index=True)
    subtopic: Mapped[str] = mapped_column(String(200), default="")
    original_question: Mapped[str] = mapped_column(Text)
    student_answer: Mapped[str] = mapped_column(Text)
    incorrect_working: Mapped[list] = mapped_column(JSON, default=list)
    correct_working: Mapped[list] = mapped_column(JSON, default=list)
    explanation: Mapped[str] = mapped_column(Text)
    error_category: Mapped[str] = mapped_column(String(64), index=True)
    # Conceptual misunderstanding | Formula selection | Algebraic manipulation | Arithmetic | Sign errors | Calculation errors | Missing steps | Misinterpretation
    previous_attempts: Mapped[int] = mapped_column(Integer, default=1)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ExamAttempt(Base):
    __tablename__ = "exam_attempts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), default="Grade 9 Optional Mathematics Model Examination (CDC 2082 Grid)")
    spec_grid_version: Mapped[str] = mapped_column(String(64), default="CDC 2082/04/16 (75 Marks, 3 Hours)")
    full_marks: Mapped[int] = mapped_column(Integer, default=75)
    time_limit_minutes: Mapped[int] = mapped_column(Integer, default=180)
    questions_payload: Mapped[list] = mapped_column(JSON, default=list)  # structured groups A, B, C
    responses: Mapped[dict] = mapped_column(JSON, default=dict)  # question_id -> {answer, workspace_id, steps}
    marks_obtained: Mapped[float | None] = mapped_column(Float, nullable=True)
    percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    area_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    grading_report: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(24), default="in_progress")  # in_progress | submitted
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class StudyActivity(Base):
    __tablename__ = "study_activity"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    activity_date: Mapped[str] = mapped_column(String(10), index=True)  # YYYY-MM-DD
    activity_type: Mapped[str] = mapped_column(String(32))  # lesson | practice | workspace | exam | revision
    chapter_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    questions_count: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AppSetting(Base):
    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
