# YETI MATH LAB – Development Log

## Chronological Build, Testing & Debugging Journal

### 1. Phase 1 – Official Nepal CDC Curriculum Research
- **Sources Inspected & Verified:**
  - `https://moecdc.gov.np/content/190/alective-math-currication-of-secondary-layer-space/` (*Secondary Level Optional Mathematics Curriculum, Grades 9–10, 2081 BS*)
  - `https://moecdc.gov.np/content/570/optional-/` & `Optional Mathematics Grade 9 (2082)_pktos0d.pdf` (*Official Grade 9 Textbook, First Edition 2082 BS*)
  - `https://moecdc.gov.np/content/10/specification-schedule-and-sample-questions--class-9/` & `Specification Grid and Model Question-G9-Opt. Math-web_nrbp00y.pdf` (*Decision 2082/04/16 BS, all 12 pages verified*)
  - `http://lib.moecdc.gov.np/catalog/opac_css/index.php?lvl=notice_display&id=15752` (*CDC E-Library Catalog*)
- **Confirmed:** No newer Optional Mathematics specification grid supersedes the CDC decision dated `2082/04/16 BS`.
- **Separated:** Official Grade 9 (6 Units, 13 Chapters, 128 working hours, 75 external marks) cleanly separated from Official Grade 10 Boundary and Additional Enrichment in `CURRICULUM_SOURCES.md` and the database.

---

### 2. Features Completed
- [x] Modular SQLAlchemy database (SQLite WAL mode default; PostgreSQL-ready via `DATABASE_URL`)
- [x] Verified CDC Grade 9 curriculum seed (6 Units, 13 Chapters, 11-section beginner-friendly bilingual lessons, Grade 10 boundary, Enrichment, CDC 2082/04/16 Specification Grid & Research Report)
- [x] Deterministic SymPy + NumPy Mathematical Verification Engine (`math_verifier.py`) supporting algebraic/trigonometric/radical equivalence, equation scaling equivalence, matrices, vectors, ordered pairs, CDC statistics, and step-by-step transition validation
- [x] Parameterized SymPy-verified Question Generator (`question_generator.py`) covering all 13 official Grade 9 chapters across 5 difficulty levels & 8 question types, plus 27 curated CDC 2082 Model Question items
- [x] Modular AI Provider Architecture (`ai_provider.py`) supporting local deterministic SymPy mode (zero API key) + `.env`-configured OpenAI, Gemini, or Ollama enrichment without hardcoded secrets
- [x] Hybrid Solution Inspector (`solution_inspector.py`) producing 8-part structured feedback, reasoning classification (`completely_correct`, `correct_alternative`, `correct_answer_wrong_reasoning`, `wrong_answer_partial_reasoning`, `incorrect`), and direct editable workspace annotations
- [x] Interactive Mathematics Workspace: Konva.js digital handwriting canvas (pen, eraser, colors, thickness, undo/redo, clear-area box, select/move/resize objects, zoom, pan, multi-page, grid/ruled/blank paper, AI markup overlay, PNG & ReportLab PDF export), Visual LaTeX Equation Editor, Structured Typed Step Editor, Handwriting OCR Review, Revision History, Resizable Split Pane
- [x] All 6 Practice Modes (Guided, Independent, Step-by-Step, Weakness, Revision, Timed) + Official 75-Mark, 3-Hour CDC 2082 Examination Mode
- [x] Automatic Mistake Notebook with 8 error categories & recurring pattern alerts
- [x] Real DB-backed Dashboard & Progress Analytics (Recharts chapter-wise mastery, accuracy trend, daily activity, exam history; mastery strictly requires multi-question accuracy)
- [x] Settings, Light/Dark Themes, Bilingual Nepali Terms toggle, JSON Backup Export/Import, and Delete Personal Study Data

---

### 3. Bugs Discovered, Root Causes & Fixes Applied

