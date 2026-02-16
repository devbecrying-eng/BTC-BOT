# Security Policy

## Reporting a Vulnerability

If you discover a security issue (for example: a leaked key in the repo, or a vulnerability in how data is handled),
please open a GitHub Security Advisory or create a private report to the maintainer.

## Secrets

Never commit API keys or tokens. Use:
- `.env` (ignored by git)
- `.streamlit/secrets.toml` (ignored by git)
