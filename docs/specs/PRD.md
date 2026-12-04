# ondas — Product Requirements Document (PRD)

> **Working name:** `ondas` (Portuguese for "waves"). Rename freely: search-and-replace `ondas` across both docs.
> **Owner:** Diogo Carapito · **Status:** Draft v0.1 · **Date:** 2026-12-04
> **Companion document:** `TECH_SPEC.md` (how it is built). This file says *what* and *why*.

---

## 1. Summary

`ondas` is a free, open-source, cross-platform desktop app (Python + PySide6) that:

1. **Monitors** audio from a USB audio interface (reference device: **MOTU M2**) to any output device (reference: **MacBook built-in headphone jack**), with **the lowest latency the platform allows**.
2. **Visualises** that audio in real time: **oscilloscope**, **spectrum analyser** and **spectrogram**, each with several visual styles.
3. **Listens to MIDI** from a USB-C class-compliant controller or synth (reference device: **M-VAVE FM-1**) and shows **notes, velocities and the recognised chord** in real time.

It is published on GitHub (MIT) with a small **GitHub Pages** site holding downloads for **macOS, Windows and Linux**, a version list and the changelog — same pattern as the `mimufs` project.

## 2. Guiding principle: latency first

**Latency is the #1 product requirement.** When a feature, visual effect or convenience conflicts with monitor latency or audio stability, latency wins.

- The monitor path (input → output) must **never** wait on the GUI, the visualisations, MIDI handling, disk or network.
- Visualisations are allowed to **drop frames**; audio is never allowed to drop samples because of them.
- The user must always be able to **see** the current latency and any dropouts (xruns), so "low latency" is a measured fact, not a claim.

### 2.1 Latency targets (acceptance criteria)

"Monitor latency" = time from an analogue signal entering the M2 input to it leaving the selected output, as estimated from driver-reported latencies + buffer sizes + internal ring-buffer fill (see TECH_SPEC §5).

| Scenario (48 kHz) | Target | Hard limit | Dropouts |
|---|---|---|---|
| macOS, M2 in → MacBook headphones, "Ultra" preset | **≤ 8 ms** | ≤ 12 ms | 0 xruns in 10 min with all 3 visualisations open |
| macOS, M2 in → M2 out (same device) | ≤ 5 ms | ≤ 8 ms | 0 xruns in 10 min |
| Windows, M2 via MOTU ASIO | ≤ 8 ms | ≤ 12 ms | 0 xruns in 10 min |
| Windows, WASAPI shared (fallback) | ≤ 30 ms | ≤ 40 ms | 0 xruns in 10 min |
| Linux, ALSA/PipeWire | ≤ 12 ms | ≤ 20 ms | 0 xruns in 10 min |
| Visual latency (audio event → pixels) | ≤ 1 frame + FFT window | ≤ 50 ms | — |
| MIDI note-on → key lit + chord shown | ≤ 20 ms | ≤ 35 ms | — |

If pure Python cannot meet the macOS hard limit in testing, the engine is swapped for a native core (TECH_SPEC §5.7) — the product requirement does not move.

### 2.2 Honest UX about latency

- Status bar always shows: **sample rate · buffer size · estimated monitor latency (ms) · xrun counter · CPU load of the audio engine**.
- If the user picks a **Bluetooth** output (AirPods etc.), show a clear warning: Bluetooth adds ~150–250 ms and is not suitable for monitoring.
- Help text explains that the **M2's own MON button + its headphone jack is zero-latency hardware monitoring**; `ondas` is for when you want to monitor on *another* device (e.g. the MacBook jack) or monitor + analyse at the same time.

## 3. Users and use cases

| User | Need |
|---|---|
| Home musician / producer (primary: Diogo) | Play a synth or guitar into the M2, hear it on headphones plugged into the laptop, see waveform/spectrum, see which chord they are playing. |
| Maker / electronics tinkerer | Use the audio interface as a cheap scope + spectrum analyser for DIY synths, pedals, signal generators (frequency, harmonics, clipping). |
| Learner / teacher of music theory | Play chords on a MIDI keyboard and see note names, intervals and chord name, plus harmonics in the spectrum. |
| Audio-curious users | Explore sound visually with good-looking real-time visuals. |

