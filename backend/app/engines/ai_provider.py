"""
Modular AI Provider Architecture.
Supports configurable providers via environment variables (openai, gemini, ollama)
while keeping deterministic symbolic inspection as the always-available, zero-key foundation.
Never hardcodes API keys and never fakes LLM responses when an external API is unavailable.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from ..config import get_settings


@dataclass
class ProviderStatus:
    active_provider: str
    mode: str  # "deterministic_local" | "external_llm" | "fallback_deterministic"
    configured: bool
    model: str
    vision_ocr_available: bool
    notice: str


class AIProviderService:
    def __init__(self, provider_override: str | None = None):
        self.settings = get_settings()
        self.provider = (provider_override or self.settings.ai_provider or "deterministic").lower().strip()

    def get_status(self) -> ProviderStatus:
        if self.provider == "openai":
            if self.settings.openai_api_key:
                return ProviderStatus(
                    active_provider="openai",
                    mode="external_llm",
                    configured=True,
                    model=self.settings.openai_model,
                    vision_ocr_available=True,
                    notice="OpenAI-compatible provider configured via OPENAI_API_KEY; paired with SymPy deterministic verification.",
                )
            return ProviderStatus(
                active_provider="openai",
                mode="fallback_deterministic",
                configured=False,
                model="sympy-deterministic-v1",
                vision_ocr_available=False,
                notice="OPENAI_API_KEY is not set. Falling back cleanly to local SymPy deterministic verification & step inspector.",
            )

        if self.provider == "gemini":
            if self.settings.gemini_api_key:
                return ProviderStatus(
                    active_provider="gemini",
                    mode="external_llm",
                    configured=True,
                    model=self.settings.gemini_model,
                    vision_ocr_available=True,
                    notice="Gemini provider configured via GEMINI_API_KEY; paired with SymPy deterministic verification.",
                )
            return ProviderStatus(
                active_provider="gemini",
                mode="fallback_deterministic",
                configured=False,
                model="sympy-deterministic-v1",
                vision_ocr_available=False,
                notice="GEMINI_API_KEY is not set. Falling back cleanly to local SymPy deterministic verification & step inspector.",
            )

        if self.provider == "ollama":
            return ProviderStatus(
                active_provider="ollama",
                mode="external_llm",
                configured=True,
                model=self.settings.ollama_model,
                vision_ocr_available=False,
                notice=f"Local Ollama configured at {self.settings.ollama_base_url}; falls back to SymPy deterministic inspector if unreachable.",
            )

        return ProviderStatus(
            active_provider="deterministic",
            mode="deterministic_local",
            configured=True,
            model="sympy-deterministic-v1",
            vision_ocr_available=False,
            notice="Running in 100% local deterministic mode (SymPy + rule-based pedagogical engine). Configure OPENAI_API_KEY, GEMINI_API_KEY, or Ollama in .env for external LLM enrichment & vision handwriting OCR.",
        )

    async def enrich_pedagogical_note(
        self,
        question_prompt: str,
        student_steps: list[dict[str, Any]],
        deterministic_summary: str,
    ) -> tuple[str | None, str]:
        """
        Optionally enriches human-readable feedback via configured external LLM.
        Returns (optional_enrichment_text, provider_used_label).
        Never suppresses failures silently — reports fallback cleanly.
        """
        status = self.get_status()
        if status.mode != "external_llm":
            return None, "deterministic_sympy"

        prompt = (
            "You are a Nepal Grade 9 Optional Mathematics teacher (CDC 2081/2082 syllabus). "
            "Give a concise 2-sentence encouraging pedagogical tip based ONLY on this verified SymPy analysis. "
            "Do NOT contradict the SymPy mathematical verdict.\n"
            f"Question: {question_prompt}\n"
            f"Student steps: {student_steps}\n"
            f"Verified SymPy analysis: {deterministic_summary}"
        )

        try:
            if self.provider == "openai":
                async with httpx.AsyncClient(timeout=12.0) as client:
                    resp = await client.post(
                        f"{self.settings.openai_base_url.rstrip('/')}/chat/completions",
                        headers={"Authorization": f"Bearer {self.settings.openai_api_key}"},
                        json={
                            "model": self.settings.openai_model,
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": 180,
                            "temperature": 0.2,
                        },
                    )
                    resp.raise_for_status()
                    text = resp.json()["choices"][0]["message"]["content"].strip()
                    return text, f"openai:{self.settings.openai_model}+sympy"

            if self.provider == "gemini":
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{self.settings.gemini_model}:generateContent?key={self.settings.gemini_api_key}"
                )
                async with httpx.AsyncClient(timeout=12.0) as client:
                    resp = await client.post(
                        url,
                        json={"contents": [{"parts": [{"text": prompt}]}]},
                    )
                    resp.raise_for_status()
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    return text, f"gemini:{self.settings.gemini_model}+sympy"

            if self.provider == "ollama":
                async with httpx.AsyncClient(timeout=12.0) as client:
                    resp = await client.post(
                        f"{self.settings.ollama_base_url.rstrip('/')}/api/generate",
                        json={"model": self.settings.ollama_model, "prompt": prompt, "stream": False},
                    )
                    resp.raise_for_status()
                    return resp.json().get("response", "").strip() or None, f"ollama:{self.settings.ollama_model}+sympy"
        except Exception as exc:
            return (
                f"External AI provider ({self.provider}) was unreachable ({type(exc).__name__}); "
                "results below are 100% verified by the local SymPy mathematical engine.",
                "fallback_deterministic_sympy",
            )

        return None, "deterministic_sympy"

    def analyze_handwriting_pages(
        self,
        canvas_pages: list[dict[str, Any]],
        existing_ocr: list[dict[str, Any]] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Preserves student-reviewed handwriting OCR transcriptions and flags pages that have
        handwritten strokes without a verified transcription so the system NEVER silently guesses
        unclear handwriting.
        """
        existing_by_page = {item.get("page_id"): item for item in (existing_ocr or []) if item.get("page_id")}
        results: list[dict[str, Any]] = []
        status = self.get_status()

        for page in canvas_pages or []:
            page_id = page.get("page_id", "page-1")
            strokes = page.get("strokes", [])
            objects = page.get("objects", [])
            text_objects = [o.get("text", "") for o in objects if o.get("type") == "text" and o.get("text")]
            prev = existing_by_page.get(page_id, {})

            student_edited = (prev.get("student_edited_text") or "").strip()
            if student_edited:
                results.append({
                    "page_id": page_id,
                    "stroke_count": len(strokes),
                    "raw_text": prev.get("raw_text", student_edited),
                    "student_edited_text": student_edited,
                    "confidence": 1.0,
                    "uncertain": False,
                    "note": "Student-reviewed mathematical transcription used for symbolic checking.",
                })
            elif text_objects:
                joined = "\n".join(text_objects)
                results.append({
                    "page_id": page_id,
                    "stroke_count": len(strokes),
                    "raw_text": joined,
                    "student_edited_text": joined,
                    "confidence": 0.95,
                    "uncertain": len(strokes) > 0,
                    "note": (
                        "Canvas text labels extracted; freehand strokes also present—please review or type uncertain symbols."
                        if len(strokes) > 0
                        else "Canvas text expressions extracted cleanly."
                    ),
                })
            elif len(strokes) > 0:
                results.append({
                    "page_id": page_id,
                    "stroke_count": len(strokes),
                    "raw_text": "",
                    "student_edited_text": "",
                    "confidence": 0.0,
                    "uncertain": True,
                    "note": (
                        "Handwritten strokes detected on canvas. Local deterministic mode does not guess unclear symbols—"
                        "review & enter your handwritten expression in the OCR Review box (or configure a vision LLM provider in Settings)."
                        if not status.vision_ocr_available
                        else "Handwritten strokes ready for vision OCR review; confirm transcription before finalizing."
                    ),
                })
        return results
