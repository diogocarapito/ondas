# Claude Code kickoff prompt — ondas

Paste the block below into Claude Code from the root of an empty repo that already contains `PRD.md` and `TECH_SPEC.md` (put them in `docs/specs/` or the repo root).

---

```
You are building "ondas", an open-source, cross-platform (macOS/Windows/Linux) desktop app in Python 3.12 + PySide6:
a LOW-LATENCY audio monitor (MOTU M2 input → any output, e.g. MacBook headphones) with real-time oscilloscope,
spectrum analyser and spectrogram, plus MIDI note & chord recognition (M-VAVE FM-1 over USB-C).

Read PRD.md and TECH_SPEC.md completely before writing any code. They are the source of truth.

Non-negotiables:
1. Latency is the #1 requirement. The audio engine runs in its own process (TECH_SPEC §4–5).
   Nothing in src/ondas/engine/ may import Qt, pyqtgraph or mido. Callbacks never allocate, lock, log or print.
2. Visuals pull from the shared-memory tap and may drop frames; audio never waits for the GUI.
3. Every phase ends with its exit criteria from TECH_SPEC §16 met and verified (tests, benchmark output pasted
   into docs/DECISIONS.md). If the Phase 2 latency/xrun targets are missed, stop and propose the native-core
   fallback (TECH_SPEC §5.9) before building the GUI.
4. Packaging uses Briefcase (not PyInstaller). Licence MIT. English code, docs and UI (strings via tr()).
5. Keep CHANGELOG.md (Keep a Changelog) updated under [Unreleased] with every user-visible change.

Workflow:
- Start with Phase 0. First create CLAUDE.md from TECH_SPEC §15, then show me a short plan for the phase
  (files to create, tests to write) and wait for my OK before implementing.
- Work phase by phase. At the end of each phase: run ruff, mypy and pytest, summarise what was built,
  list anything that needs testing on my real hardware (MacBook M3 Pro + MOTU M2 + FM-1), and give me the
  exact commands to run (e.g. `uv run python tools/latency_probe.py`, `uv run python tools/soak_test.py`).
- Ask before adding any dependency not listed in TECH_SPEC §2.
- My GitHub username is diogocarapito; repo name "ondas"; site at https://diogocarapito.github.io/ondas.

UI direction: "Lab Bench" in the logo colours (PRD §6, TECH_SPEC §8): dark instrument UI, top device toolbar,
left rail meters + routing, centre 2×2 grid (Scope, Spectrum, Spectrogram, Goniometer), right rail MIDI (big chord,
note chips, mini piano, event log), status bar with latency/xruns. Use the DARK/LIGHT tokens in TECH_SPEC §8 exactly.
Logo: "Chromatic ring" (12-note ring with the C–E–G triad lit + 3:2 Lissajous). I'll put the brand kit files in
resources/ (ondas.icns, ondas.ico, ondas-16…512.png, SVGs) and docs/assets/ (wordmark SVGs, favicon.ico).
```

---

## Short follow-up prompts per phase

- **Phase 1:** "Implement Phase 1 (engine, CLI only). Before coding, show the EngineConfig/EngineStatus dataclasses and the shared-memory layout. Include `tools/latency_probe.py` and `tools/soak_test.py`."
- **Phase 2:** "Implement Mode B (dual-stream + drift compensator) and Mode C. Write `test_drift.py` first. Then give me the commands to benchmark M2 → MacBook headphones at Ultra/Low/Safe and record results in docs/DECISIONS.md."
- **Phase 3–4:** "Build the GUI shell and visual panels following the chosen UI concept. Run the soak test with all views visible and report xruns + callback p99."
- **Phase 5:** "Implement MIDI + chord recognition. Write `tests/data/chords.yaml` (≥200 voicings) and `test_chords.py` before `chords.py`."
- **Phase 6:** "Set up Briefcase builds, release.yml, pages.yml and the docs/ site (index, versions, changelog) — plain HTML/CSS like my mimufs site. Tag v0.1.0-rc1 to test the pipeline."