### Key user stories (MVP)

- **US-1** As a user, I plug in the M2, open the app, pick input "MOTU M2" and output "MacBook Pro Speakers/Headphones", press **Monitor**, and hear myself with no perceptible delay.
- **US-2** As a user, I choose which input channels go to which ear (In 1 → L+R, In 2 → L+R, In 1 → L / In 2 → R, stereo pair).
- **US-3** As a user, I set a monitor volume with a **safe default (muted / −∞)** and a limiter protecting my ears.
- **US-4** As a user, I see an oscilloscope with a stable, triggered waveform.
- **US-5** As a user, I see a spectrum analyser with log frequency axis, dB scale, peak hold and note labels.
- **US-6** As a user, I see a scrolling spectrogram with a colour map I can choose.
- **US-7** As a user, I plug in the FM-1 via USB-C and the app detects it automatically (hot-plug) and shows the keys I press on an on-screen keyboard plus the chord name (e.g. "Cmaj7", "Am/C", "G7sus4").
- **US-8** As a user, I pick a latency preset (Ultra / Low / Safe) and immediately see the new latency estimate and whether xruns occur.
- **US-9** As a user, my device choices, layout and visual settings are remembered between sessions.
- **US-10** As a user, I am told when a new version is available (opt-out), with a link to the changelog — no other network traffic.

## 4. Scope

### 4.1 MVP — v0.1.0

**Audio I/O & monitoring**
- Enumerate audio host APIs and devices; select input device, output device, sample rate (44.1/48/88.2/96 kHz), buffer size.
- Latency presets: **Ultra** (32–64 frames), **Low** (128), **Safe** (256–512). Custom value in advanced settings.
- Input channel routing matrix to stereo output (presets above + per-channel gain, mute, polarity invert).
- Monitor on/off toggle (keyboard shortcut **M**), master monitor volume, safety limiter (always on; −1 dBFS ceiling), **starts muted**.
- Same-device and cross-device monitoring (M2 in → MacBook out) with clock-drift compensation.
- Device hot-plug: detect disconnect, stop cleanly, offer reconnect without restarting the app.
- Feedback guard: if input and output could create acoustic feedback (built-in mic → built-in speakers), warn and keep muted.

**Meters**
- Per-input peak + RMS meters with clip indicator (latching, click to reset), dBFS scale.

**Oscilloscope**
- Time-domain trace per channel (overlay or stacked).
- Trigger: off / auto / normal / single; rising/falling edge; level; channel source; pre-trigger.
- Timebase (0.1 ms – 500 ms / div), vertical scale, DC offset removal toggle.
- Styles: **Line**, **Phosphor/persistence** (CRT-like decay), **Filled**.
- **XY / goniometer** mode for stereo (Lissajous, phase correlation meter).

**Spectrum analyser**
- FFT sizes 512 – 32768, windows: Hann, Blackman-Harris, Flat-top, Rectangular.
- Log/linear frequency axis, dB range adjustable, averaging (off / exponential / peak-hold with decay).
- Styles: **Line**, **Filled**, **Bars (1/3-octave and 1/6-octave)**.
- Note-name labels on the frequency axis (A4 = 440 Hz configurable), cursor readout (Hz, dB, nearest note ± cents).
- **Low-latency mode**: small FFT + overlap so spectral response time stays short; UI shows the trade-off (time vs frequency resolution) in plain words.

**Spectrogram**
- Scrolling (right-to-left or top-to-bottom), log/linear frequency, dB range, speed.
- Colour maps: Magma, Inferno, Viridis, Grayscale, "Phosphor".
- Pause/freeze, cursor readout.

**MIDI**
- List MIDI input ports, auto-select a known controller (FM-1) or the first available; hot-plug detection.
- Show: on-screen piano keyboard (range auto-fits played notes, default C2–C7), velocity per key, sustain pedal state, current note names, **chord name**, intervals, MIDI channel, CC monitor (last N messages), event log panel.
- Chord recognition handles triads, 6ths, 7ths, 9/11/13 extensions, sus2/sus4, add9, dim/aug, half-diminished, power chords, inversions and slash chords; sustain pedal aware (option: count sustained notes or only held keys).
- Optional: mark held notes' fundamental frequencies on the spectrum (tuning/harmonics check).

