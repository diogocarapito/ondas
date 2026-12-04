# ondas — Technical Specification

> Companion to `PRD.md`. This document is written to be handed to **Claude Code** as the implementation brief.
> **Prime directive: monitor latency and audio stability come first.** Any implementation choice that adds latency to the monitor path, or lets the GUI disturb the audio callback, is a bug.

---

## 1. Principles

1. **Two worlds, strictly separated.** A real-time *audio engine* (its own OS process) and a non-real-time *app* (GUI, DSP for visuals, MIDI, settings, network). They talk only through lock-free shared memory and a control pipe.
2. **The audio callback does the minimum:** copy input → route/gain → limiter → output, and append the input to a visualisation tap. Nothing else. No allocation (beyond what the binding does), no locks, no logging, no I/O, no Python objects created per sample.
3. **Visuals pull, never push.** The GUI reads the latest samples from the tap at its own frame rate. If it is late, it skips; the engine never waits.
4. **Measure everything.** Latency estimate, xruns, callback duration and buffer fill are exported continuously and shown in the status bar.
5. **Swappable engine.** The engine sits behind a small Python `Protocol`. v0.1 ships a pure-Python engine (`sounddevice`/PortAudio). If benchmarks miss the PRD hard limits, a native Rust core is dropped in behind the same interface (§5.9).
6. **Hardware-free tests.** DSP, chord recognition, ring buffers and the drift compensator are unit-tested with synthetic data.

## 2. Stack

| Concern | Choice | Notes |
|---|---|---|
| Language | Python **3.12** | Best wheel coverage for all deps. |
| GUI | **PySide6 ≥ 6.8** | LGPL; Qt Widgets (not QML). |
| Plotting | **pyqtgraph ≥ 0.13.7** | Fast real-time plots; `ImageItem` for spectrogram/phosphor. |
| Numerics | **numpy ≥ 2.0** | Only hard numeric dependency (no scipy). |
| Audio I/O | **sounddevice ≥ 0.5.1** (PortAudio) | Wheels bundle PortAudio on macOS/Windows; Windows wheel ships both a regular and an ASIO-enabled DLL, chosen with the `SD_ENABLE_ASIO` env var set **before import**. Linux uses system `libportaudio2`. |
| MIDI | **mido ≥ 1.3** + **python-rtmidi ≥ 1.5** | CoreMIDI / WinMM / ALSA. |
| Settings | `QSettings` + `platformdirs` | |
| Update check | `urllib.request` + `packaging.version` | Only network call. |
| Site build (dev only) | **markdown ≥ 3.7** (BSD-3) | `tools/build_site.py`: CHANGELOG.md → changelog.html. Approved 2026-12-04. |
| Fonts | **IBM Plex Sans + Plex Mono** (OFL-1.1) | Bundled in `resources/fonts/`. |
| Packaging | **Briefcase** | Same as mimufs. macOS `.dmg`, Windows `.msi`, Linux `.deb` + Arch `.pkg.tar.zst` (Briefcase "system" format); Flatpak later. |
| Tooling | `uv`, `ruff`, `mypy`, `pytest`, `pytest-qt`, `pre-commit` | |
| Licence | MIT | Changed from GPL-3.0-or-later on 2026-12-04 (see docs/DECISIONS.md). |

## 3. Repository layout

