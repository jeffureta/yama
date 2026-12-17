from fastapi.testclient import TestClient

from yama.colab_lifecycle import ColabLifecycleError, ColabLifecycleManager
from yama.config import YamaSettings
from yama.server import create_app


class _FakeColabClient:
    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.calls = 0
        self.last_base_url: str | None = None

    async def complete(
        self, messages: list[dict[str, str]], base_url: str | None = None
    ) -> str:
        self.calls += 1
        self.last_base_url = base_url
        return self.reply


def _alive_lifecycle(url: str = "https://alive.trycloudflare.com") -> ColabLifecycleManager:
    async def always_alive(_: str) -> bool:
        return True

    return ColabLifecycleManager(
        initial_url=url,
        notebook_url="https://colab.research.google.com/drive/123",
        probe_fn=always_alive,
    )


def test_health_and_models(tmp_path):
    settings = YamaSettings(obsidian_vault_path=tmp_path)
    app = create_app(
        settings=settings,
        colab_client=_FakeColabClient(""),
        lifecycle=_alive_lifecycle(),
    )
    client = TestClient(app)

    assert client.get("/health").status_code == 200
    models_resp = client.get("/v1/models")
    assert models_resp.status_code == 200
    assert models_resp.json()["data"][0]["id"] == "llama3.2:1b"


def test_colab_register_endpoint(tmp_path):
    settings = YamaSettings(obsidian_vault_path=tmp_path)
    lifecycle = _alive_lifecycle(url="")
    app = create_app(
        settings=settings,
        colab_client=_FakeColabClient(""),
        lifecycle=lifecycle,
    )
    client = TestClient(app)

    bad = client.post("/colab/register", json={"url": "invalid-url"})
    assert bad.status_code == 400

    ok = client.post(
        "/colab/register", json={"url": "https://fresh-tunnel.trycloudflare.com/"}
    )
    assert ok.status_code == 200
    assert ok.json() == {
        "status": "registered",
        "url": "https://fresh-tunnel.trycloudflare.com",
    }
    assert lifecycle.current_url == "https://fresh-tunnel.trycloudflare.com"


def test_chat_completions_silent_when_not_summoned(tmp_path):
    fake_colab = _FakeColabClient("# Should Not Run")
    settings = YamaSettings(obsidian_vault_path=tmp_path)
    app = create_app(
        settings=settings,
        colab_client=fake_colab,
        lifecycle=_alive_lifecycle(),
    )
    client = TestClient(app)

    resp = client.post(
        "/v1/chat/completions",
        json={
            "model": "llama3.2:1b",
            "messages": [{"role": "user", "content": "O and Claude, compare LoRA vs QLoRA"}],
        },
    )
    assert resp.status_code == 200
    assert resp.json()["choices"][0]["message"]["content"] == ""
    assert fake_colab.calls == 0
    assert list(tmp_path.rglob("*.md")) == []


def test_chat_completions_saves_obsidian_note_with_concise_confirmation(tmp_path):
    fake_colab = _FakeColabClient(
        "# LoRA vs QLoRA\n\n## Core Thesis\nQLoRA quantizes base weights to 4-bit."
    )
    settings = YamaSettings(obsidian_vault_path=tmp_path, obsidian_subfolder="Council Notes")
    app = create_app(
        settings=settings,
        colab_client=fake_colab,
        lifecycle=_alive_lifecycle("https://active-colab.trycloudflare.com"),
    )
    client = TestClient(app)

    resp = client.post(
        "/v1/chat/completions",
        json={
            "model": "llama3.2:1b",
            "messages": [
                {"role": "user", "content": "Claude: QLoRA uses NF4."},
                {"role": "user", "content": "@yama take notes on LoRA vs QLoRA"},
            ],
        },
    )
    assert resp.status_code == 200
    assert fake_colab.calls == 1
    assert fake_colab.last_base_url == "https://active-colab.trycloudflare.com"

    saved_files = list((tmp_path / "Council Notes").glob("*.md"))
    assert len(saved_files) == 1
    assert "LoRA vs QLoRA" in saved_files[0].name

    reply = resp.json()["choices"][0]["message"]["content"]
    assert reply == f"Done! Lecture notes saved to Obsidian: {saved_files[0].name}."
    assert "## Core Thesis" not in reply


def test_chat_completions_returns_error_when_lifecycle_fails(tmp_path):
    class _FailingLifecycle(ColabLifecycleManager):
        async def ensure_ready(self) -> str:
            raise ColabLifecycleError("Colab compute startup timed out after 180s.")

    fake_colab = _FakeColabClient("# Should Not Run")
    settings = YamaSettings(obsidian_vault_path=tmp_path)
    app = create_app(
        settings=settings,
        colab_client=fake_colab,
        lifecycle=_FailingLifecycle(initial_url="", notebook_url=""),
    )
    client = TestClient(app)

    resp = client.post(
        "/v1/chat/completions",
        json={
            "model": "llama3.2:1b",
            "messages": [{"role": "user", "content": "@yama take notes"}],
        },
    )
    assert resp.status_code == 200
    assert "[Yama error] Colab compute startup timed out" in resp.json()["choices"][0]["message"]["content"]
    assert fake_colab.calls == 0
