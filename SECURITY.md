# Security Policy for `yama`

## Reporting a Vulnerability

If you discover a security issue or potential credential leak vector in `yama`, please report it privately instead of opening a public issue:

- Use **GitHub Security Advisories** ("Report a vulnerability" under the repository's **Security** tab), or contact the maintainer directly.
- Include reproduction steps, affected files, and any suggested mitigation.

## Credential & Data Hygiene

- Keep `COLAB_NOTEBOOK_URL`, `COLAB_OLLAMA_URL`, and `OBSIDIAN_VAULT_PATH` in your local `.env` (gitignored), never in commits or issues.
- Bind the local bridge to `127.0.0.1` unless you intentionally configure authenticated access.
