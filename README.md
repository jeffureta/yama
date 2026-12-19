# Yama — OpenMausBot Council Lecture-Note Scribe

**Yama** is a lightweight, OpenAI-compatible local bridge that connects **OpenMausBot** ("The Council" group chat) to **Llama 3.2 1B Instruct** running on **Google Colab**, saving structured lecture notes directly into your **Obsidian** vault—and **only when explicitly instructed by you**.

## Architecture

```
OpenMausBot ("The Council")
   │  POST /v1/chat/completions
   ▼
Yama Local Bridge (127.0.0.1:8787)
   ├─ Not addressed to Yama ──▶ Silent (no Colab call, no file write)
   └─ Addressed to Yama (@yama / Yama, / /note)
         │
         ├─ Colab offline ──▶ Auto-opens Colab notebook & waits for /colab/register
         ▼
      Google Colab (Ollama llama3.2:1b + cloudflared)
         │
         ▼
      Obsidian Vault/Council Notes/YYYY-MM-DD - <Topic>.md
         │
         ▼
      Short confirmation: "Done! Lecture notes saved to Obsidian: <filename>."
```

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your COLAB_NOTEBOOK_URL / COLAB_OLLAMA_URL and OBSIDIAN_VAULT_PATH
```

## Usage

### 1. Configure On-Demand Google Colab
1. Open [`colab/yama_colab_server.ipynb`](colab/yama_colab_server.ipynb) in Google Colab and save a copy to your Drive.
2. Copy your Colab notebook URL into `.env` as `COLAB_NOTEBOOK_URL`.
3. When you summon `@yama` while Colab is offline, Yama automatically opens the notebook in your browser; run both cells and it will auto-register its `trycloudflare.com` URL with `http://127.0.0.1:8787/colab/register`.

### 2. Run the Local Bridge
```bash
.venv/bin/uvicorn yama.server:app --host 127.0.0.1 --port 8787
```

### 3. Run Automated Tests
```bash
.venv/bin/pytest -q --tb=short
```

## License
MIT — see [LICENSE](LICENSE).

## Contributing & Security
- Contributions are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md).
- To report a security issue privately, see [SECURITY.md](SECURITY.md).

<!-- kat:coffee:start -->
### ☕ Buy Me a Coffee

- [Stripe](https://buy.stripe.com/fZu5kD4IrgmI6ss2Jt0Ba00)
- [PayPal](https://paypal.me/jeffureta)
<!-- kat:coffee:end -->
