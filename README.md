<div align="center">

# 🎛️ MasterDJFX

**A 14-knob Ableton Max for Live Master DJ FX plugin built for Ableton Push with a sample-driven Stutter Scratch engine.**

[![Ableton Live](https://img.shields.io/badge/Ableton_Live-12_Suite-orange.svg?style=flat-square)](https://github.com/delta-orchid/dj-fx)
[![Max for Live](https://img.shields.io/badge/Max%2FMSP-Standard_Objects-blue.svg?style=flat-square)](scripts/build_amxd.py)
[![Ableton Push](https://img.shields.io/badge/Ableton_Push-2_Banks_(8%2B6)-purple.svg?style=flat-square)](#ableton-push-14-knob-layout-livebanks)
[![Scratch Bank](https://img.shields.io/badge/Scratch_Samples-scratch--tools-teal.svg?style=flat-square)](https://github.com/delta-orchid/scratch-tools)

</div>

---

## Why MasterDJFX?

Performing live DJ transitions and scratch chops on Ableton's Master track usually means juggling scattered stock devices, losing Push bank focus, or lacking a true velocity-scrubbing platter. **MasterDJFX** packs a complete performance DJ strip—bipolar filter, 3-band isolator EQ, reverb, drive/crush, stereo width, master limiter, and a [`scratch-tools`](https://github.com/delta-orchid/scratch-tools)-powered **Stutter Scratch** engine—into a single `.amxd` device mapped across 2 Push banks with zero `gen~` or external `.mxo` dependencies.

## At a Glance

| Capability | Details |
| --- | --- |
| **Push Integration** | 14 parameters across 2 `live.banks` pages (`Main DJ`: 8 knobs, `FX & Master`: 6 knobs) |
| **Stutter Scratch Engine** | 4-slice `scratch_tools.wav` sample bank, delta-velocity `Scratch Jog` with ~20 ms abrupt stop, and tempo-synced master stutter-ducking |
| **EQ & Filter** | Bipolar `svf~` DJ filter (LPF / bypass / HPF) + 3-band isolator EQ (`< 250 Hz`, `250 Hz–2.5 kHz`, `> 2.5 kHz`) |
| **Master Safety & FX** | Stereo Schroeder reverb, `tanh~` + `degrade~` drive/crush, M/S stereo width, and `tanh~` + `clip~` master limiter |
| **Zero External Deps** | 100% standard Max/MSP objects generated deterministically by [`scripts/build_amxd.py`](scripts/build_amxd.py) |

```text
plugin~ (L/R) ──▶ 3-Band Isolator ──▶ Bipolar DJ Filter ──▶ Stutter Scratch (+ scratch_tools.wav)
                                                                       │
plugout~ (L/R) ◀── M/S Width & Limiter ◀── Reverb Wash ◀── Drive/Crush ┘
```

## Key Features

- **Velocity-Driven `Scratch Jog`:** Turn left or right from any dial position to scrub backward/forward (`-4x` to `+4x`); stops abruptly (~20 ms idle, 0 ms hard cut) when you let go.
- **Master-Only Stutter Ducking:** The scratch sample itself never stutters. When **Stutter Rate** is `Off`, it plays over the untouched master; when set to `1/4`–`1/64`, the master track stutter-ducks by **Duck Amt (%)**.
- **4-Slice Sample Bank + Gain:** Switch between `Baby 1`, `Baby 2`, `Chirp`, and `Flare` from `dist/scratch_tools.wav` and dial in **Sample Volume** (`-70 dB` to `+6 dB`, `0 dB` default).
- **Reproducible `.amxd` Build:** Generated and graph-validated in Python via [`scripts/build_amxd.py`](scripts/build_amxd.py) and [`scripts/validate_amxd.py`](scripts/validate_amxd.py).

## Ableton Push 14-Knob Layout (`live.banks`)

### Bank 1: Main DJ
| Knob | Parameter | Range | Description |
| :--- | :--- | :--- | :--- |
| 1 | **Filter** | `-100%` .. `+100%` | Bipolar DJ filter (`< 0%` LPF, `0%` bypass, `> 0%` HPF) |
| 2 | **Filter Reso** | `0%` .. `100%` | Filter resonance |
| 3 | **Duck Amt** | `0%` .. `100%` | Master ducking percentage during stutter pulses when `Stutter Rate` != `Off` (no effect when `Off`) |
| 4 | **Sample Volume** | `-70 dB` .. `+6 dB` | Playback volume of the scratch sample (`0 dB` default) |
| 5 | **Scratch Sample** | `Baby 1`, `Baby 2`, `Chirp`, `Flare` | Selects one of the 4 scratch slices from `scratch_tools.wav` |
| 6 | **Scratch Jog** | `-100%` .. `+100%` | Velocity/delta platter scrub (plays continuously while turning, stops abruptly after ~20 ms idle) |
| 7 | **Stutter Rate** | `Off`, `1/4` .. `1/64` | `Off` = master untouched; active = stutter-ducks the master track by `Duck Amt` |
| 8 | **Reverb Wash** | `0%` .. `100%` | Stereo Schroeder reverb wash |

### Bank 2: FX & Master
| Knob | Parameter | Range | Description |
| :--- | :--- | :--- | :--- |
| 1 | **Low Kill** | `-70 dB` .. `+6 dB` | 3-band isolator low band (`< 250 Hz`, full kill at `-70 dB`) |
| 2 | **Mid Kill** | `-70 dB` .. `+6 dB` | 3-band isolator mid band (`250 Hz` – `2.5 kHz`) |
| 3 | **High Kill** | `-70 dB` .. `+6 dB` | 3-band isolator high band (`> 2.5 kHz`) |
| 4 | **Drive Crush** | `0%` .. `100%` | Soft saturation + bit/sample-rate crush |
| 5 | **Stereo Width** | `0%` .. `200%` | Mid/Side width (`100%` = normal, `0%` = mono) |
| 6 | **Master Limit** | `0%` .. `100%` | Master bus soft-limiter drive & peak protection |

## Installation

### Install into Ableton User Library (macOS)

Copy both [`dist/MasterDJFX.amxd`](dist/MasterDJFX.amxd) and [`dist/scratch_tools.wav`](dist/scratch_tools.wav) into your Ableton User Library:

```bash
cp dist/MasterDJFX.amxd dist/scratch_tools.wav \
  ~/Music/Ableton/User\ Library/Presets/Audio\ Effects/Max\ Audio\ Effect/
```

### Build & Validate from Source

```bash
python3 scripts/build_amxd.py
python3 scripts/validate_amxd.py
```

## Quick Start

1. Drop **MasterDJFX** onto your **Master** track in Ableton Live 12.
2. Choose a scratch slice with **Scratch Sample** (`Baby 1`, `Baby 2`, `Chirp`, `Flare`) and set **Sample Volume**.
3. Set **Stutter Rate** to `Off` to scratch over the full master audio, or choose `1/4`–`1/64` to stutter-duck the master track by **Duck Amt (%)**.
4. Turn **Scratch Jog** left or right from any position — the sample scrubs at your knob velocity and cuts off abruptly (~20 ms idle) when you stop turning.

## Related / Ecosystem

- **[scratch-tools](https://github.com/delta-orchid/scratch-tools)** — 4-slice Max for Live 1-shot scratch instrument and source of the `scratch_tools.wav` sample bank.
