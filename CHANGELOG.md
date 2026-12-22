# Changelog

All notable changes to `caydence` are documented here.

## [1.1.0] - 2026-12-22
### Added
- `.github/workflows/ci.yml` running `ruff`, `mypy`, `unittest`, and wheel build smoke checks on push and pull requests with `permissions: contents: read`.
- Deterministic CPU-only synthetic WAV mastering regression tests (`tests/test_mastering_lufs.py`) asserting `-16.0 ± 0.5 LUFS` integrated loudness, `<= -1.0 dBTP` true-peak limiting, and explicit `ValueError` buffer/sample-rate guards.
- Explicit commercial TTS vs. `edge-tts` Terms-of-Service guidance in `README.md`.

### Changed
- Fixed `.github/workflows/package-release.yml` by separating `build`, CPU `torch`/`torchaudio`, and PyPI `requirements.txt` installs (resolving run `50767892723`).
- Gated heavy Docker GHCR publishing and Windows PyInstaller builds in `package-release.yml` behind `workflow_dispatch` so tag pushes run `build-and-test` cleanly without headless release failures.
- Eliminated recursion in `StoryCatalog.get_story` (`modules/pipeline/catalog.py`) with a flat single-pass lookup helper.
- Decomposed `generate_story` (`story_engine.py`), `main` (`cli.py`), `render_type3_audio` (`synthesizer.py`), `apply_aging` (`voice_engine.py`), and `run_pipeline` (`orchestrator.py`) into focused `<= 60`-line helpers with explicit `ValueError` guards.
- Cleaned up `PERTH_WATERMARK_ACTIVE` logging and return semantics in `modules/audio_engine.py` and exposed `perth_watermark_active` on `AudioEngine`.
- Updated `mypy` annotations across `catalog.py` and `orchestrator.py`.

### Fixed
- Replaced silent `except ...: pass` blocks in `pipelines/youtube_story/src/utils.py` with `logger.warning(...)`.
- Added missing optional `torch` import guard in `modules/audio_engine.py`.
- Fixed undefined `measured_lufs` in `AudioSynthesizer.render_type3_audio` by measuring loudness on the mastered output file.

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
