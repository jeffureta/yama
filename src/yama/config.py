"""Configuration settings for the Yama local bridge."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class YamaSettings(BaseSettings):
    """Runtime configuration loaded from environment variables or .env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    colab_ollama_url: str = "http://127.0.0.1:11434"
    colab_notebook_url: str = ""
    colab_boot_timeout: float = 180.0
    ollama_model: str = "llama3.2:1b"
    obsidian_vault_path: Path = Path("./vault")
    obsidian_subfolder: str = "Council Notes"
    yama_host: str = "127.0.0.1"
    yama_port: int = 8787