**App**
- Layout: single main window with dockable/resizable panels; one-click layout presets.
- Dark theme default + light theme.
- Settings persisted (QSettings).
- Opt-out update check against GitHub Releases (only network call).
- English UI; strings wrapped for translation (PT-PT planned).

**Distribution**
- Installers: macOS `.dmg` (Apple Silicon + Intel), Windows `.msi`, Linux `.deb` (+ Flatpak later).
- GitHub Pages site: landing page with auto-detected OS download button, all-versions list, changelog.
- GitHub Actions builds installers on tag push and attaches them to a GitHub Release.

### 4.2 v0.2+ (planned, not MVP)
- MIDI notes overlay on the spectrogram (piano-roll on top of the frequency axis).
- Tuner (YIN pitch detection) with large cents display.
- Snapshot export: PNG of any view, CSV of the current spectrum.
- Record to WAV (input or monitored mix), with a pre-roll buffer.
- 3D waterfall view (OpenGL).
- Loudness meter (LUFS momentary/short-term) and correlation meter in the meter strip.
- MIDI → audio sanity mode: compare played chord with detected pitch classes from audio (chromagram).
- Measured round-trip latency tool (loopback cable test on the interface).
- macOS: create a CoreAudio Aggregate Device automatically for the lowest cross-device latency.
- PT-PT translation.

### 4.3 Out of scope
- Plugin hosting (VST/AU), DAW features, multitrack recording.
- MIDI output / synth engine.
- Mobile platforms.
- Any telemetry or analytics.

## 5. Non-functional requirements

| Area | Requirement |
|---|---|
| **Latency** | See §2.1. Top priority. |
| **Stability** | Zero xruns caused by UI activity (window resize, panel drag, theme switch, opening settings) at the "Low" preset. |
| **CPU** | Audio engine process < 5 % of one core on M3 Pro at 48 kHz / 64 frames. Whole app < 25 % with all views at 60 fps. |
| **Frame rate** | Visual views target 60 fps (120 fps on ProMotion optional); degrade gracefully by dropping frames. |
| **Startup** | Window visible < 2 s; audio running < 1 s after pressing Monitor. |
| **Privacy** | 100 % local. Only network call: update check (opt-out). No accounts, no telemetry. |
| **Hearing safety** | Starts muted, limiter always on, volume ramp (fade-in 50 ms) when monitor turns on, no sudden full-scale bursts on device switch. |
| **Accessibility** | Keyboard shortcuts for all main actions; colour maps include a colour-blind-safe option (Viridis); text ≥ 11 pt. |
| **Platforms** | macOS 13+ (Apple Silicon first-class, Intel best-effort), Windows 10/11 x64, Ubuntu 22.04+/Debian 12+ x64. |
| **Licence** | MIT. All deps MIT-compatible (permissive, or LGPL used as dynamically-linked libraries, e.g. PySide6). |
| **Code quality** | Typed (mypy strict on `audio/`, `dsp/`, `midi/`), ruff, pytest; DSP & chord logic unit-tested without hardware. |

## 6. UX outline

- **Top bar:** Input device ▾ · Output device ▾ · Sample rate ▾ · Latency preset (Ultra/Low/Safe) · **Monitor** toggle (big, coloured) · Volume knob/slider.
- **Main area:** panels for Scope, Spectrum, Spectrogram (each with a style switcher in its header); layout presets: *Lab (2×2 grid)*, *Focus (one big view + thumbnails)*, *Play (big chord + keyboard + spectrogram)*.
- **Left/right rail:** input meters + routing; MIDI device + chord readout.
- **Bottom:** piano keyboard (collapsible).
- **Status bar:** `48 kHz · 64 fr · ≈ 6.4 ms · xruns 0 · engine 2 %` + MIDI port status + update notice.
- **Chosen direction: "Lab Bench" in the logo's colours.** Dark, instrument-style UI. Device toolbar on top; left rail with input meters and routing; centre 2×2 grid (Oscilloscope · Spectrum · Spectrogram · Goniometer), each panel with a style switcher in its header; right rail with MIDI (big chord readout, held notes with velocity, mini keyboard, event log); status bar with latency, buffer, drift, xruns and engine CPU. Reference mockup: "Chosen · Lab Bench in logo colours" on the ondas UI concepts canvas.
- The *Focus* and *Play* layout presets (one-click) borrow from the other two concepts but use the same theme.

