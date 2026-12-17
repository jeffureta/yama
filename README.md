# Yama — OpenMausBot Council Lecture-Note Scribe

**Yama** is a lightweight, OpenAI-compatible local bridge that connects **OpenMausBot** ("The Council" group chat) to **Llama 3.2 1B Instruct** running on **Google Colab**, saving structured lecture notes directly into your **Obsidian** vault—and **only when explicitly instructed by you**.

## Architecture

```
OpenMausBot ("The Council")
   │  POST /v1/chat/completions
   ▼
Yama Local Bridge (127.0.0.1:8787)
   ├─ Not addressed to Yama ──▶ Standby response (no Colab call, no file write)
   └─ Addressed to Yama (@yama / Yama, / /note)
         │
         ▼
      Google Colab (Ollama llama3.2:1b + cloudflared)
         │
         ▼
      Obsidian Vault/Council Notes/YYYY-MM-DD - <Topic>.md
```

## Quick Start

### 1. Start Llama 3.2 1B on Google Colab
1. Open [`colab/yama_colab_server.ipynb`](colab/yama_colab_server.ipynb) in Google Colab.
2. Run both cells.
3. Copy the printed `https://*.trycloudflare.com` URL.

### 2. Configure & Run the Local Bridge
```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your COLAB_OLLAMA_URL and OBSIDIAN_VAULT_PATH
.venv/bin/uvicorn yama.server:app --host 127.0.0.1 --port 8787
```

### 3. Run Automated Tests
```bash
.venv/bin/pytest -q --tb=short
```
