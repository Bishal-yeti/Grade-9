# YETI MATH LAB – Nepal Grade 9 Optional Mathematics

A complete, production-ready educational learning and practice application built strictly around the **Government of Nepal – Curriculum Development Centre (CDC) Secondary Level Optional Mathematics Curriculum (Grades 9–10), 2081 BS**, the **Grade 9 Official Textbook (2082 BS)**, and the **Specification Grid & Model Question Paper (Decision 2082/04/16 BS)**.

---

## Key Features

- **Verified CDC Grade 9 Curriculum (Strictly Separated from Grade 10 & Enrichment)**
  - **6 Units, 13 Official Chapters, 128 Working Hours, 75 External Marks**: Algebra (17m), Trigonometry (17m), Geometry (20m), Vector (7m), Statistics (7m), Limit & Continuity (7m).
  - Full 11-section beginner-friendly lessons with zero skipped intermediate steps, interactive mathematical graphs, English + Nepali mathematical terminology (नेपाली शब्दावली), and an in-app CDC Research Report.
- **Interactive Mathematics Workspace (Central Feature)**
  - **Digital Handwriting Canvas (Konva.js)**: Freehand pen (mouse, touch, stylus), eraser, multiple pen thicknesses and colors, undo/redo, clear-selected-area box, move/resize objects, zoom, pan, grid/ruled/blank paper, multi-page notebook, autosave, PNG image export, and server-rendered PDF download.
  - **Visual LaTeX Equation Editor**: Fractions, powers, subscripts, square/cube/nth roots, matrices, vectors, trigonometry, limits, summations, integrals, inequalities, and Greek symbols with live KaTeX preview.
  - **Structured Typed Solution Workspace**: Line-by-line steps with add, edit, reorder, delete, explanations, and revision history.
  - **Question-Linked Resizable Split Pane**: Question, marks, instructions, relevant formulas, progressive hints on the left; full notebook on the right.
  - **Hybrid SymPy + AI Solution Inspection & Direct Annotations**: Inspects every step (not just the final answer), highlights errors in red and verified reasoning in green directly on steps and canvas, suggests corrected expressions, and lets you Accept, Reject, Edit, or Retry steps while preserving original and corrected versions in Revision History.
  - **Handwriting OCR Review**: Preserves original handwriting and lets you confirm/edit uncertain handwritten expressions so unclear symbols are never silently guessed.
- **Deterministic SymPy Mathematical Verification Engine**
  - Recognizes equivalent algebraic, trigonometric, radical, matrix, vector, ordered-pair, and equation representations (e.g., `(x + 2)(x + 3)` ≡ `x² + 5x + 6`, `2x + 4y + 4 = 0` ≡ `x + 2y + 2 = 0`).
  - Works 100% offline/locally without requiring an LLM API key, with optional `.env`-configured OpenAI, Gemini, or Ollama enrichment.
- **6 Daily Practice Modes + Official 75-Mark Examination Mode**
  - Guided Practice, Independent Practice, Step-by-Step Practice, Weakness Practice, Revision Mode, Timed Practice, and **Official CDC 2082 75-Mark, 3-Hour Exam** (Group A: 11 Obj, Group B: 12 WCA, Group C: 4 CCA).
- **Automatic Mistake Notebook & Real Progress Analytics**
  - Categorizes errors (Sign errors, Algebraic manipulation, Arithmetic, Formula selection, Conceptual misunderstanding, Missing steps, etc.), detects recurring patterns, and calculates chapter mastery strictly from real multi-question performance.
- **Persistent Local Storage & Privacy Controls**
  - SQLite with WAL mode by default (PostgreSQL-ready via `DATABASE_URL`), JSON Backup Export/Import, and one-click Delete Personal Data.

---

## Project Directory Structure

```text
yeti-math-lab/
├── README.md
├── CURRICULUM_SOURCES.md        # Verified official Nepal CDC references & syllabus boundaries
├── DEVELOPMENT_LOG.md           # Engineering, debugging & test verification journal
├── .env.example                 # Environment variables (DB URL & optional AI providers)
├── start.sh                     # One-command local launcher (backend + frontend)
├── test.sh                      # Runs backend pytest, frontend build/vitest, & Playwright E2E
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── config.py            # Environment settings (zero hardcoded secrets)
│   │   ├── database.py          # Modular SQLAlchemy engine (SQLite / PostgreSQL)
│   │   ├── models.py            # Full relational schema
│   │   ├── schemas.py           # Pydantic v2 contracts
│   │   ├── main.py              # FastAPI app & lifespan DB seed
│   │   ├── engines/
│   │   │   ├── math_verifier.py      # SymPy + NumPy verification & step transition engine
│   │   │   ├── question_generator.py # Deterministic SymPy-verified question generator (13 chapters)
│   │   │   ├── ai_provider.py        # Modular AI provider layer (Deterministic / OpenAI / Gemini / Ollama)
│   │   │   └── solution_inspector.py # 8-part structured inspection & workspace annotations
│   │   ├── seed/
│   │   │   ├── curriculum_data.py    # Verified Grade 9 + Grade 10 boundary + Enrichment + 2082 Grid
│   │   │   ├── question_bank.py      # Curated CDC 2082 Model Question bank (Groups A, B, C)
│   │   │   └── seeder.py             # Idempotent DB initializer
│   │   └── routers/                  # curriculum, questions, workspace, practice, mistakes, progress, settings
│   └── tests/                        # Pytest suite (math verifier, API, 11-step restart integration)
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── api/client.ts
│       ├── components/          # Layout, MathRenderer, EquationEditor, HandwritingCanvas, InteractiveGraph, WorkspacePanel
│       ├── pages/               # All 10 application pages
│       └── __tests__/           # Vitest component & rendering tests
└── e2e/
    └── test_browser_e2e.py      # Playwright Chromium end-to-end test suite
```

---

## Quick Start (Beginner-Friendly)

### 1. Install Dependencies
```bash
# Backend (Python 3.12+)
cd backend
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt

# Frontend (Node.js 20+)
cd ../frontend
npm install
```

### 2. Configure Environment (Optional)
The application works out of the box with local SQLite and local deterministic SymPy verification (no API key required). To configure PostgreSQL or an optional AI provider:
```bash
cp .env.example .env
# Edit .env to set DATABASE_URL or AI_PROVIDER + API keys
```

### 3. Initialize Database & Start Application
Database tables and the verified CDC Grade 9 curriculum seed initialize automatically on startup.

**Option A — One command:**
```bash
chmod +x start.sh
./start.sh
```

**Option B — Two terminals:**
```bash
# Terminal 1: Backend API (http://127.0.0.1:8000)
cd backend && ./.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Frontend UI (http://127.0.0.1:5173)
cd frontend && npm run dev
```

Open **http://127.0.0.1:5173** in your browser.

### 4. Run All Automated Tests (Backend + Math + Frontend + Playwright E2E)
```bash
chmod +x test.sh
./test.sh
```
