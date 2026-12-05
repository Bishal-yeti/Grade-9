from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import ROOT_DIR, get_settings
from .database import SessionLocal, init_db
from .routers import curriculum, mistakes, practice, progress, questions, settings as settings_router, workspace
from .seed.seeder import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    cfg = get_settings()
    app = FastAPI(
        title=cfg.app_name,
        version=cfg.app_version,
        description="Complete educational platform for Nepal CDC Grade 9 Optional Mathematics (2081/2082).",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origin_list + ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(curriculum.router)
    app.include_router(questions.router)
    app.include_router(workspace.router)
    app.include_router(practice.router)
    app.include_router(mistakes.router)
    app.include_router(progress.router)
    app.include_router(settings_router.router)

    @app.get("/api/health")
    def health_check():
        return {"status": "ok", "app": cfg.app_name, "version": cfg.app_version}

    # Serve built React frontend in single-container production deployments (e.g. Hugging Face Spaces)
    frontend_dist = ROOT_DIR / "frontend" / "dist"
    if frontend_dist.exists() and (frontend_dist / "index.html").exists():
        assets_dir = frontend_dist / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        def serve_spa(full_path: str):
            if full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="API endpoint not found")
            candidate = (frontend_dist / full_path).resolve()
            if full_path and candidate.is_file() and str(candidate).startswith(str(frontend_dist.resolve())):
                return FileResponse(candidate)
            return FileResponse(frontend_dist / "index.html")

    return app


app = create_app()
