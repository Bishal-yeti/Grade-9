"""Backend API endpoint, question generation, workspace, mistake notebook, exam, and backup tests."""
from app.engines.question_generator import CHAPTER_GENERATORS


def test_health_and_curriculum_separation(client):
    assert client.get("/api/health").status_code == 200

    g9_units = client.get("/api/curriculum/units?category=official_g9").json()
    assert len(g9_units) == 6
    assert sum(u["exam_marks_total"] for u in g9_units) == 75
    assert sum(u["working_hours"] for u in g9_units) == 128

    g9_chapters = [ch for u in g9_units for ch in u["chapters"]]
    assert len(g9_chapters) == 13

    g10_units = client.get("/api/curriculum/units?category=official_g10").json()
    assert len(g10_units) >= 2
    assert all(u["grade"] == "Grade 10" for u in g10_units)

    enrich_units = client.get("/api/curriculum/units?category=enrichment").json()
    assert len(enrich_units) >= 1

    report = client.get("/api/curriculum/report").json()
    assert report["spec_grid"]["decision_date_bs"] == "2082/04/16"
    assert "Curriculum Development Centre" in report["report_markdown"]


def test_question_generator_all_13_chapters(client):
    for ch_id in CHAPTER_GENERATORS.keys():
        resp = client.post(
            "/api/questions/generate",
            json={"chapter_id": ch_id, "difficulty": 3, "count": 2, "question_type": "mixed"},
        )
        assert resp.status_code == 200, f"Failed for {ch_id}: {resp.text}"
        items = resp.json()
        assert len(items) == 2
        for q in items:
            assert q["is_verified"] is True
            assert q["chapter_id"] == ch_id
            assert q["correct_answer"] != ""


def test_workspace_save_inspect_annotations_and_pdf(client):
    # Open question-linked workspace for CDC Model Q2 (2x + 3 = 0 -> x = -3/2)
    ws = client.post("/api/workspaces/for-question/q-cdc-wca-2").json()
    ws_id = ws["id"]
    assert ws["question"]["id"] == "q-cdc-wca-2"

    # Student enters a sign error in step 2: 2x + 3 = 0 -> 2x = 3 -> x = 3/2
    saved = client.put(
        f"/api/workspaces/{ws_id}",
        json={
            "typed_steps": [
                {"id": "s1", "order": 1, "expression": "2x + 3 = 0", "equation_latex": "2x + 3 = 0", "explanation": "Boundary"},
                {"id": "s2", "order": 2, "expression": "2x = 3", "equation_latex": "2x = 3", "explanation": "Moved 3"},
                {"id": "s3", "order": 3, "expression": "x = 3/2", "equation_latex": "x = 3/2", "explanation": "Divided by 2"},
            ],
            "canvas_pages": [
                {
                    "page_id": "page-1",
                    "name": "Page 1",
                    "paper_style": "grid",
                    "strokes": [{"id": "st1", "tool": "pen", "color": "#0f172a", "strokeWidth": 3, "points": [20, 20, 120, 80, 200, 90]}],
                    "objects": [],
                }
            ],
            "final_answer": "3/2",
            "create_revision": True,
        },
    ).json()
    assert len(saved["typed_steps"]) == 3
    assert len(saved["revisions"]) >= 1

    # Inspect -> should catch sign error in step 2 and record in Mistake Notebook!
    inspected = client.post(f"/api/workspaces/{ws_id}/inspect", json={"time_taken_seconds": 45}).json()
    assert inspected["last_inspection"]["is_correct"] is False
    error_anns = [a for a in inspected["annotations"] if a["severity"] == "error"]
    assert len(error_anns) >= 1

    # Verify automatic Mistake Notebook entry was created
    mistakes = client.get("/api/mistakes").json()
    assert mistakes["total_open"] >= 1
    assert any(m["question_id"] == "q-cdc-wca-2" for m in mistakes["entries"])

    # Edit & accept correction on step 2, then fix final answer & re-check
    ann_id = error_anns[0]["id"]
    patched = client.patch(
        f"/api/workspaces/{ws_id}/annotations/{ann_id}",
        json={"status": "accepted", "student_edited_expression": "2x = -3"},
    ).json()
    assert any(a["status"] == "accepted" for a in patched["annotations"])

    # Now update step 3 & final answer to -3/2 and inspect again
    client.put(
        f"/api/workspaces/{ws_id}",
        json={
            "typed_steps": [
                {"id": "s1", "order": 1, "expression": "2x + 3 = 0", "equation_latex": "2x + 3 = 0", "explanation": "Boundary"},
                {"id": "s2", "order": 2, "expression": "2x = -3", "equation_latex": "2x = -3", "explanation": "Subtracted 3"},
                {"id": "s3", "order": 3, "expression": "x = -3/2", "equation_latex": "x = -3/2", "explanation": "Divided by 2"},
            ],
            "final_answer": "-3/2",
        },
    )
    rechecked = client.post(f"/api/workspaces/{ws_id}/inspect", json={"time_taken_seconds": 25}).json()
    assert rechecked["last_inspection"]["is_correct"] is True
    assert len(rechecked["revisions"]) >= 3  # original & corrected versions preserved

    # PDF Export returns valid %PDF binary
    pdf_resp = client.get(f"/api/workspaces/{ws_id}/export-pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")


def test_cdc_75_mark_examination_mode(client):
    exam = client.post("/api/exams/start").json()
    assert exam["full_marks"] == 75
    assert len(exam["groups"]) == 3
    assert len(exam["groups"][0]["questions"]) == 11  # Group A Obj
    assert len(exam["groups"][1]["questions"]) == 12  # Group B WCA
    assert len(exam["groups"][2]["questions"]) == 4   # Group C CCA

    # Submit answers for 3 questions (2 correct, 1 wrong)
    q1 = exam["groups"][0]["questions"][0]
    q2 = exam["groups"][0]["questions"][1]
    q3 = exam["groups"][1]["questions"][0]
    graded = client.post(
        f"/api/exams/{exam['id']}/submit",
        json={
            "elapsed_seconds": 600,
            "responses": {
                q1["id"]: {"answer": q1["correct_answer"]},
                q2["id"]: {"answer": "wrong_option"},
                q3["id"]: {"answer": q3["correct_answer"]},
            },
        },
    ).json()
    assert graded["status"] == "submitted"
    assert graded["marks_obtained"] == float(q1["marks"] + q3["marks"])


def test_settings_backup_export_import_and_delete(client):
    # Mark a lesson complete
    client.post("/api/curriculum/lessons/les-1-1-1/complete", json={"completed": True, "time_spent_seconds": 120})
    backup = client.get("/api/settings/export-data").json()
    assert backup["schema_version"] == "1.0"
    assert len(backup["lesson_progress"]) == 1

    # Delete personal data -> dashboard resets to 0
    assert client.delete("/api/settings/personal-data").status_code == 200
    dash = client.get("/api/progress/dashboard").json()
    assert dash["summary"]["completed_chapters"] == 0
    assert dash["summary"]["questions_attempted"] == 0

    # Import backup -> restored!
    imp = client.post("/api/settings/import-data", json=backup).json()
    assert imp["restored"] is True
    assert imp["counts"]["lesson_progress"] == 1
    dash2 = client.get("/api/progress/dashboard").json()
    assert dash2["summary"]["completed_chapters"] == 1
    # Crucial acceptance rule: opening/completing a lesson does NOT mark chapter as mastered!
    assert dash2["summary"]["mastered_chapters"] == 0
