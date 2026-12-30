# MasterDJFX (Ableton Max for Live)

A 14-knob (2 pages on Ableton Push: 8 + 6) Max for Live Master DJ FX plugin built with standard Max/MSP objects only (no `gen~`).

## Installation
Drop [`dist/MasterDJFX.amxd`](dist/MasterDJFX.amxd) onto the **Master** track in Ableton Live 12.

## Ableton Push 14-Knob Layout (`live.banks`)

### Bank 1: Main DJ
| Knob | Parameter | Range | Description |
| :--- | :--- | :--- | :--- |
| 1 | **Filter** | `-100%` .. `+100%` | Bipolar DJ filter (`< 0%` LPF, `0%` bypass, `> 0%` HPF) |
| 2 | **Filter Reso** | `0%` .. `100%` | Filter resonance |
| 3 | **Duck Amt** | `0%` .. `100%` | Master ducking percentage during stutter pulses when `Stutter Rate` != `Off` (no effect when `Off`) |
| 4 | **Sample Volume** | `-70 dB` .. `+6 dB` | Playback volume of the scratch sample (`0 dB` default) |
| 5 | **Scratch Sample** | `Baby 1`, `Baby 2`, `Chirp`, `Flare` | Selects one of the 4 scratch slices from `scratch_tools.wav` |
| 6 | **Scratch Jog** | `-100%` .. `+100%` | Velocity/delta platter scrub (plays continuously while turning, auto-mutes ~80 ms after stopping) |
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

## Stutter Scratch Usage
1. Choose a scratch slice with **Scratch Sample** (`Baby 1`, `Baby 2`, `Chirp`, `Flare` from `dist/scratch_tools.wav`).
2. Set **Stutter Rate** to `Off` to scratch the sample continuously over the untouched master audio, or choose a beat division (`1/4` to `1/64`) to stutter-duck the master track by **Duck Amt (%)** while the scratch sample plays continuously on top.
3. Turn **Scratch Jog** left or right from any position — the sample scrubs at your knob velocity and fades out automatically ~80 ms after you stop turning.

## Build & Validate
```bash
python3 scripts/build_amxd.py
python3 scripts/validate_amxd.py
```
