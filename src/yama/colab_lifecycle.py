"""On-demand Google Colab compute lifecycle manager for Yama."""

import asyncio
import webbrowser
from collections.abc import Awaitable, Callable

import httpx


class ColabLifecycleError(RuntimeError):
    """Raised when Colab compute cannot be activated or reached in time."""


async def _default_probe(url: str) -> bool:
    """Return True if the Colab Ollama endpoint responds to /v1/models."""
    if not url:
        return False
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{url.rstrip('/')}/v1/models")
            return resp.status_code == 200
    except httpx.HTTPError:
        return False


class ColabLifecycleManager:
    """Manages on-demand Colab activation and dynamic tunnel URL registration."""

    def __init__(
        self,
        initial_url: str,
        notebook_url: str,
        boot_timeout: float = 180.0,
        probe_fn: Callable[[str], Awaitable[bool]] | None = None,
        browser_opener: Callable[[str], bool] | None = None,
    ) -> None:
        self.current_url = initial_url.rstrip("/") if initial_url else ""
        self.notebook_url = notebook_url.strip()
        self.boot_timeout = boot_timeout
        self._probe_fn = probe_fn or _default_probe
        self._browser_opener = browser_opener or webbrowser.open
        self._registered_event = asyncio.Event()

    async def is_alive(self) -> bool:
        """Check whether the currently registered Colab endpoint is reachable."""
        return await self._probe_fn(self.current_url)

    def register(self, url: str) -> str:
        """Validate and store a newly registered Colab tunnel URL."""
        cleaned = url.strip().rstrip("/")
        if not (cleaned.startswith("http://") or cleaned.startswith("https://")):
            raise ValueError("Colab tunnel URL must start with http:// or https://")
        self.current_url = cleaned
        self._registered_event.set()
        return self.current_url

    async def ensure_ready(self) -> str:
        """Ensure Colab is online, opening the notebook and waiting if needed."""
        if await self.is_alive():
            return self.current_url

        if not self.notebook_url:
            raise ColabLifecycleError(
                "Colab is offline and COLAB_NOTEBOOK_URL is not configured."
            )

        self._registered_event.clear()
        self._browser_opener(self.notebook_url)

        try:
            await asyncio.wait_for(
                self._registered_event.wait(),
                timeout=self.boot_timeout,
            )
        except TimeoutError as exc:
            raise ColabLifecycleError(
                f"Colab compute startup timed out after {int(self.boot_timeout)}s."
            ) from exc

        return self.current_url