| # | Bug Discovered | Root Cause | Fix Applied | Verification |
|---|---|---|---|---|
| 1 | `create-vite` nested frontend scaffold inside `/home/antigravity/yeti-math-lab/home/...` | Passing absolute path to `create-vite` treated it as relative to CWD | Relocated scaffold to `/home/antigravity/yeti-math-lab/frontend` and installed dependencies cleanly | `npm run build` passes |
| 2 | `verify_answer("x^(2/3)", r"\sqrt[3]{x^2}")` returned `False` in `test_math_verifier.py` | SymPy symbol `x` was `real=True` (not positive), so numerical test point `x = -0.73` yielded complex `(-0.73)**(2/3)` vs real `((-0.73)**2)**(1/3)` | Added `sp.powdenest(..., force=True)` check and switched numerical sampling to positive reals when fractional exponents appear (standard school surd domain) | `test_exponents_equivalence` PASSED |
| 3 | `POST /api/workspaces/{id}/inspect` returned `annotations: []` in same session despite DB insert | `SessionLocal` uses `expire_on_commit=False`; SQLAlchemy identity map retained stale empty `ws.annotations` collection after delete+add | Added `db.expire_all()` after `db.commit()` in `update_workspace`, `inspect_workspace_solution`, and `update_annotation` | `test_workspace_save_inspect_annotations_and_pdf` & `test_integration.py` PASSED |
| 4 | Frontend `tsc -b` reported unused `React` import in `App.tsx` and missing `toBeInTheDocument` types in Vitest specs | Unused default import + missing `@testing-library/jest-dom/vitest` type import | Removed unused `React` import and added `@testing-library/jest-dom/vitest` import to test files | `tsc -b && vite build` passed cleanly (0 errors) |
| 5 | Playwright E2E timed out selecting `q-cdc-wca-2` in Workspace question picker | `WorkspacePage.tsx` sliced `api.listQuestions()` to `.slice(0, 14)` ordered by `created_at DESC`, pushing curated CDC questions out after new questions were generated | Sorted curated CDC questions first (`is_generated ASC, id ASC`) without truncating them | E2E Step 5 PASSED |
| 6 | Clicking **Accept Correction** on Step 2 overwrote explicit `final_answer` field and suggested previous step `2x + 3 = 0` instead of next step `2x = -3` | (a) `solution_inspector.py` indexed `ref_steps[i]` instead of advancing past `last_matched_ref_idx`; (b) `update_annotation` updated `ws.final_answer` whenever the accepted step happened to be the last typed step | Tracked `last_matched_ref_idx` in `solution_inspector.py` so suggestions target `last_matched_ref_idx + 1`; restricted `ws.final_answer` replacement in `workspace.py` to `ann.target_id == "final_answer"` | E2E Step 6 (`Step 2 -> "2x = -3"`, re-check -> `"completely correct"`) PASSED |

---

### 4. Automated Test Execution Results (Final Run via `./test.sh`)
- **Backend, Math Verifier & Integration Suite (`pytest -v`):** **22 / 22 PASSED** (5.45s)
  - `test_math_verifier.py`: 16 passed (polynomial equivalence, Unicode superscripts, LaTeX fractions/surds, negative numbers/sign errors, exponents, scaled line equations, ordered pairs, matrices, vectors, trig identities, CDC statistics, step transitions, symbolic toolkit)
  - `test_api.py`: 5 passed (curriculum G9/G10/enrichment separation, all 13 chapters question generator, workspace save/inspect/annotations/PDF export, CDC 75-mark exam, backup export/import/delete)
  - `test_integration.py`: 1 passed (full 11-step student journey + database persistence across full application restart)
- **Frontend Build & Component Suite (`npm run build && npx vitest run`):** **4 / 4 PASSED**, TypeScript + Vite production build succeeded in 2.69s
- **Live Browser E2E Suite (`e2e/test_browser_e2e.py` via Playwright Chromium):** **9 / 9 E2E SCENARIOS PASSED** with **0 console errors** and **0 page errors**.

---

### 5. Known External Limitations (Reported Transparently)
- **Handwriting Vision OCR without External API Key:** In default 100% local `deterministic` mode, freehand canvas strokes are preserved and verified via the explicit **Handwriting OCR Review** panel (where the student confirms/edits transcriptions so unclear symbols are never guessed). Automatic vision-model handwriting OCR requires setting `AI_PROVIDER=openai` (with `OPENAI_API_KEY`) or `AI_PROVIDER=gemini` (with `GEMINI_API_KEY`) in `.env`.
- **Direct CLI PDF Download from `giwmscdnone.gov.np`:** Upstream government CDN reset raw `curl` binary transfers from this VM; official curriculum structure, 2082/04/16 specification grid, and model questions were verified directly from indexed official `moecdc.gov.np` / `giwmscdnone.gov.np` / `lib.moecdc.gov.np` pages and documented in `CURRICULUM_SOURCES.md`.
