import httpx
import pytest
import respx

from yama.colab_client import ColabClientError, ColabOllamaClient


@respx.mock
async def test_colab_client_returns_assistant_content():
    respx.post("https://test-tunnel.trycloudflare.com/v1/chat/completions").mock(
        return_value=httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": "# Notes\n\n## Core Thesis\nDone."}}
                ]
            },
        )
    )
    client = ColabOllamaClient(
        base_url="https://test-tunnel.trycloudflare.com",
        model="llama3.2:1b",
    )
    content = await client.complete([{"role": "user", "content": "summarize"}])
    assert "# Notes" in content


@respx.mock
async def test_colab_client_raises_friendly_error_when_unreachable():
    respx.post("https://down.trycloudflare.com/v1/chat/completions").mock(
        side_effect=httpx.ConnectError("Connection refused")
    )
    client = ColabOllamaClient(base_url="https://down.trycloudflare.com", model="llama3.2:1b")
    with pytest.raises(ColabClientError, match="unreachable"):
        await client.complete([{"role": "user", "content": "summarize"}])
