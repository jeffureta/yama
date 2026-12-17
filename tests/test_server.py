from fastapi.testclient import TestClient

from yama.config import YamaSettings
from yama.server import create_app


class _FakeColabClient:
    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.calls = 0

    async def complete(self, messages: list[dict[str, str]]) -> str:
        self.calls += 1
        return self.reply


def test_health_and_models(tmp_path):
    settings = YamaSettings(obsidian_vault_path=tmp_path)
    app = create_app(settings=settings, colab_client=_FakeColabClient(""))
    client = TestClient(app)

    assert client.get("/health").status_code == 200
    models_resp = client.get("/v1/models")
    assert models_resp.status_code == 200
    assert models_resp.json()["data"][0]["id"] == "llama3.2:1b"


def test_chat_completions_standby_when_not_summoned(tmp_path):
    fake_colab = _FakeColabClient("# Should Not Run")
    settings = YamaSettings(obsidian_vault_path=tmp_path)
    app = create_app(settings=settings, colab_client=fake_colab)
    client = TestClient(app)

    resp = client.post(
        "/v1/chat/completions",
        json={
            "model": "llama3.2:1b",
            "messages": [{"role": "user", "content": "O and Claude, compare LoRA vs QLoRA"}],
        },
    )
    assert resp.status_code == 200
    assert fake_colab.calls == 0
    assert list(tmp_path.rglob("*.md")) == []


def test_chat_completions_saves_obsidian_note_when_summoned(tmp_path):
    fake_colab = _FakeColabClient(
        "# LoRA vs QLoRA\n\n## Core Thesis\nQLoRA quantizes base weights to 4-bit."
    )
    settings = YamaSettings(obsidian_vault_path=tmp_path, obsidian_subfolder="Council Notes")
    app = create_app(settings=settings, colab_client=fake_colab)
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
    saved_files = list((tmp_path / "Council Notes").glob("*.md"))
    assert len(saved_files) == 1
    assert "LoRA vs QLoRA" in saved_files[0].name
    assert "Saved lecture notes" in resp.json()["choices"][0]["message"]["content"]
