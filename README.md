# MasterDJFX (Ableton Max for Live)

A 16-knob (2 pages of 8 on Ableton Push) Max for Live Master DJ FX plugin built with standard Max/MSP objects only (no `gen~`).

## Installation
Drop [`dist/MasterDJFX.amxd`](dist/MasterDJFX.amxd) onto the **Master** track in Ableton Live 12.

## Ableton Push 16-Knob Layout (`live.banks`)

### Bank 1: Main DJ
| Knob | Parameter | Range | Description |
| :--- | :--- | :--- | :--- |
| 1 | **Filter** | `-100%` .. `+100%` | Bipolar DJ filter (`< 0%` LPF, `0%` bypass, `> 0%` HPF) |
| 2 | **Filter Reso** | `0%` .. `100%` | Filter resonance |
| 3 | **Low Kill** | `-70 dB` .. `+6 dB` | 3-band isolator low band (`< 250 Hz`, full kill at `-70 dB`) |
| 4 | **Mid Kill** | `-70 dB` .. `+6 dB` | 3-band isolator mid band (`250 Hz` – `2.5 kHz`) |
| 5 | **High Kill** | `-70 dB` .. `+6 dB` | 3-band isolator high band (`> 2.5 kHz`) |
| 6 | **Scratch Sample** | `Baby 1`, `Baby 2`, `Chirp`, `Flare` | Selects one of the 4 scratch slices from `scratch_tools.wav` |
| 7 | **Scratch Jog** | `-100%` .. `+100%` | Velocity/delta platter scrub (plays while turning, auto-mutes ~80 ms after stopping) |
| 8 | **Stutter Rate** | `Off`, `1/4` .. `1/64` | `Off` = scratch plays over master; active = stutter-gates scratch & cross-ducks master |

### Bank 2: FX & Master
| Knob | Parameter | Range | Description |
| :--- | :--- | :--- | :--- |
| 1 | **Beat Repeat** | `0%` .. `100%` | Tempo-synced beat roll (`1/4` → `1/32`) |
| 2 | **Echo Wash** | `0%` .. `100%` | Dotted-1/8th stereo delay wash |
| 3 | **Echo Fdbk** | `0%` .. `100%` | HPF-filtered delay feedback |
| 4 | **Reverb Wash** | `0%` .. `100%` | Stereo Schroeder reverb wash |
| 5 | **Vinyl Brake** | `0%` .. `100%` | Turntable power-off pitch-down stop |
| 6 | **Drive Crush** | `0%` .. `100%` | Soft saturation + bit/sample-rate crush |
| 7 | **Stereo Width** | `0%` .. `200%` | Mid/Side width (`100%` = normal, `0%` = mono) |
| 8 | **Master Limit** | `0%` .. `100%` | Master bus soft-limiter drive & peak protection |

## Stutter Scratch Usage
1. Choose a scratch slice with **Scratch Sample** (`Baby 1`, `Baby 2`, `Chirp`, `Flare` from `dist/scratch_tools.wav`).
2. Set **Stutter Rate** to `Off` to scratch the sample continuously over the master audio, or choose a beat division (`1/4` to `1/64`) to stutter-gate the scratch and cross-duck the master rhythmically.
3. Turn **Scratch Jog** left or right from any position — the sample scrubs at your knob velocity and fades out automatically ~80 ms after you stop turning.

## Build & Validate
```bash
python3 scripts/build_amxd.py
python3 scripts/validate_amxd.py
```
