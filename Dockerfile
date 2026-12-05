# ==============================================================================
# YETI MATH LAB – Multi-stage Docker image for Hugging Face Spaces (port 7860)
# Works on Hugging Face Spaces (Docker SDK), Render, Railway, and local Docker.
# ==============================================================================

# --- Stage 1: Build React + TypeScript + Vite Frontend ---
FROM node:22-slim AS frontend-builder
WORKDIR /build/frontend

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# --- Stage 2: Python FastAPI + SymPy Runtime (HF Spaces non-root UID 1000) ---
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    HOME=/home/user

RUN useradd -m -u 1000 user

WORKDIR /app

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/backend/requirements.txt

COPY backend/app /app/backend/app
COPY CURRICULUM_SOURCES.md /app/CURRICULUM_SOURCES.md
COPY --from=frontend-builder /build/frontend/dist /app/frontend/dist

RUN mkdir -p /app/data && chown -R user:user /app

USER user

# Default local SQLite path inside writable /app/data.
# Set DATABASE_URL in Hugging Face Space Secrets (e.g. free Neon/Supabase PostgreSQL)
# to persist student progress permanently across container rebuilds.
ENV DATABASE_URL="sqlite:////app/data/yeti_math_lab.db"

EXPOSE 7860

CMD ["sh", "-c", "uvicorn app.main:app --app-dir /app/backend --host 0.0.0.0 --port ${PORT:-7860}"]
