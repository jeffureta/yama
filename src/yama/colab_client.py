"""Async HTTP client for Ollama running on Google Colab behind a tunnel."""

import httpx


class ColabClientError(RuntimeError):
    """Raised when the Colab Ollama endpoint cannot be reached or returns invalid data."""


class ColabOllamaClient:
    """Thin OpenAI-compatible client for Colab-hosted Ollama."""

    def __init__(self, base_url: str, model: str, timeout: float = 60.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    async def complete(
        self, messages: list[dict[str, str]], base_url: str | None = None
    ) -> str:
        """Send chat messages to Colab Ollama and return assistant text."""
        target_base = (base_url or self.base_url).rstrip("/")
        url = f"{target_base}/v1/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ColabClientError(
                f"Colab Ollama endpoint is unreachable ({target_base}): {exc}"
            ) from exc

        data = response.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ColabClientError("Unexpected response payload from Colab Ollama.") from exc
