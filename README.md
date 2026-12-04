<p align="center">
  <img src="docs/assets/ondas-wordmark-on-dark.svg" alt="ondas" width="320">
</p>

**ondas** is a free, open-source desktop app for macOS, Windows and Linux that:

- **monitors** audio from a USB interface (e.g. MOTU M2) to any output (e.g. MacBook headphones)
  with the lowest latency the platform allows,
- **visualises** it in real time: oscilloscope, spectrum analyser, spectrogram and goniometer,
- **listens to MIDI** (e.g. M-VAVE FM-1) and shows the notes and the chord you are playing.

Latency is the #1 requirement: the audio engine runs in its own process, and the
current latency and dropout count are always on screen.

> **Status:** early development (Phase 0 — skeleton). Nothing to download yet.
> Site: <https://diogocarapito.github.io/ondas>

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```sh
uv sync                     # install runtime + dev dependencies
uv run python -m ondas      # run the app
uv run briefcase dev        # run the app through Briefcase
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest
```

Design documents: [`docs/specs/PRD.md`](docs/specs/PRD.md) (what and why) and
[`docs/specs/TECH_SPEC.md`](docs/specs/TECH_SPEC.md) (how). Decisions and benchmark
results: [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Licence

[MIT](LICENSE). Bundled IBM Plex fonts are under the
[SIL Open Font License 1.1](src/ondas/resources/fonts/OFL.txt).
