# Changelog

All notable changes to `caydence` are documented here.

## [1.0.0] - 2026-12-21
### Security & Legal
- Aligned `pyproject.toml` license to `AGPL-3.0-or-later` matching root `LICENSE`.
- Removed duplicate `pipelines/youtube_story/LICENSE`, `legacy/voxstudio/LICENSE`, and stale `pipelines/youtube_story/REPO_REVIEW.md`.
- Added non-root `USER appuser` in `Dockerfile` and scoped `permissions: contents: read` at workflow level in `.github/workflows/package-release.yml`.
- Made `_ensure_perth_works()` fail closed unless `CAYDENCE_ALLOW_UNWATERMARKED=1` is explicitly set.

### Fixed
- Fixed `chatterbox-tts` Windows environment marker in `requirements.txt`.
- Replaced 24 silent `except: pass` handlers with `logging.warning(...)`.
- Flattened `modules/cue_sheet.py` `AudioDramaProducer.produce` nesting depth (9 -> 1) via helper methods.
- Fixed `pipelines/youtube_story/` carry-over bugs: removed Windows-only `venv\Scripts\python.exe` re-exec and strict Python 3.11 gate, replaced `"Error" in script` check with empty-check + raised `RuntimeError` in `generator.py`, added cross-platform `edit` opener, and replaced `temp_{i}.wav` CWD leak with `tempfile` + `try/finally` cleanup and failure reporting.
- Fixed stale `.agents/rules/` reference in `README.md` and documented `edge-tts` non-commercial scope & `voxstudio` legacy stub status.
