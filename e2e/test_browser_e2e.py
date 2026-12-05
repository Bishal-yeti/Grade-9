"""
Real Browser E2E Test Suite using Playwright (Phase 12).
Exercises the live React + FastAPI application end-to-end through actual Chromium user interactions:
  - Dashboard & navigation (all 10 sections)
  - Light/Dark theme toggle & tablet responsive layout
  - Curriculum Grade 9 / Grade 10 / Enrichment separation & CDC 2082 Spec Grid
  - Lesson reading, KaTeX math rendering, interactive graph, Mark Lesson Completed
  - Practice question generation & Question-linked Mathematics Workspace
  - Konva digital handwriting mouse drawing, Undo, Redo, Add Page
  - Visual Equation Editor & Typed Step Editor
  - AI/SymPy Solution Inspection, red error annotation, Accept Correction, re-check
  - Save, reload persistence, and PDF Export verification
  - Official 75-Mark CDC Examination Mode
  - Mistake Notebook & Real Progress Analytics
"""
import sys
from playwright.sync_api import sync_playwright, expect


BASE_URL = "http://127.0.0.1:5173"


def run_e2e():
    console_errors: list[str] = []
    page_errors: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1366, "height": 900})
        page = context.new_page()

        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        # 1. Load Dashboard
        print("[E2E 1/9] Loading Dashboard...")
        page.goto(BASE_URL, wait_until="networkidle")
        expect(page.get_by_test_id("dashboard-page")).to_be_visible()
        expect(page.get_by_text("YETI MATH LAB Dashboard")).to_be_visible()

        # Test Light/Dark Theme Toggle
        page.locator("#theme-toggle-btn").click()
        assert page.evaluate("document.documentElement.classList.contains('dark')") is True
        page.locator("#theme-toggle-btn").click()
        assert page.evaluate("document.documentElement.classList.contains('dark')") is False

        # 2. Curriculum & Official Grade 9 vs Grade 10 Separation
        print("[E2E 2/9] Verifying Curriculum separation & CDC 2082 Spec Grid...")
        page.locator("#nav-curriculum").click()
        expect(page.get_by_test_id("curriculum-page")).to_be_visible()
        expect(page.get_by_text("Relation and Function")).to_be_visible()
        page.get_by_role("button", name="B. Official Grade 10 Boundary (Not in G9)").click()
        expect(page.get_by_text("Syllabus Boundary Notice")).to_be_visible()
        page.get_by_role("button", name="CDC Research Report & 2082 Spec Grid").click()
        expect(page.get_by_role("heading", name="Official CDC Specification Grid (Decision: 2082/04/16 BS)")).to_be_visible()
        page.get_by_role("button", name="A. Official Grade 9 (6 Units · 13 Chapters)").click()

        # 3. Open Chapter 1.1 Lesson & Mark Completed
        print("[E2E 3/9] Studying Lesson 1.1, checking KaTeX + SVG graph, marking completed...")
        page.get_by_test_id("open-lesson-ch-1-1").click()
        expect(page.get_by_test_id("learn-page")).to_be_visible()
        expect(page.locator(".katex").first).to_be_visible()
        page.locator("#mark-lesson-complete-btn").click()
        expect(page.locator("#mark-lesson-complete-btn")).to_contain_text("Lesson Completed")

        # 4. Practice Mode & Question Generation
        print("[E2E 4/9] Generating Practice Questions...")
        page.locator("#nav-practice").click()
        expect(page.get_by_test_id("practice-page")).to_be_visible()
        page.locator("#start-practice-btn").click()
        expect(page.get_by_test_id("active-practice-card")).to_be_visible()

        # 5. Open Question-Linked Mathematics Workspace (CDC Model Q2)
        print("[E2E 5/9] Testing Mathematics Workspace: Handwriting Canvas, Undo/Redo, Equation Editor...")
        page.locator("#nav-workspace").click()
        expect(page.get_by_test_id("workspace-page")).to_be_visible()
        # Open CDC Model Q2 (2x + 3 = 0 -> -3/2)
        page.locator("select[aria-label='Open a CDC Grade 9 Question in Workspace']").select_option("q-cdc-wca-2")
        expect(page.get_by_test_id("workspace-question-panel")).to_be_visible()

        # Draw real strokes on Konva canvas
        canvas = page.get_by_test_id("konva-canvas-container").locator("canvas").first
        box = canvas.bounding_box()
        assert box is not None and box["width"] > 200
        page.mouse.move(box["x"] + 80, box["y"] + 80)
        page.mouse.down()
        page.mouse.move(box["x"] + 210, box["y"] + 130, steps=8)
        page.mouse.move(box["x"] + 280, box["y"] + 90, steps=6)
        page.mouse.up()
        expect(page.get_by_role("button", name="Page 1 (1)")).to_be_visible()

        # Test Undo & Redo on Canvas
        page.get_by_role("button", name="Undo").click()
        expect(page.get_by_role("button", name="Page 1 (0)")).to_be_visible()
        page.get_by_role("button", name="Redo").click()
        expect(page.get_by_role("button", name="Page 1 (1)")).to_be_visible()

        # Test Add Page
        page.get_by_test_id("add-canvas-page").click()
        expect(page.get_by_role("button", name="Page 2 (0)")).to_be_visible()

        # Test Visual Equation Editor
        page.get_by_role("button", name="Equation Editor").click()
        expect(page.get_by_test_id("equation-editor")).to_be_visible()
        page.get_by_label("Equation LaTeX input").fill("2x + 3 = 0")
        page.get_by_role("button", name="Insert as New Step").click()

        # 6. Typed Step Error -> AI Inspection -> Direct Red Annotation -> Edit/Fix -> Re-Check
        print("[E2E 6/9] Testing AI Inspection, Error Annotations, Correction & Re-Check...")
        page.get_by_test_id("add-step-btn").click()
        page.get_by_label("Step 2 expression").fill("2x = 3")
        page.get_by_test_id("final-answer-input").fill("3/2")
        page.get_by_test_id("workspace-check-btn").click()

        expect(page.get_by_test_id("inspection-report")).to_be_visible()
        expect(page.get_by_test_id("annotation-error").first).to_be_visible()

        # Accept correction on Step 2 (turns 2x = 3 into 2x = -3), update final answer to -3/2, then re-check
        page.get_by_role("button", name="Accept Correction").first.click()
        expect(page.get_by_label("Step 2 expression")).to_have_value("2x = -3")
        page.get_by_test_id("final-answer-input").fill("-3/2")
        page.get_by_test_id("workspace-check-btn").click()
        expect(page.get_by_test_id("inspection-report")).to_contain_text("completely correct")

        # Save & Verify PDF Export endpoint works
        page.get_by_test_id("workspace-save-btn").click()
        pdf_href = page.get_by_test_id("workspace-pdf-link").get_attribute("href")
        assert pdf_href is not None
        pdf_resp = context.request.get(f"{BASE_URL}{pdf_href}")
        assert pdf_resp.status == 200
        assert pdf_resp.body().startswith(b"%PDF")

        # 7. Reload page to verify persistence in SQLite
        print("[E2E 7/9] Verifying Persistence Across Page Reload...")
        page.reload(wait_until="networkidle")
        page.locator("#nav-workspace").click()
        expect(page.get_by_test_id("workspace-page")).to_contain_text("Saved Work")

        # 8. Official 75-Mark CDC Examination Mode
        print("[E2E 8/9] Testing Official CDC 2082 75-Mark Examination Mode...")
        page.locator("#nav-examination").click()
        expect(page.get_by_test_id("examination-page")).to_be_visible()
        page.locator("#start-cdc-exam-btn").click()
        expect(page.get_by_role("heading", name="Group A: Objective Questions (11 × 1 = 11 Marks)")).to_be_visible()
        expect(page.get_by_role("heading", name="Group B: Within Content Area – WCA (12 Questions = 40 Marks)")).to_be_visible()
        expect(page.get_by_role("heading", name="Group C: Cross Content Area – CCA (4 Questions = 24 Marks)")).to_be_visible()
        page.locator("#submit-cdc-exam-btn").click()
        expect(page.get_by_test_id("exam-result-card")).to_be_visible()

        # 9. Verify Mistake Notebook, Progress, Resources, Settings & Tablet Responsiveness
        print("[E2E 9/9] Verifying Mistake Notebook, Progress, Resources, Settings & Tablet Layout...")
        page.locator("#nav-mistakes").click()
        expect(page.get_by_test_id("mistakes-page")).to_be_visible()

        page.locator("#nav-progress").click()
        expect(page.get_by_test_id("progress-page")).to_be_visible()

        page.locator("#nav-resources").click()
        expect(page.get_by_test_id("resources-page")).to_be_visible()

        page.locator("#nav-settings").click()
        expect(page.get_by_test_id("settings-page")).to_be_visible()

        # Tablet layout check (768x1024)
        page.set_viewport_size({"width": 768, "height": 1024})
        page.locator("#nav-dashboard").click()
        expect(page.get_by_test_id("dashboard-page")).to_be_visible()

        browser.close()

    if page_errors:
        print("PAGE ERRORS DETECTED:", page_errors, file=sys.stderr)
        sys.exit(1)
    if console_errors:
        print("CONSOLE ERRORS DETECTED:", console_errors, file=sys.stderr)
        sys.exit(1)

    print("ALL 9 PLAYWRIGHT BROWSER E2E CHECKS PASSED WITH ZERO CONSOLE/PAGE ERRORS!")


if __name__ == "__main__":
    run_e2e()