```
ondas/
├── pyproject.toml            # project + Briefcase config
├── README.md                 # features, screenshots, measured latency table, install
├── CHANGELOG.md              # Keep a Changelog; single source for release notes + site
├── LICENSE                   # MIT
├── CLAUDE.md                 # conventions for Claude Code (copy §15 here)
├── src/ondas/
│   ├── __main__.py           # entry: freeze_support(), spawn start method, launch app
│   ├── app.py                # QApplication, theme, main window
│   ├── engine/               # ── REAL-TIME WORLD (no Qt imports allowed) ──
│   │   ├── protocol.py       # AudioEngine Protocol, EngineConfig, EngineStatus dataclasses
│   │   ├── process.py        # engine process main loop (control pipe handler)
│   │   ├── pa_engine.py      # PortAudio implementation (same-device + cross-device)
│   │   ├── callbacks.py      # the callback functions — keep tiny, preallocated
│   │   ├── drift.py          # adaptive resampler + PI controller for cross-device clocks
│   │   ├── limiter.py        # block-based safety limiter + fades
│   │   ├── shm.py            # shared-memory tap ring + status block (seqlock)
│   │   ├── devices.py        # host API / device enumeration, Bluetooth detection
│   │   └── platform_tweaks.py# priority, MMCSS/ASIO env, CoreAudio settings
│   ├── client/
│   │   └── engine_client.py  # GUI-side proxy: spawns engine, sends commands, reads shm
│   ├── dsp/                  # pure numpy, no Qt
│   │   ├── windows.py        # Hann, Blackman-Harris 4-term, flat-top, rect + coherent gain
│   │   ├── spectrum.py       # FFT magnitude dBFS, averaging, peak hold, smoothing
│   │   ├── octave.py         # 1/3 and 1/6 octave band aggregation
│   │   ├── stft.py           # spectrogram column producer, log-frequency remap
│   │   ├── trigger.py        # scope trigger with hysteresis + sub-sample interpolation
│   │   ├── phosphor.py       # persistence accumulation buffer
│   │   ├── meters.py         # peak / RMS / clip
│   │   └── notes.py          # Hz ↔ MIDI note ↔ name + cents
│   ├── midi/
│   │   ├── ports.py          # enumerate, hot-plug polling, preferred-device matching
│   │   ├── listener.py       # rtmidi callback → thread-safe queue → Qt signal
│   │   ├── state.py          # held notes, sustain, velocities
│   │   └── chords.py         # chord recognition (pure function)
│   ├── ui/
│   │   ├── main_window.py    # docks, toolbar, status bar, layout presets
│   │   ├── theme.py          # dark/light QSS + pyqtgraph colours + colormaps
│   │   ├── frame_clock.py    # single 60 Hz QTimer driving all visible views
│   │   ├── panels/
│   │   │   ├── scope_panel.py
│   │   │   ├── spectrum_panel.py
│   │   │   ├── spectrogram_panel.py
│   │   │   ├── meters_panel.py
│   │   │   ├── routing_panel.py
│   │   │   └── midi_panel.py
│   │   └── widgets/
│   │       ├── piano.py      # QPainter keyboard, velocity colouring
│   │       ├── chord_label.py
│   │       ├── latency_badge.py
│   │       └── device_combo.py
│   ├── settings.py
│   └── update_check.py
├── tests/
│   ├── test_dsp_*.py
│   ├── test_chords.py  + data/chords.yaml
│   ├── test_shm_ring.py
│   ├── test_drift.py
│   └── test_limiter.py
├── tools/
│   ├── latency_probe.py      # prints estimated latency per preset/device; loopback mode
│   ├── soak_test.py          # 10-min run, reports xruns + callback timing histogram
│   └── build_site.py         # CHANGELOG.md → docs/changelog.html, releases.json
├── resources/                # ondas.icns, ondas.ico, ondas-16…512.png, logo SVGs, Plex fonts (from ondas-brand.zip)
├── docs/                     # GitHub Pages root
│   ├── index.html · versions.html · changelog.html (generated)
│   ├── style.css · site.js
│   └── assets/ (logo.svg, favicon, screenshots)
└── .github/workflows/
    ├── ci.yml                # lint + types + tests on 3 OSes
    ├── release.yml           # tag → build installers → GitHub Release
    └── pages.yml             # build + deploy site
```

**Hard rule:** nothing under `src/ondas/engine/` may import PySide6, pyqtgraph, mido or anything that starts threads. CI checks it with an import-linter / simple grep test.

## 4. Runtime architecture

```
┌──────────────────────────── GUI process ─────────────────────────────┐
│ Qt main thread                                                       │
│  ├─ FrameClock 60 Hz (Qt.PreciseTimer)                               │
│  │    └─ for each VISIBLE panel: read tap → dsp → setData/setImage   │
│  ├─ StatusPoller 10 Hz → reads status block → status bar             │
│  ├─ EngineClient (commands over Pipe; replies via Pipe)              │
│  └─ MIDI: rtmidi thread → SimpleQueue → QTimer drain (or signal)     │
│                                                                      │
│  UpdateCheck QThread (once/day, 3 s timeout)                         │
└───────────────▲──────────────────────────────────▲───────────────────┘
                │ multiprocessing.Pipe (control)   │ SharedMemory
                │ start/stop/config/devices        │  • tap ring (float32)
┌───────────────┴──────────── Engine process ──────┴───────────────────┐
│ control thread: blocking recv() on Pipe, applies config changes      │
│ PortAudio/CoreAudio IO thread(s): the callback(s)                    │
│   in → route/gain → limiter → out ; in → tap ring ; update status    │
│ gc.disable() + gc.freeze() after setup                               │
└──────────────────────────────────────────────────────────────────────┘
```

Why a separate process: a Python callback in the same process as Qt competes for the GIL with painting, pyqtgraph and numpy work; at 64-frame buffers (1.33 ms at 48 kHz) a 2 ms GIL hold = audible click. A separate process has its own GIL, and its only other thread sleeps on `recv()`.

- Start method: `multiprocessing.set_start_method("spawn")` on all OSes; `multiprocessing.freeze_support()` first thing in `__main__` (needed for Briefcase-packaged apps).
- Engine imports only `numpy`, `sounddevice`, stdlib → spawn time < 500 ms. Spawn it at app start (not at Monitor press) so pressing Monitor is instant.
- If the engine process dies, the client detects EOF on the pipe, shows a non-blocking error toast, and respawns on next Monitor press.

