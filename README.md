---
title: Yeti Math Lab
emoji: 🏔️
colorFrom: green
colorTo: blue
sdk: static
app_file: dist/index.html
short_description: Nepal Grade 9 Optional Mathematics (CDC 2081/2082)
---

# YETI MATH LAB – Nepal Grade 9 Optional Mathematics

A complete, production-ready educational learning and practice application built strictly around the **Government of Nepal – Curriculum Development Centre (CDC) Secondary Level Optional Mathematics Curriculum (Grades 9–10), 2081 BS**, the **Grade 9 Official Textbook (2082 BS)**, and the **Specification Grid & Model Question Paper (Decision 2082/04/16 BS)**.

---

## Run Online for Free (Hugging Face Static Space `sdk: static` — Never Sleeps, Zero Compute Required)

This repository includes a pre-built **100% Static Browser Edition** in `dist/` configured with `sdk: static` and `app_file: dist/index.html`. Everything runs directly in your browser (all 13 verified CDC Grade 9 chapters, Konva handwriting canvas, LaTeX equation editor, deterministic math verifier, step inspector & red/green annotations, 75-mark exam, Mistake Notebook, client-side PDF export, and persistent browser storage).

1. Create a Space at https://huggingface.co/new-space with **SDK: Static** (Blank template, completely free).
2. Push this repository (`Bishal-yeti/Grade-9`) to your Space, OR upload the `dist/` folder + `README.md` directly in the browser under **Files → Add file**.
3. Your permanent URL goes live immediately (`https://<YOUR_HF_USERNAME>-yeti-math-lab.hf.space`) with zero build wait time and never sleeps!
4. Use **Settings → Export / Import Study Data (JSON)** anytime to back up or transfer your browser-saved progress between devices.

*(Full-stack FastAPI + SymPy + SQLite/PostgreSQL mode is also preserved in `backend/` and `Dockerfile` for local use or GitHub Codespaces.)*

### Step 1: Create a Free Space
1. Sign in (or create a free account) at https://huggingface.co/new-space
2. Choose:
   - **Space name:** `yeti-math-lab` (or `grade-9-math`)
   - **License:** MIT
   - **Select the Space SDK:** **Docker** → **Blank**
   - **Space hardware:** **CPU basic (Free)**
   - **Visibility:** Public (or Private)
3. Click **Create Space**.

### Step 2: Connect This GitHub Repository (`Bishal-yeti/Grade-9`)
Pick whichever option is easiest:
- **Option A (Automatic Sync via GitHub — Easiest):**
  In your Hugging Face Space, go to **Settings** (or use a Hugging Face access token with `write` permission) or clone/push once from GitHub Codespaces:
  ```bash
  git clone https://github.com/Bishal-yeti/Grade-9.git
  cd Grade-9
  git remote add hf https://huggingface.co/spaces/<YOUR_HF_USERNAME>/yeti-math-lab
  git push hf main --force
  ```
- **Option B (Direct Import in Browser):**
  On Hugging Face Spaces, under **Files → Add file**, you can upload the repo ZIP downloaded from GitHub (`Code → Download ZIP`), or sync via Hugging Face's GitHub integration.

Hugging Face will automatically build the Docker container (~3–4 minutes on first build) and give you a permanent URL:
`https://huggingface.co/spaces/<YOUR_HF_USERNAME>/yeti-math-lab` (and direct app URL `https://<YOUR_HF_USERNAME>-yeti-math-lab.hf.space`).

### Step 3 (Recommended): Keep Your Study Progress Permanently Across Restarts
Free Hugging Face Spaces reset container disk files when the Space rebuilds or sleeps. You have two free ways to keep your progress forever:
1. **Free Cloud PostgreSQL (Automatic, Best):**
   - Create a free database at https://neon.tech or https://supabase.com and copy the `postgresql://...` connection string.
   - In your Hugging Face Space, go to **Settings → Variables and secrets → New secret**:
     - Name: `DATABASE_URL`
     - Value: your `postgresql://...` connection string
   - Restart the Space — all lessons, workspaces, handwritten pages, mistakes, and exam scores now persist permanently!
2. **Manual JSON Backup (Zero Setup):**
   - Use **Settings → Export Study Data (JSON)** inside YETI MATH LAB and re-import whenever needed.

### Optional: Enable External AI / Vision Handwriting OCR in Spaces
In your Space's **Settings → Variables and secrets**, you can optionally add:
- `AI_PROVIDER` = `openai` or `gemini`
- `OPENAI_API_KEY` or `GEMINI_API_KEY`
Without any API key, the app runs 100% deterministically using SymPy + rule-based inspection.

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
  - **Hybrid SymPy + AI Solution Inspection & Direct Annotations**: Inspects every step, highlights errors in red and verified reasoning in green directly on steps and canvas, suggests corrected expressions, and lets you Accept, Reject, Edit, or Retry steps while preserving original and corrected versions in Revision History.
  - **Handwriting OCR Review**: Preserves original handwriting and lets you confirm/edit uncertain handwritten expressions so unclear symbols are never silently guessed.
- **Deterministic SymPy Mathematical Verification Engine**
  - Recognizes equivalent algebraic, trigonometric, radical, matrix, vector, ordered-pair, and equation representations (e.g., `(x + 2)(x + 3)` ≡ `x² + 5x + 6`, `2x + 4y + 4 = 0` ≡ `x + 2y + 2 = 0`).
- **6 Daily Practice Modes + Official 75-Mark Examination Mode**
  - Guided, Independent, Step-by-Step, Weakness, Revision, Timed, and **Official CDC 2082 75-Mark, 3-Hour Exam** (Group A: 11 Obj, Group B: 12 WCA, Group C: 4 CCA).
- **Automatic Mistake Notebook & Real Progress Analytics**
  - Categorizes errors, detects recurring patterns, and computes chapter mastery strictly from multi-question performance.

---

## Local Development & Testing

```bash
# Install dependencies
cd backend && python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
cd ../frontend && npm install

# Start locally (backend :8000 + frontend :5173)
./start.sh

# Run all automated tests (Backend pytest + Frontend build/vitest + Playwright E2E)
./test.sh
```
