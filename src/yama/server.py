"""OpenAI-compatible FastAPI bridge for Yama in OpenMausBot."""

import re
import time
from typing import Any, Protocol

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from yama.colab_client import ColabClientError, ColabOllamaClient
from yama.colab_lifecycle import ColabLifecycleError, ColabLifecycleManager
from yama.config import YamaSettings
from yama.obsidian_writer import save_note
from yama.prompting import build_lecture_note_messages
from yama.trigger import extract_topic_hint, is_yama_summoned


class ChatClient(Protocol):
    async def complete(
        self, messages: list[dict[str, str]], base_url: str | None = None
    ) -> str: ...


class ColabRegisterRequest(BaseModel):
    url: str


class ChatMessage(BaseModel):
    role: str
    content: Any


class ChatCompletionRequest(BaseModel):
    model: str = "llama3.2:1b"
    messages: list[ChatMessage]
    stream: bool = False


def _extract_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text"]
        return "\n".join(parts)
    return str(content)


def _extract_title(markdown: str, fallback: str | None) -> str:
    match = re.search(r"^#\s+(.+)$", markdown, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return fallback or "Council Lecture Notes"


def _openai_response(model: str, content: str) -> dict[str, Any]:
    return {
        "id": f"yama-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
    }


def create_app(
    settings: YamaSettings | None = None,
    colab_client: ChatClient | None = None,
    lifecycle: ColabLifecycleManager | None = None,
) -> FastAPI:
    """Create the FastAPI application for Yama."""
    cfg = settings or YamaSettings()
    client: ChatClient = colab_client or ColabOllamaClient(
        base_url=cfg.colab_ollama_url,
        model=cfg.ollama_model,
    )
    colab_lifecycle = lifecycle or ColabLifecycleManager(
        initial_url=cfg.colab_ollama_url,
        notebook_url=cfg.colab_notebook_url,
        boot_timeout=cfg.colab_boot_timeout,
    )

    app = FastAPI(title="Yama Bridge", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "model": cfg.ollama_model}

    @app.post("/colab/register")
    async def register_colab(req: ColabRegisterRequest) -> dict[str, str]:
        try:
            registered_url = colab_lifecycle.register(req.url)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"status": "registered", "url": registered_url}

    @app.get("/v1/models")
    async def list_models() -> dict[str, Any]:
        return {
            "object": "list",
            "data": [{"id": cfg.ollama_model, "object": "model", "owned_by": "yama"}],
        }

    @app.post("/v1/chat/completions")
    async def chat_completions(req: ChatCompletionRequest) -> dict[str, Any]:
        normalized = [{"role": m.role, "content": _extract_text(m.content)} for m in req.messages]
        latest_user = next(
            (m["content"] for m in reversed(normalized) if m["role"] == "user"),
            "",
        )

        if not is_yama_summoned(latest_user):
            return _openai_response(cfg.ollama_model, "")

        topic_hint = extract_topic_hint(latest_user)
        prompt_messages = build_lecture_note_messages(normalized, topic_hint=topic_hint)

        try:
            active_url = await colab_lifecycle.ensure_ready()
            notes_md = await client.complete(prompt_messages, base_url=active_url)
        except (ColabLifecycleError, ColabClientError) as exc:
            return _openai_response(cfg.ollama_model, f"[Yama error] {exc}")

        title = _extract_title(notes_md, fallback=topic_hint)
        saved_path = save_note(
            vault_path=cfg.obsidian_vault_path,
            subfolder=cfg.obsidian_subfolder,
            title=title,
            body=notes_md,
        )
        return _openai_response(
            cfg.ollama_model,
            f"Done! Lecture notes saved to Obsidian: {saved_path.name}.",
        )

    return app


app = create_app()