## 5. Audio engine (latency-critical)

### 5.1 Configuration

```python
@dataclass(frozen=True)
class EngineConfig:
    input_device: int | str
    output_device: int | str
    samplerate: int = 48_000
    blocksize: int = 64                 # frames; from preset
    preset: Literal["ultra", "low", "safe", "custom"] = "low"
    input_channels: tuple[int, ...] = (0, 1)
    routing: np.ndarray                 # shape (n_in, 2) gain matrix, float32
    monitor_gain_db: float = -inf       # starts muted
    limiter_ceiling_db: float = -1.0
    host_api_pref: str | None = None    # "Core Audio" | "ASIO" | "Windows WASAPI" | "ALSA" | "JACK Audio Connection Kit"
    cross_device_mode: Literal["auto", "dual_stream", "pa_duplex"] = "auto"
```

Presets (frames @ 48 kHz; scale proportionally at other rates):

| Preset | blocksize | PortAudio `latency` arg | Drift ring target |
|---|---|---|---|
| Ultra | 32 (fallback 64 if xruns > 0 in first 5 s) | `"low"` | 1.5 × blocksize |
| Low (default) | 128 | `"low"` | 2 × blocksize |
| Safe | 256 | `"high"` | 3 × blocksize |

Ultra auto-fallback is opt-out and reported to the user ("Ultra was unstable, switched to 64 frames").

### 5.2 Stream modes

**Mode A — same device** (M2 in → M2 out, or a macOS Aggregate Device): one full-duplex `sd.Stream(device=(in, out))`. Lowest latency; no drift handling needed.

**Mode B — cross-device, dual stream** (M2 in → MacBook headphones): separate `sd.InputStream` (M2) and `sd.OutputStream` (built-in). The input callback writes into an in-process SPSC ring; the output callback reads from it through the **drift compensator** (§5.4). Each device runs its own clock; the compensator absorbs the difference (typically ±50–200 ppm).

**Mode C — cross-device, PortAudio duplex**: one `sd.Stream` with two different devices; PortAudio's host layer does the buffering. Simpler but adds host-dependent buffering.

`cross_device_mode="auto"`: at first use on a device pair, run both B and C for 3 s each (muted), measure estimated latency + xruns, pick the best, cache the choice per device pair in settings. Both modes must exist; the benchmark decides.

### 5.3 Callback rules (enforced in code review)

```python
# engine/callbacks.py — illustrative, Mode A
def make_duplex_callback(st: EngineState):
    route = st.route            # preallocated (n_in, 2) float32
    mix = st.mix_buf            # preallocated (max_block, 2) float32
    tap = st.tap                # shared-memory ring writer
    lim = st.limiter
    status = st.status          # shared-memory status block (numpy view)

    def callback(indata, outdata, frames, time, flags):
        t0 = perf_counter_ns()
        if flags:                       # input/output underflow/overflow
            status.xruns += 1           # plain numpy scalar write, no allocation
        m = mix[:frames]
        np.matmul(indata, route, out=m) # routing + per-channel gain
        lim.process(m)                  # in-place, block-based (§5.6)
        outdata[:] = m
        tap.write(indata)               # memcpy into shm ring (§5.5)
        status.cb_ns_last = perf_counter_ns() - t0
    return callback
```

- Preallocate every buffer at stream start for the **max** block size; slice views only.
- Use `out=` on every numpy op. No list/dict/str creation, no f-strings, no `print`, no `logging`.
- Parameter changes from the control thread (gain, routing) are written into preallocated arrays and picked up atomically by swapping an index (double buffer), never by locking.
- `gc.disable()` and `gc.freeze()` in the engine process after streams are created; run `gc.collect()` only when streams are stopped.
- `dtype="float32"` everywhere; let the device convert from 24-bit.
- Callback duration histogram (µs buckets) kept in the status block; `tools/soak_test.py` prints it.

### 5.4 Drift compensator (Mode B)

- SPSC ring (numpy, power-of-two capacity, e.g. 8192 frames × channels) between input and output callbacks in the engine process; indices are numpy int64 scalars written by one side only.
- Output callback reads `frames × ratio` input frames with **4-point Hermite interpolation** (preallocated index/weight arrays; fractional read position carried across blocks).
- **PI controller** on ring fill level, evaluated once per output block: `error = fill − target`; `ratio = 1 + Kp·error + Ki·∑error`, clamped to ±0.1 %. Fill level is low-pass filtered (one-pole, τ ≈ 1 s) to avoid audible pitch wobble.
- Underflow → output silence for that block, count an xrun, reset fill to target. Overflow → drop oldest, count an xrun.
- Unit test: simulate input at 48 000 Hz and output at 48 010 Hz for 10 simulated minutes; fill must stay within ±0.5 block of target, no xruns; resampled sine THD+N < −80 dB.

