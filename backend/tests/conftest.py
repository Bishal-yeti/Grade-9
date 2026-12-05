from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database import Base, build_engine, get_db
from app.main import create_app
from app.seed.seeder import seed_database


@pytest.fixture()
def test_db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_yeti_math.db"


@pytest.fixture()
def client(test_db_path: Path):
    db_url = f"sqlite:///{test_db_path}"
    eng = build_engine(db_url)
    Base.metadata.create_all(bind=eng)
    TestSession = sessionmaker(bind=eng, autocommit=False, autoflush=False, expire_on_commit=False)

    db = TestSession()
    seed_database(db)
    db.close()

    app = create_app()

    def override_get_db():
        s = TestSession()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    eng.dispose()
