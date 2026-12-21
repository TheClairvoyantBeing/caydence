# Security Policy

## Reporting a Vulnerability
Please report security issues privately via GitHub Security Advisories on this repository.

## Security & AI Safety Notes
- API keys (`NVIDIA_API_KEY`, `HF_TOKEN`, etc.) must be supplied via environment variables or an untracked `.env` file.
- Container images run as non-root `appuser`.
- Perth audio watermarking fails closed unless `CAYDENCE_ALLOW_UNWATERMARKED=1` is explicitly set for local debugging.
- `edge-tts` neural voices are scoped to non-commercial prototyping (`assets/voices/LICENSES.md`).