### 5.5 Visualisation tap (shared memory)

- `SharedMemory` block holding a float32 ring of `2^18` frames × `n_in` channels (~5.4 s at 48 kHz) plus a 64-byte header: `write_index: uint64`, `samplerate`, `channels`, `generation` (incremented on stream restart).
- Writer (callback): copy block into ring (handle wrap with two slice copies), then update `write_index` (single aligned 8-byte store, written last).
- Reader (GUI): read `write_index` → copy the last N frames → re-read `write_index`; if the writer advanced more than `capacity − N` in between, discard (seqlock-style). Reader never blocks writer.
- Status block (separate small shm): `xruns`, `cb_ns_last`, `cb_ns_max`, callback histogram, `in_latency_s`, `out_latency_s`, `ring_fill`, `drift_ratio`, `cpu_load` (`stream.cpu_load`), `state` enum.

### 5.6 Safety & hearing protection

- Monitor starts at −∞ dB (muted). Turning monitor on applies a 50 ms linear fade-in; off → 20 ms fade-out, then silence.
- Block-based peak limiter: per block compute peak; target gain = `min(1, ceiling / peak)`; ramp linearly from previous gain to target within the block (instant attack), exponential release (τ = 80 ms); finally hard-clip at ceiling. All in place with preallocated arrays. Ceiling −1 dBFS, not user-disableable in v0.1.
- Device switch/restart: always fade out → stop → reconfigure → start muted → fade in to previous gain.
- Feedback guard: if the input device is a built-in microphone and the output is built-in speakers, refuse to unmute and show why.
- Bluetooth output detection (device name heuristics: "AirPods", "Bluetooth", "BT", "Buds", host API transport hints) → warning dialog with the expected latency.

### 5.7 Latency estimation (shown to the user)

```
monitor_latency_ms = 1000 × ( stream_in.latency            # PortAudio-reported input latency
                            + stream_out.latency           # PortAudio-reported output latency
                            + blocksize / samplerate       # one block of processing
                            + ring_fill / samplerate )     # Mode B only (drift ring)
```

