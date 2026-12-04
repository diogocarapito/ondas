# Decisions log

Design decisions and the benchmark numbers behind them. Newest first.

## 2026-12-04 — Licence: MIT instead of GPL-3.0-or-later

- **Decision:** ondas is released under the MIT licence.
- **Why:** owner's choice at project start.
- **Compatibility check:** every runtime dependency is permissive or LGPL used as a
  dynamically-linked library: PySide6 / Qt (LGPL-3.0, shipped as separate shared libraries
  in the Briefcase bundle, replaceable by the user), pyqtgraph (MIT), numpy (BSD-3),
  sounddevice (MIT) + PortAudio (MIT), mido (MIT), python-rtmidi (MIT), platformdirs (MIT),
  packaging (Apache-2.0/BSD). Bundled fonts: IBM Plex (OFL-1.1, licence shipped next to them).
- **Spec changes:** PRD §1/§5, TECH_SPEC §2/§3/§15 and the kickoff prompt updated.

## 2026-12-04 — Dependencies approved beyond TECH_SPEC §2

- `markdown` (BSD-3, dev only) for `tools/build_site.py` (CHANGELOG → changelog.html).
- IBM Plex Sans + Plex Mono TTFs (OFL-1.1), Regular/Medium/Bold, bundled in
  `src/ondas/resources/fonts/` so Briefcase packages them with the app.

## 2026-12-04 — Repository layout

- Specs (`PRD.md`, `TECH_SPEC.md`, `KICKOFF_PROMPT.md`) live in `docs/specs/`.
  `pages.yml` (Phase 6) must deploy only the site files, not `docs/specs/`.
- Runtime resources (fonts, window icons) live inside the package at `src/ondas/resources/`
  so `briefcase` bundles them via `sources = ["src/ondas"]`. Packaging icons
  (`ondas.icns`, `ondas.ico`, `ondas-16…512.png`) stay in the top-level `resources/`
  as Briefcase's `icon = "resources/ondas"` expects.
