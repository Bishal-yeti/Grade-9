"""
End-to-End Backend Integration Test (Phase 12):
Verifies the full 11-step student workflow INCLUDING reopening saved work
after an application restart (new SQLAlchemy engine & FastAPI app instance on the same SQLite file).
"""
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database import Base, build_engine, get_db
from app.main import create_app
from app.seed.seeder import seed_database


def _make_app_for_db(db_path: Path):
    eng = build_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(bind=eng)
    SessionCls = sessionmaker(bind=eng, autocommit=False, autoflush=False, expire_on_commit=False)
    s = SessionCls()
    seed_database(s)
    s.close()

    app = create_app()

    def override_get_db():
        db = SessionCls()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return app, eng


def test_full_11_step_student_journey_and_restart_persistence(tmp_path: Path):
    db_file = tmp_path / "persistent_student.db"
    app1, eng1 = _make_app_for_db(db_file)

    with TestClient(app1) as c1:
        # 1. Open chapter
        ch = c1.get("/api/curriculum/chapters/ch-1-2").json()
        assert ch["chapter_code"] == "1.2"
        lesson_id = ch["lessons"][0]["id"]

        # 2. Open lesson & mark completed
        les = c1.get(f"/api/curriculum/lessons/{lesson_id}").json()
        assert len(les["worked_examples"]) >= 1
        c1.post(f"/api/curriculum/lessons/{lesson_id}/complete", json={"completed": True, "time_spent_seconds": 300})

        # 3. Generate a question
        qs = c1.post("/api/questions/generate", json={"chapter_id": "ch-1-2", "difficulty": 2, "count": 1}).json()
        q = qs[0]

        # 4. Open linked workspace & solve (initially with an error)
        ws = c1.post(f"/api/workspaces/for-question/{q['id']}").json()
        ws_id = ws["id"]

        # 5. Save working
        c1.put(
            f"/api/workspaces/{ws_id}",
            json={
                "typed_steps": [{"id": "st-1", "order": 1, "expression": "x^2 + 999", "equation_latex": "x^2 + 999", "explanation": "Attempt 1"}],
                "final_answer": "x^2 + 999",
                "create_revision": True,
            },
        )

        # 6 & 7. Request AI checking & receive corrections
        check1 = c1.post(f"/api/workspaces/{ws_id}/inspect", json={"time_taken_seconds": 40}).json()
        assert check1["last_inspection"]["is_correct"] is False
        assert any(a["severity"] == "error" for a in check1["annotations"])

        # 8. Edit working to correct answer
        c1.put(
            f"/api/workspaces/{ws_id}",
            json={
                "typed_steps": [
                    {"id": "st-1", "order": 1, "expression": q["verified_solution_steps"][0]["expression"], "equation_latex": q["verified_solution_steps"][0]["expression"], "explanation": "Step 1"},
                    {"id": "st-2", "order": 2, "expression": q["correct_answer"], "equation_latex": q["correct_answer"], "explanation": "Final"},
                ],
                "final_answer": q["correct_answer"],
            },
        )

        # 9. Request another check
        check2 = c1.post(f"/api/workspaces/{ws_id}/inspect", json={"time_taken_seconds": 20}).json()
        assert check2["last_inspection"]["is_correct"] is True

        # 10. See updated progress
        prog = c1.get("/api/progress/dashboard").json()
        assert prog["summary"]["questions_attempted"] == 2
        assert prog["summary"]["questions_correct"] == 1
        assert prog["summary"]["accuracy_pct"] == 50.0
        assert prog["summary"]["completed_chapters"] == 1

    eng1.dispose()

    # 11. Restart application cleanly and reopen saved work from disk!
    app2, eng2 = _make_app_for_db(db_file)
    with TestClient(app2) as c2:
        reopened = c2.get(f"/api/workspaces/{ws_id}").json()
        assert reopened["id"] == ws_id
        assert reopened["final_answer"] == q["correct_answer"]
        assert reopened["status"] == "mastered"
        assert len(reopened["revisions"]) >= 2

        prog_after = c2.get("/api/progress/dashboard").json()
        assert prog_after["summary"]["questions_attempted"] == 2
        assert prog_after["summary"]["completed_chapters"] == 1
    eng2.dispose()