- Displayed with "≈" and a tooltip explaining it is driver-reported plus internal buffering.
- `tools/latency_probe.py --loopback`: plays a click on the M2 output and detects it on the M2 input via a cable (output 1 → input 1); reports the true round trip and the gap vs the estimate. Used to validate numbers in the README. (Cross-device true latency can't be loopback-measured with one cable; the README documents the method used.)

### 5.8 Platform specifics

**macOS (primary)**
- Host API: Core Audio. Use `sd.CoreAudioSettings(change_device_parameters=True)` so the M2 buffer size actually follows our blocksize; restore on exit.
- The built-in output's hardware buffer size is shared system-wide; document that other apps may force a larger buffer.
- **Microphone permission is required even for a USB interface input.** Bundle must contain `NSMicrophoneUsageDescription`; first-run screen explains the prompt; if access is denied, show how to enable it in System Settings → Privacy & Security → Microphone.
- Optional (v0.2): create a private CoreAudio **Aggregate Device** (M2 + built-in output, drift correction on the built-in sub-device) via `AudioHardwareCreateAggregateDevice` through `ctypes`, then use Mode A. Benchmark against Mode B.
- Apple Silicon: engine process inherits default QoS; PortAudio's callback runs on the Core Audio real-time IO thread, so no manual priority work.

**Windows**
- Prefer **ASIO** (MOTU's driver) when present: set `os.environ["SD_ENABLE_ASIO"]="1"` in the **engine process before importing sounddevice**. ASIO is single-device: cross-device to a non-ASIO output falls back to Mode B with WASAPI output.
- WASAPI: try `sd.WasapiSettings(exclusive=True)` for Ultra/Low; fall back to shared.
- Raise engine process priority class to `HIGH_PRIORITY_CLASS` via `ctypes` (best-effort).

**Linux**
- PipeWire is the default on modern distros: PortAudio uses its ALSA/JACK compatibility. Document `PIPEWIRE_QUANTUM=64/48000` for low latency and that JACK host API gives the most predictable results.
- `system_runtime_requires`: `libportaudio2`, `libasound2` (Debian/Ubuntu), `portaudio`, `alsa-lib` (Arch).
- Best-effort `os.sched_setscheduler` / rtkit for the engine process; never fail if denied.

### 5.9 Native core fallback (only if needed)

Trigger: after Phase 2 benchmarks, macOS Mode B misses the PRD hard limit (≤ 12 ms) **or** shows xruns in the 10-min soak at Low.

- Rust crate `ondas-core` (in `native/`), built with **maturin + PyO3**, using `cpal` (CoreAudio/WASAPI/ASIO/ALSA/JACK), `rtrb` (lock-free SPSC ring) and a small hand-written Hermite resampler + PI controller (port of `drift.py`).
- Exposes exactly the `AudioEngine` protocol: `list_devices()`, `start(config)`, `stop()`, `set_gain()`, `set_routing()`, `read_tap(n) -> np.ndarray`, `status() -> EngineStatus`.
- The pure-Python engine stays as reference + fallback; selected via setting `engine = "python" | "native"`.

## 6. DSP for visuals (GUI process, numpy only)

All DSP runs in the GUI process on the FrameClock tick, only for **visible** panels. Per-tick budget: ≤ 6 ms total at 60 fps; log a warning (debug mode) if exceeded. These never affect audio (different process).

### 6.1 Oscilloscope
- Read last `pre + post` frames (+ search window) from the tap.
- Trigger (`dsp/trigger.py`): edge detection with hysteresis (±2 % FS), slope selection, level; **sub-sample interpolation** of the crossing (linear between samples) to remove jitter; x-axis offset by the fractional part.
- Modes: Auto (free-run if no trigger in 100 ms), Normal (hold last), Single (arm/fire).
- Decimation for drawing: min/max per pixel column when samples ≫ pixels (`pyqtgraph` `setDownsampling(auto=True, method="peak")`, `setClipToView(True)`, `skipFiniteCheck=True`).
- **Phosphor** style (`dsp/phosphor.py`): float32 image (W×H); each tick multiply by decay (0.80–0.97), rasterise the new trace with `np.add.at` on interpolated points, display via `ImageItem` with a glow LUT.
- **XY/goniometer**: L vs R (or M/S rotated 45°) as scatter with phosphor accumulation; correlation meter `Σ(L·R) / sqrt(ΣL²·ΣR²)` over 100 ms.

### 6.2 Spectrum
- Each tick: take last N samples (N = FFT size), apply window, `np.fft.rfft`.
- Calibration: `mag = 2·|X| / Σw` so a full-scale sine reads 0 dBFS; dB = `20·log10(max(mag, 1e-12))`.
- Windows: Hann (default), 4-term Blackman-Harris, flat-top (amplitude accuracy), rectangular.
- Averaging: exponential in the power domain (α from a time constant, frame-rate independent); peak hold with decay (dB/s).
- Smoothing: fractional-octave (1/N oct) via precomputed log-spaced bin groupings.
- Bars mode: 1/3 and 1/6 octave bands (base-2, centred on 1 kHz), power summed per band.
- **Low-latency mode**: FFT ≤ 2048 at 48 kHz (≈ 43 ms window) — the UI shows the window length in ms next to the FFT size so the user sees the time/frequency trade-off.
- Frequency axis: log by default (`setLogMode(x=True)`), custom tick labels with note names at octave Cs; cursor readout: Hz, dBFS, nearest note ± cents (`dsp/notes.py`, A4 configurable).
- MIDI overlay (option): vertical markers at fundamentals of held notes (and first 4 harmonics, faint).

### 6.3 Spectrogram
- STFT with hop = `samplerate / columns_per_second`; on each tick consume all new samples since last tick in hop steps, produce k columns.
- Log-frequency remap via precomputed sparse interpolation matrix (bins → display rows).
- Image: uint8 ring (W columns × H rows), LUT from colormap; `ImageItem.setImage(autoLevels=False)`; scrolling implemented by writing at a moving column index and drawing two slices (no full `np.roll` each tick when W·H is large).
- Colormaps: magma, inferno, viridis, grayscale, phosphor (custom); dB floor/ceiling sliders.

### 6.4 Meters
- Peak (true sample peak per tick) with fall-back 20 dB/s, RMS 300 ms window, latching clip LED at ≥ −0.1 dBFS.

## 7. MIDI

### 7.1 Ports & hot-plug
- `mido.set_backend("mido.backends.rtmidi")`.
- `QTimer` every 1 s compares `mido.get_input_names()` with the last list (rtmidi has no hot-plug event); auto-opens the preferred port when it appears.
- Preferred-device matching by substring list in settings (default: `["FM-1", "M-VAVE", "M-Vave"]`), else last used, else none.
- Note: the FM-1 enumerates as a **USB Audio + USB MIDI composite device**, so it also appears in the *audio* device list; the app must not confuse the two and may offer the FM-1 as an audio input too.

### 7.2 Listener (latency path)
- Open port with a callback (`mido.open_input(name, callback=...)`). The callback runs on rtmidi's thread: it only does `queue.put_nowait((t_ns, msg.bytes()))`.
- GUI drains the queue on every FrameClock tick **and** via a zero-interval single-shot timer triggered from the callback through `QMetaObject.invokeMethod(..., Qt.QueuedConnection)` so a key press is painted on the next frame (≤ 16.7 ms).
- `midi/state.py` keeps held notes (per channel), velocities, sustain (CC64 ≥ 64), sostenuto, and a "sounding" set (held ∪ sustained).

### 7.3 Chord recognition (`midi/chords.py`, pure function)
Input: set of sounding MIDI note numbers. Output: `ChordResult(name, root_pc, bass_pc, quality, intervals, alternatives)`.

1. Pitch-class set (12-bit mask) + bass pitch class = lowest note.
2. 0 notes → "—"; 1 note → note name (+ octave); 2 notes → interval name ("P5", "M3", "m7"…) or power chord "C5".
3. For each pitch class present as candidate root, compute interval mask relative to root and score against templates:

| Symbol | Intervals | | Symbol | Intervals |
|---|---|---|---|---|
| (maj) | 0 4 7 | | 7 | 0 4 7 10 |
| m | 0 3 7 | | maj7 | 0 4 7 11 |
| dim | 0 3 6 | | m7 | 0 3 7 10 |
| aug | 0 4 8 | | mMaj7 | 0 3 7 11 |
| sus2 | 0 2 7 | | m7b5 | 0 3 6 10 |
| sus4 | 0 5 7 | | dim7 | 0 3 6 9 |
| 5 | 0 7 | | 7sus4 | 0 5 7 10 |
| 6 | 0 4 7 9 | | aug7 | 0 4 8 10 |
| m6 | 0 3 7 9 | | 9 / maj9 / m9 | 7th + 2 |
| add9 | 0 2 4 7 | | 7b9 / 7#9 | 0 4 7 10 + 1 / 3 |
| madd9 | 0 2 3 7 | | 11 / m11 | 9th + 5 |
| 6/9 | 0 2 4 7 9 | | 13 / maj13 | 7th + 9 (+2) |

   - Exact match scores highest; matching with **omitted 5th** (allowed for 7th/extended) next; extra unmatched notes penalised.
   - Tie-breakers: root == bass; fewer tensions; simpler template (lower priority index).
   - Symmetric chords (aug, dim7) and equivalents (C6 vs Am7) named from the bass.
4. Slash notation when bass ≠ root: `Am/C`, `G7/B`.
5. Spelling: sharps/flats by a per-root convention table (C, Db, D, Eb, E, F, F#, G, Ab, A, Bb, B) with an option to force sharps or flats.
6. **Settle time** for rolled/strummed chords: chord label updates after the note set has been stable for 15 ms (setting 0–60 ms; 0 = instant). Keys on the piano always light instantly.

Tests: `tests/data/chords.yaml` with ≥ 200 voicings (all 12 roots × common qualities × inversions × open/close voicings, plus ambiguous cases with expected names). Target ≥ 98 % exact.

## 8. UI implementation

- `QMainWindow` with `QDockWidget` panels (Scope, Spectrum, Spectrogram, Meters/Routing, MIDI, Piano). Layout presets saved/restored with `saveState()/restoreState()`: **Lab** (2×2), **Focus** (one large + thumbnails), **Play** (chord + piano + spectrogram).
- Top toolbar: input/output device combos (grouped by host API, Bluetooth flagged ⚠), sample-rate combo, preset segmented control (Ultra/Low/Safe), **Monitor** toggle (`M`), volume slider (−60…+6 dB, with −∞).
- Status bar: `LatencyBadge` (green ≤ 10 ms, amber ≤ 20 ms, red > 20 ms), xrun counter (click to reset), engine CPU %, MIDI port, update notice.
- **FrameClock**: one `QTimer(Qt.PreciseTimer, 16 ms)`; each panel implements `tick(tap_reader)` and is skipped when not visible (`isVisible()` + not minimised). Option: 30 fps "battery" mode.
- pyqtgraph global config: `antialias=False` for traces by default (option on), `useOpenGL=False` by default (option, test per OS), background/foreground from theme.
- Piano widget: custom `QPainter`, keys coloured by velocity (theme accent with alpha), sustained-only notes drawn hatched, note names on C keys.
- Every panel header has a **style switcher** (e.g. Scope: Line / Phosphor / Filled / XY).
- Themes: dark (default) and light, via QSS + palette; colours defined once in `theme.py` and pushed into pyqtgraph.
- **Layout = "Lab Bench"** (PRD §6): toolbar · left rail (meters, routing) · centre 2×2 docks (Scope, Spectrum, Spectrogram, Goniometer) · right rail (MIDI chord card, note chips, mini piano, event log) · status bar. This is the default `saveState()` layout and the "Lab" preset.
- **Dark theme tokens** (`theme.py`, single source of truth, also used for the website CSS):

```python
DARK = dict(
    bg="#0d0b17", panel="#16131f", plot_bg="#0a0812", line="#29233a", grid="#1e1a2b",
    text="#ece8f5", muted="#a39bb9",
    accent="#a78bfa", accent_bg="#241c3d",   # active pills, monitor button, meters
    ch1="#c4b5fd", ch2="#f472b6",            # In 1 lavender, In 2 pink (differ in lightness too)
    note_dim="#4b3f78", note_lit="#f472b6",  # piano black keys held / chromatic ring
    meter_hot="#f472b6", clip="#ff4d4d",
)
LIGHT = dict(bg="#f6f4fb", panel="#ffffff", line="#e2ddf0", text="#0d0b17", muted="#5a5470",
             accent="#6d4aff", ch1="#7c5cf0", ch2="#db2777", note_dim="#c9bff0", clip="#dc2626")
```
- Fonts: IBM Plex Sans (UI) and IBM Plex Mono (readouts), bundled as resources (OFL) and registered with `QFontDatabase`. The Space Grotesk wordmark is used only as an outlined SVG, so that font is not bundled.
- Default spectrogram colormap: Magma. Default scope style: Phosphor (glow in `accent`, trace in `ch1`).
- All user strings through `self.tr()` (i18n-ready).
- Keyboard shortcuts: `M` monitor, `Space` freeze views, `1/2/3` layout presets, `F` fullscreen focus panel, `Ctrl/Cmd+,` settings.

## 9. Settings & persistence

`QSettings("ondas", "ondas")`: devices (by name + host API, not index), preset, routing matrix, per-panel style/params, layout state, theme, MIDI preferred ports, settle time, A4 reference, update-check opt-out, cached cross-device mode per device pair.

## 10. Update check

- Opt-out (on by default), max once per 24 h, background `QThread`, 3 s timeout.
- `GET https://api.github.com/repos/diogocarapito/ondas/releases/latest` → compare `tag_name` with `importlib.metadata.version("ondas")` via `packaging.version`.
- Non-modal notice in the status bar with "What's new" (opens the site changelog) and "Download".
- No other network traffic anywhere in the app.

## 11. Packaging (Briefcase)

```toml
[tool.briefcase]
project_name = "ondas"
bundle = "io.github.diogocarapito"
version = "0.1.0"
url = "https://diogocarapito.github.io/ondas"
license.file = "LICENSE"

[tool.briefcase.app.ondas]
formal_name = "ondas"
description = "Low-latency audio monitor, scope, spectrum and MIDI chord viewer"
sources = ["src/ondas"]
requires = ["PySide6-Essentials>=6.8", "pyqtgraph>=0.13.7", "numpy>=2.0",
            "sounddevice>=0.5.1", "mido>=1.3", "python-rtmidi>=1.5",
            "platformdirs", "packaging"]
icon = "resources/ondas"

[tool.briefcase.app.ondas.macOS]
universal_build = false            # arm64 first; Intel build tracked separately
info."NSMicrophoneUsageDescription" = "ondas needs audio input access to monitor and visualise your audio interface."

[tool.briefcase.app.ondas.linux.system.debian]
system_runtime_requires = ["libportaudio2", "libasound2", "libxkbcommon-x11-0", "libxcb-cursor0"]

[tool.briefcase.app.ondas.linux.system.arch]
system_runtime_requires = ["portaudio", "alsa-lib"]
```

- Use `PySide6-Essentials` (smaller bundle; no WebEngine).
- Verify `multiprocessing` spawn works inside the packaged app on all 3 OSes in Phase 1 (smoke test in CI: launch packaged app with `--selftest` that spawns the engine, opens a null stream, exits 0).
- No code signing in v0.x (ad-hoc on macOS). The site explains Gatekeeper ("Open anyway") and SmartScreen ("More info → Run anyway").

## 12. CI/CD (GitHub Actions)

**`ci.yml`** (push/PR): matrix `macos-15` (arm64; `macos-14` is retired), `windows-latest`, `ubuntu-24.04` → `uv sync` → `ruff check` → `mypy` → `pytest` (Qt tests with `QT_QPA_PLATFORM=offscreen`; audio tests use a fake engine / PortAudio null device). Plus the "engine imports no Qt" test.

**`release.yml`** (on tag `v*`):
1. Extract the matching section from `CHANGELOG.md` → release notes (fail if missing).
2. Matrix build with Briefcase: macOS arm64 `.dmg`, Windows `.msi`, Ubuntu `.deb`, Arch `.pkg.tar.zst` (Briefcase `--target archlinux` via Docker).
3. Run `--selftest` on each built artifact where the runner allows.
4. Create GitHub Release, upload artifacts with stable names:
   `ondas-<ver>-macos-arm64.dmg`, `ondas-<ver>-windows-x64.msi`, `ondas-<ver>-linux-amd64.deb`, `ondas-<ver>-linux-x86_64.pkg.tar.zst`.
5. Run `tools/build_site.py` → regenerate `docs/changelog.html` + `docs/releases.json`, commit to `main` (or deploy via `pages.yml`).

**`pages.yml`**: deploy `docs/` with `actions/upload-pages-artifact` + `actions/deploy-pages` on push to `main` touching `docs/` or `CHANGELOG.md`.

## 13. Website (GitHub Pages, plain HTML like mimufs)

- `index.html`: logo + name + one-line pitch, hero screenshot, **Download for <detected OS>** button (JS `navigator.userAgentData`/`userAgent`), secondary links for other OSes, "Latency first" section showing the measured table from the README, feature grid (Monitor · Scope · Spectrum · Spectrogram · MIDI chords), install notes per OS (Gatekeeper/SmartScreen/Linux deps), GitHub link, licence.
- `versions.html`: table of all releases (version, date, per-OS links, notes link). Data from `releases.json` (generated in CI) with live refresh from the GitHub Releases API when reachable.
- `changelog.html`: generated from `CHANGELOG.md` (Python `markdown` lib in `build_site.py`).
- One `style.css`, one `site.js`, no frameworks, no trackers, system font stack; logo as `assets/ondas-wordmark-on-dark.svg` / `-on-light.svg` (outlined, no web font needed), `favicon.ico` from the brand kit. Colours from the same tokens as `theme.py`. Dark/light via `prefers-color-scheme`.

## 14. Testing & verification

| Test | What | Pass |
|---|---|---|
| `test_dsp_spectrum` | 1 kHz full-scale sine | peak bin within ±1 bin, level 0 ± 0.1 dBFS (flat-top) |
| `test_dsp_trigger` | sine with noise | trigger jitter < 0.05 sample |
| `test_dsp_octave` | pink noise | bands flat within ±1 dB |
| `test_chords` | YAML corpus | ≥ 98 % exact |
| `test_shm_ring` | writer/reader in 2 processes, 1 M blocks | no torn reads accepted, no deadlock |
| `test_drift` | 48 000 vs 48 010 Hz, 10 simulated min | fill within ±0.5 block, THD+N < −80 dB |
| `test_limiter` | +12 dB burst | output never > ceiling; no NaN |
| `test_engine_no_qt` | import graph | engine/ imports no Qt/pyqtgraph/mido |
| `tools/soak_test.py` | real hardware, all views 60 fps, 10 min | 0 xruns at Low (macOS), callback p99 < 30 % of block period |
| `tools/latency_probe.py` | real hardware | prints estimate per preset; loopback within ±1 ms of estimate |

Manual QA checklist (README `docs/QA.md`): hot-unplug M2 while monitoring; hot-plug FM-1; switch output to AirPods (warning); resize/drag panels while monitoring at Ultra (no clicks); sleep/wake laptop.

## 15. Conventions for Claude Code (`CLAUDE.md`)

- Read `PRD.md` and `TECH_SPEC.md` before each phase. Latency rules in §5.3 are non-negotiable.
- Code and docs in English; type hints everywhere; `ruff` + `mypy` clean before commit.
- Small, focused commits; Conventional Commit messages; update `CHANGELOG.md` `[Unreleased]` with every user-visible change.
- Never add a dependency without noting it in this spec and checking licence compatibility (MIT project; LGPL only as dynamically-linked libraries).
- Never import Qt in `engine/`. Never allocate, lock, log or print in callbacks.
- When a benchmark result changes a design decision, record it in `docs/DECISIONS.md` (date, numbers, decision).

## 16. Implementation phases

| Phase | Deliverable | Exit criteria |
|---|---|---|
| **0 · Skeleton** | Repo, pyproject (uv + Briefcase), CI lint/test, empty window, `CLAUDE.md`, CHANGELOG | CI green on 3 OSes; `briefcase dev` opens window |
| **1 · Engine** | engine process, shm tap, Mode A, limiter/fades, device enumeration, `--selftest`, `latency_probe`, `soak_test` (CLI, no GUI) | M2→M2 monitoring from CLI; estimate ≤ 5 ms at Ultra; packaged `--selftest` passes |
| **2 · Cross-device** | Mode B (drift) + Mode C, auto benchmark & cache, Bluetooth/feedback guards | M2→MacBook ≤ 12 ms hard / ≤ 8 ms target, 0 xruns 10 min. **If missed → schedule §5.9 native core before Phase 3.** |
| **3 · GUI shell** | toolbar, device/preset controls, status bar with latency badge, meters, routing panel, settings persistence | Monitor usable end-to-end from GUI; UI interaction causes 0 xruns |
| **4 · Visuals** | scope (all styles + XY), spectrum (all styles), spectrogram, FrameClock | 60 fps with all three on M3 Pro; DSP unit tests pass; soak test passes with views open |
| **5 · MIDI** | ports + hot-plug, listener, state, chord engine, piano + chord widgets, spectrum overlay | Chord corpus ≥ 98 %; FM-1 auto-detected; key-to-pixel ≤ 20 ms |
| **6 · Ship** | themes, layout presets, update check, Briefcase builds, release workflow, GitHub Pages site, README with measured latency table | Tag `v0.1.0` produces 4 installers + live site |