### 6.1 Brand
- **Logo: "Chromatic ring".** The ring is the 12 chromatic notes, starting at C at the top, with the C–E–G triad lit. Inside it is a 3:2 Lissajous scope trace. In the wordmark the mark replaces the "o" of **ondas**. Wordmark: Space Grotesk Bold.
- **Palette (dark theme default):** night `#0d0b17`, panel `#16131f`, line `#29233a`, text `#ece8f5`, muted `#a39bb9`, accent violet `#a78bfa`, trace lavender `#c4b5fd`, lit/second-channel pink `#f472b6`, dim note `#4b3f78`, clip `#ff4d4d`.
- **Channel colours:** In 1 = lavender `#c4b5fd` and In 2 = pink `#f472b6`. They differ in lightness as well as hue, so they can be told apart without relying on colour alone.
- **Default spectrogram colour map:** Magma (it matches the palette); Viridis stays available as the colour-blind-safe option.
- **Keyboard:** held white keys violet, held black keys pink, the same way the logo lights its notes.
- Brand files (SVG/PNG, `.icns`, `.ico`, Linux PNGs, favicon) are in `ondas-brand.zip` → copy `app-icons/*` to `resources/` and `docs/assets/`.

## 7. Release, website & versioning

- **SemVer** tags `vMAJOR.MINOR.PATCH`; `CHANGELOG.md` in *Keep a Changelog* format is the single source of truth.
- Tag push → CI builds macOS/Windows/Linux installers → GitHub Release with notes taken from the CHANGELOG section.
- **GitHub Pages** (`/docs` folder or `gh-pages` branch), plain minimal HTML like mimufs:
  - `index.html` — logo, one-line pitch, screenshot, **Download** button for the visitor's OS (others listed below), "requires" notes (e.g. macOS unidentified-developer warning instructions).
  - `changelog.html` — generated from `CHANGELOG.md` at build time.
  - `versions.html` — table of all releases with per-OS download links (from the GitHub Releases API, with a static fallback).
- No code signing for v0.x (document Gatekeeper/SmartScreen workarounds on the site), same as mimufs.

## 8. Success metrics

- Latency targets in §2.1 met and shown in the README with the measuring method.
- 10-minute soak test with all views at 60 fps: 0 xruns at the Low preset on macOS.
- Chord recognition: ≥ 98 % correct on the unit-test corpus (TECH_SPEC §7.4).
- Installs and runs from the downloaded installer on all three OSes without a terminal.

## 9. Risks

| Risk | Mitigation |
|---|---|
| Python GIL / GC pauses cause xruns at small buffers | Audio engine in a **separate process**; GC disabled in hot path; native core fallback (TECH_SPEC §5.7). |
| Cross-device clock drift (M2 vs MacBook) → clicks or growing delay | Small ring buffer with adaptive resampling (drift compensation); option to use a CoreAudio Aggregate Device. |
| macOS microphone permission blocks input even from a USB interface | `NSMicrophoneUsageDescription` in the bundle; first-run screen explains the prompt. |
| Windows WASAPI shared mode latency too high | Support MOTU ASIO driver; document it. |
| Unsigned builds scare users | Clear install instructions on the website; consider signing later. |
| FM-1 not exposing standard USB-MIDI on some OS | It is expected to be class-compliant; verify early on all three OSes; generic port selection always available. |

## 10. Open questions

1. Final app name and domain (keep `ondas`? GitHub Pages only or a custom domain like mimufs?).
2. UI language: English-only for v0.1 (proposed), PT-PT later?
3. Intel Mac builds: ship or drop?

**Resolved:** UI direction = Lab Bench (in logo colours); logo = Chromatic ring (see §6.1).
