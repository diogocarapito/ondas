# CLAUDE.md — conventions for ondas

ondas is a low-latency audio monitor (MOTU M2 in → any output) with oscilloscope, spectrum,
spectrogram and MIDI chord recognition. Python 3.12 + PySide6, packaged with Briefcase,
MIT licence.

**Source of truth:** `docs/specs/PRD.md` (what/why) and `docs/specs/TECH_SPEC.md` (how).
Read both before each phase. Decisions and benchmark results: `docs/DECISIONS.md`.

## Prime directive: latency first

- Monitor latency and audio stability beat every other concern. Anything that adds latency to the
  monitor path, or lets the GUI disturb the audio callback, is a bug.
- The audio engine runs in its **own process** (TECH_SPEC §4–5). Visuals pull from the
  shared-memory tap and may drop frames; audio never waits for the GUI.
- **Never import Qt (PySide6), pyqtgraph, mido or anything that starts threads in
  `src/ondas/engine/`.** `tests/test_engine_no_qt.py` enforces this.
- **Never allocate, lock, log or print in audio callbacks** (TECH_SPEC §5.3): preallocate for the
  max block size, slice views only, `out=` on every numpy op, no f-strings / lists / dicts,
  parameter changes via double-buffer index swap, `gc.disable()` + `gc.freeze()` after setup.

## Code

- Layout: `src/ondas/` (package; runtime fonts/icons in `src/ondas/resources/`), top-level
  `resources/` = Briefcase packaging icons only, `docs/` = GitHub Pages root + `docs/specs/`.

- English for code, docs and UI. All user-facing strings through `self.tr()` / `QCoreApplication.translate()`.
- Type hints everywhere. `ruff check`, `ruff format --check`, `mypy` (strict on `engine/`, `dsp/`, `midi/`)
  and `pytest` must be clean before committing.
- DSP, chord recognition, ring buffers, limiter and drift compensator are unit-tested with synthetic
  data — no hardware needed in tests.
- Theme colours come only from `ui/theme.py` (`DARK` / `LIGHT` tokens, TECH_SPEC §8) — never hard-code hex values elsewhere.

## Dependencies

- Allowed runtime deps are listed in TECH_SPEC §2. **Never add a dependency without asking first**,
  noting it in TECH_SPEC, and checking licence compatibility with MIT (permissive deps, or LGPL
  only as dynamically-linked libraries).

## Workflow

- Work phase by phase (TECH_SPEC §16). A phase is done only when its exit criteria are met and verified.
- At the end of each phase: run ruff, mypy, pytest; summarise; list what needs testing on real
  hardware (MacBook M3 Pro + MOTU M2 + M-VAVE FM-1) with exact commands.
- Small, focused commits with Conventional Commit messages (`feat:`, `fix:`, `chore:`, `docs:`, `test:`…).
- Update `CHANGELOG.md` under `[Unreleased]` (Keep a Changelog) with every user-visible change.
- When a benchmark result changes a design decision, record it in `docs/DECISIONS.md`
  (date, numbers, decision). If Phase 2 latency/xrun targets are missed, stop and propose the
  native core (TECH_SPEC §5.9) before building the GUI.

## Commands

```sh
uv sync                      # install deps (dev group included)
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest
uv run briefcase dev         # run the app from source
uv run python -m ondas       # same, without Briefcase
```
