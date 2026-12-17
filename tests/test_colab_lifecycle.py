import asyncio
import pytest

from yama.colab_lifecycle import ColabLifecycleError, ColabLifecycleManager


async def test_ensure_ready_returns_immediately_when_alive():
    opened = []

    async def fake_probe(url: str) -> bool:
        return url == "https://alive.trycloudflare.com"

    manager = ColabLifecycleManager(
        initial_url="https://alive.trycloudflare.com",
        notebook_url="https://colab.research.google.com/drive/123",
        probe_fn=fake_probe,
        browser_opener=lambda u: opened.append(u) or True,
    )

    url = await manager.ensure_ready()
    assert url == "https://alive.trycloudflare.com"
    assert opened == []


async def test_ensure_ready_opens_browser_and_waits_for_register():
    opened = []

    async def fake_probe(url: str) -> bool:
        return False

    manager = ColabLifecycleManager(
        initial_url="",
        notebook_url="https://colab.research.google.com/drive/123",
        boot_timeout=2.0,
        probe_fn=fake_probe,
        browser_opener=lambda u: opened.append(u) or True,
    )

    async def register_soon():
        await asyncio.sleep(0.05)
        manager.register("https://new-tunnel.trycloudflare.com/")

    task = asyncio.create_task(register_soon())
    url = await manager.ensure_ready()
    await task

    assert opened == ["https://colab.research.google.com/drive/123"]
    assert url == "https://new-tunnel.trycloudflare.com"
    assert manager.current_url == "https://new-tunnel.trycloudflare.com"


async def test_ensure_ready_raises_on_timeout():
    async def fake_probe(url: str) -> bool:
        return False

    manager = ColabLifecycleManager(
        initial_url="",
        notebook_url="https://colab.research.google.com/drive/123",
        boot_timeout=0.05,
        probe_fn=fake_probe,
        browser_opener=lambda u: True,
    )

    with pytest.raises(ColabLifecycleError, match="timed out"):
        await manager.ensure_ready()


async def test_ensure_ready_raises_when_notebook_url_missing():
    async def fake_probe(url: str) -> bool:
        return False

    manager = ColabLifecycleManager(
        initial_url="",
        notebook_url="",
        probe_fn=fake_probe,
        browser_opener=lambda u: True,
    )

    with pytest.raises(ColabLifecycleError, match="COLAB_NOTEBOOK_URL"):
        await manager.ensure_ready()


def test_register_rejects_invalid_url():
    manager = ColabLifecycleManager(initial_url="", notebook_url="")
    with pytest.raises(ValueError, match="http"):
        manager.register("not-a-url")
