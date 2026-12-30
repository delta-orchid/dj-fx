#!/usr/bin/env python3
"""Build MasterDJFX.amxd using standard Max/MSP objects (no gen~)."""

from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT_DIR / "dist"
OUTPUT_PATH = DIST_DIR / "MasterDJFX.amxd"


class PatchBuilder:
    """Helper to construct a Max/MSP patcher with clean IDs and wiring."""

    def __init__(self, name: str = "MasterDJFX", width: float = 920.0, height: float = 520.0) -> None:
        self.name = name
        self._next_id = 1
        self.boxes: list[dict[str, Any]] = []
        self.lines: list[dict[str, Any]] = []
        self.width = width
        self.height = height

    def new_id(self) -> str:
        obj_id = f"obj-{self._next_id}"
        self._next_id += 1
        return obj_id

    def add_box(self, box_spec: dict[str, Any]) -> str:
        obj_id = box_spec.get("id") or self.new_id()
        box_spec["id"] = obj_id
        self.boxes.append({"box": box_spec})
        return obj_id

    def newobj(
        self,
        text: str,
        x: float,
        y: float,
        w: float = 120.0,
        h: float = 22.0,
        numinlets: int = 1,
        numoutlets: int = 1,
        outlettype: list[str] | None = None,
        **extra: Any,
    ) -> str:
        spec: dict[str, Any] = {
            "maxclass": "newobj",
            "text": text,
            "patching_rect": [x, y, w, h],
            "numinlets": numinlets,
            "numoutlets": numoutlets,
        }
        if outlettype is not None:
            spec["outlettype"] = outlettype
        spec.update(extra)
        return self.add_box(spec)

    def message(self, text: str, x: float, y: float, w: float = 80.0, h: float = 22.0) -> str:
        return self.add_box(
            {
                "maxclass": "message",
                "text": text,
                "patching_rect": [x, y, w, h],
                "numinlets": 2,
                "numoutlets": 1,
                "outlettype": [""],
            }
        )

    def comment(
        self,
        text: str,
        x: float,
        y: float,
        w: float = 140.0,
        h: float = 20.0,
        presentation: bool = False,
        presentation_rect: list[float] | None = None,
        fontsize: float = 11.0,
        textcolor: list[float] | None = None,
        textjustification: int = 0,
    ) -> str:
        spec: dict[str, Any] = {
            "maxclass": "comment",
            "text": text,
            "patching_rect": [x, y, w, h],
            "numinlets": 1,
            "numoutlets": 0,
            "fontsize": fontsize,
            "textjustification": textjustification,
        }
        if presentation:
            spec["presentation"] = 1
            spec["presentation_rect"] = presentation_rect or [x, y, w, h]
        if textcolor is not None:
            spec["textcolor"] = textcolor
        return self.add_box(spec)

    def live_dial(
        self,
        varname: str,
        longname: str,
        shortname: str,
        order: int,
        mmin: float,
        mmax: float,
        default: float,
        unitstyle: int,
        pres_x: float,
        pres_y: float,
        patch_x: float,
        patch_y: float,
        modmode: int = 0,
        appearance: int = 0,
    ) -> str:
        return self.add_box(
            {
                "maxclass": "live.dial",
                "varname": varname,
                "parameter_enable": 1,
                "numinlets": 1,
                "numoutlets": 2,
                "outlettype": ["", "float"],
                "patching_rect": [patch_x, patch_y, 44.0, 48.0],
                "presentation": 1,
                "presentation_rect": [pres_x, pres_y, 58.0, 48.0],
                "appearance": appearance,
                "saved_attribute_attributes": {
                    "valueof": {
                        "parameter_longname": longname,
                        "parameter_shortname": shortname,
                        "parameter_type": 0,
                        "parameter_mmin": mmin,
                        "parameter_mmax": mmax,
                        "parameter_initial_enable": 1,
                        "parameter_initial": [default],
                        "parameter_unitstyle": unitstyle,
                        "parameter_modmode": modmode,
                        "parameter_order": order,
                    }
                },
            }
        )

    def live_menu(
        self,
        varname: str,
        longname: str,
        shortname: str,
        order: int,
        items: list[str],
        default_idx: int,
        pres_x: float,
        pres_y: float,
        patch_x: float,
        patch_y: float,
    ) -> str:
        return self.add_box(
            {
                "maxclass": "live.menu",
                "varname": varname,
                "parameter_enable": 1,
                "numinlets": 1,
                "numoutlets": 3,
                "outlettype": ["", "", "float"],
                "patching_rect": [patch_x, patch_y, 80.0, 15.0],
                "presentation": 1,
                "presentation_rect": [pres_x, pres_y, 62.0, 18.0],
                "saved_attribute_attributes": {
                    "valueof": {
                        "parameter_longname": longname,
                        "parameter_shortname": shortname,
                        "parameter_type": 2,
                        "parameter_enum": items,
                        "parameter_initial_enable": 1,
                        "parameter_initial": [default_idx],
                        "parameter_order": order,
                    }
                },
            }
        )

    def subpatcher(
        self,
        title: str,
        sub: PatchBuilder,
        x: float,
        y: float,
        w: float = 130.0,
        h: float = 22.0,
        numinlets: int = 2,
        numoutlets: int = 2,
        outlettype: list[str] | None = None,
    ) -> str:
        if outlettype is None:
            outlettype = ["signal"] * numoutlets
        return self.add_box(
            {
                "maxclass": "newobj",
                "text": f"p {title}",
                "patching_rect": [x, y, w, h],
                "numinlets": numinlets,
                "numoutlets": numoutlets,
                "outlettype": outlettype,
                "patcher": sub.to_patcher_dict(),
            }
        )

    def connect(self, src_id: str, src_out: int, dst_id: str, dst_in: int) -> None:
        self.lines.append(
            {
                "patchline": {
                    "source": [src_id, src_out],
                    "destination": [dst_id, dst_in],
                }
            }
        )

    def to_patcher_dict(self, is_root: bool = False) -> dict[str, Any]:
        patcher: dict[str, Any] = {
            "fileversion": 1,
            "appversion": {
                "major": 8,
                "minor": 6,
                "revision": 2,
                "architecture": "x64",
                "modernui": 1,
            },
            "classnamespace": "box",
            "rect": [100.0, 100.0, self.width, self.height],
            "bglocked": 0,
            "openinpresentation": 1 if is_root else 0,
            "default_fontsize": 11.0,
            "default_fontname": "Arial",
            "gridonopen": 1,
            "gridsize": [15.0, 15.0],
            "boxes": self.boxes,
            "lines": self.lines,
        }
        if is_root:
            patcher["devicewidth"] = 610.0
            patcher["description"] = "Master DJ FX with 16 Push knobs and Stutter Scratch"
            patcher["tags"] = "DJ Master Stutter Scratch Push"
        return patcher


def add_inlets(p: PatchBuilder, count: int, start_x: float = 40.0, spacing: float = 90.0) -> list[str]:
    inlets = []
    for i in range(count):
        inlets.append(
            p.add_box(
                {
                    "maxclass": "inlet",
                    "patching_rect": [start_x + i * spacing, 20.0, 30.0, 30.0],
                    "numinlets": 0,
                    "numoutlets": 1,
                    "outlettype": [""],
                }
            )
        )
    return inlets


def add_outlets(p: PatchBuilder, count: int, y: float = 420.0, start_x: float = 40.0, spacing: float = 120.0) -> list[str]:
    outlets = []
    for i in range(count):
        outlets.append(
            p.add_box(
                {
                    "maxclass": "outlet",
                    "patching_rect": [start_x + i * spacing, y, 30.0, 30.0],
                    "numinlets": 1,
                    "numoutlets": 0,
                }
            )
        )
    return outlets


def smooth_sig(p: PatchBuilder, x: float, y: float, ramp_ms: float = 15.0) -> tuple[str, str]:
    """Create pack 0. <ramp_ms> -> line~ and return (in_id, line_id)."""
    pk = p.newobj(f"pack 0. {ramp_ms}", x, y, w=85.0, numinlets=2, numoutlets=1, outlettype=[""])
    ln = p.newobj("line~", x, y + 30.0, w=50.0, numinlets=2, numoutlets=2, outlettype=["signal", "bang"])
    p.connect(pk, 0, ln, 0)
    return pk, ln


def build_isolator_subpatch() -> PatchBuilder:
    """3-band DJ isolator EQ (Low < 250 Hz, Mid 250-2500 Hz, High > 2500 Hz)."""
    p = PatchBuilder("isolator_eq", 640.0, 480.0)
    in_l, in_r, in_low, in_mid, in_high = add_inlets(p, 5)
    out_l, out_r = add_outlets(p, 2, y=420.0)

    # Convert dB (-70..+6) to linear gain (0.0 at <= -69.5 dB)
    gains = []
    for idx, (in_db, gx) in enumerate([(in_low, 220.0), (in_mid, 340.0), (in_high, 460.0)]):
        ex = p.newobj(
            "expr ($f1 > -69.5) * pow(10.\\, $f1 / 20.)",
            gx,
            80.0,
            w=180.0,
            numinlets=1,
            numoutlets=1,
            outlettype=[""],
        )
        p.connect(in_db, 0, ex, 0)
        pk, ln = smooth_sig(p, gx, 115.0, 15.0)
        p.connect(ex, 0, pk, 0)
        gains.append(ln)

    for ch_in, ch_out, cx in [(in_l, out_l, 40.0), (in_r, out_r, 140.0)]:
        svf_lo = p.newobj("svf~ 250. 0.5", cx, 120.0, w=90.0, numinlets=3, numoutlets=4, outlettype=["signal"] * 4)
        svf_hi = p.newobj("svf~ 2500. 0.5", cx, 170.0, w=95.0, numinlets=3, numoutlets=4, outlettype=["signal"] * 4)
        p.connect(ch_in, 0, svf_lo, 0)
        p.connect(svf_lo, 1, svf_hi, 0)  # HPF of 250 Hz -> 2500 Hz crossover

        mul_lo = p.newobj("*~ 1.", cx, 240.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        mul_mid = p.newobj("*~ 1.", cx + 35.0, 240.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        mul_hi = p.newobj("*~ 1.", cx + 70.0, 240.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])

        p.connect(svf_lo, 0, mul_lo, 0)
        p.connect(gains[0], 0, mul_lo, 1)

        p.connect(svf_hi, 0, mul_mid, 0)
        p.connect(gains[1], 0, mul_mid, 1)

        p.connect(svf_hi, 1, mul_hi, 0)
        p.connect(gains[2], 0, mul_hi, 1)

        sum1 = p.newobj("+~", cx, 310.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sum2 = p.newobj("+~", cx, 355.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        p.connect(mul_lo, 0, sum1, 0)
        p.connect(mul_mid, 0, sum1, 1)
        p.connect(sum1, 0, sum2, 0)
        p.connect(mul_hi, 0, sum2, 1)
        p.connect(sum2, 0, ch_out, 0)

    return p


def build_filter_subpatch() -> PatchBuilder:
    """Bipolar DJ Filter: -100..0 LPF, 0 bypass, 0..+100 HPF."""
    p = PatchBuilder("dj_filter", 700.0, 500.0)
    in_l, in_r, in_flt, in_reso = add_inlets(p, 4)
    out_l, out_r = add_outlets(p, 2, y=440.0)

    # Frequency mapping
    freq_ex = p.newobj(
        "expr ($f1 < 0.) * (20000. * pow(40./20000.\\, -$f1/100.)) + ($f1 >= 0.) * (20. * pow(14000./20.\\, $f1/100.))",
        220.0,
        75.0,
        w=360.0,
        numinlets=1,
        numoutlets=1,
        outlettype=[""],
    )
    p.connect(in_flt, 0, freq_ex, 0)
    freq_pk, freq_ln = smooth_sig(p, 220.0, 110.0, 12.0)
    p.connect(freq_ex, 0, freq_pk, 0)

    # Resonance mapping 0..100 -> 0.1..0.92
    reso_ex = p.newobj("expr 0.1 + ($f1 / 100.) * 0.82", 420.0, 110.0, w=170.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_reso, 0, reso_ex, 0)
    reso_pk, reso_ln = smooth_sig(p, 420.0, 145.0, 12.0)
    p.connect(reso_ex, 0, reso_pk, 0)

    # Crossfade weights: LPF, HPF, Dry
    lpf_w_ex = p.newobj("expr ($f1 < 0.) * min(1.\\, -$f1 / 4.)", 220.0, 185.0, w=180.0, numinlets=1, numoutlets=1, outlettype=[""])
    hpf_w_ex = p.newobj("expr ($f1 > 0.) * min(1.\\, $f1 / 4.)", 410.0, 185.0, w=180.0, numinlets=1, numoutlets=1, outlettype=[""])
    dry_w_ex = p.newobj("expr 1. - min(1.\\, abs($f1) / 4.)", 600.0, 185.0, w=170.0, numinlets=1, numoutlets=1, outlettype=[""])
    for ex in (lpf_w_ex, hpf_w_ex, dry_w_ex):
        p.connect(in_flt, 0, ex, 0)

    lpf_pk, lpf_ln = smooth_sig(p, 220.0, 220.0, 10.0)
    hpf_pk, hpf_ln = smooth_sig(p, 410.0, 220.0, 10.0)
    dry_pk, dry_ln = smooth_sig(p, 600.0, 220.0, 10.0)
    p.connect(lpf_w_ex, 0, lpf_pk, 0)
    p.connect(hpf_w_ex, 0, hpf_pk, 0)
    p.connect(dry_w_ex, 0, dry_pk, 0)

    for ch_in, ch_out, cx in [(in_l, out_l, 40.0), (in_r, out_r, 150.0)]:
        svf = p.newobj("svf~ 1000. 0.1", cx, 260.0, w=95.0, numinlets=3, numoutlets=4, outlettype=["signal"] * 4)
        p.connect(ch_in, 0, svf, 0)
        p.connect(freq_ln, 0, svf, 1)
        p.connect(reso_ln, 0, svf, 2)

        m_lp = p.newobj("*~ 0.", cx, 315.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        m_hp = p.newobj("*~ 0.", cx + 45.0, 315.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        m_dry = p.newobj("*~ 1.", cx + 90.0, 315.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])

        p.connect(svf, 0, m_lp, 0)
        p.connect(lpf_ln, 0, m_lp, 1)
        p.connect(svf, 1, m_hp, 0)
        p.connect(hpf_ln, 0, m_hp, 1)
        p.connect(ch_in, 0, m_dry, 0)
        p.connect(dry_ln, 0, m_dry, 1)

        s1 = p.newobj("+~", cx, 365.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        s2 = p.newobj("+~", cx, 400.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        p.connect(m_lp, 0, s1, 0)
        p.connect(m_hp, 0, s1, 1)
        p.connect(s1, 0, s2, 0)
        p.connect(m_dry, 0, s2, 1)
        p.connect(s2, 0, ch_out, 0)

    return p


def build_beat_repeat_subpatch() -> PatchBuilder:
    """Beat Repeat / Roll using buffer~ #0_roll + record~ + groove~."""
    p = PatchBuilder("beat_repeat", 680.0, 480.0)
    in_l, in_r, in_roll, in_bpm = add_inlets(p, 4)
    out_l, out_r = add_outlets(p, 2, y=420.0)

    buf = p.newobj("buffer~ #0_roll 2000 2", 420.0, 30.0, w=140.0, numinlets=1, numoutlets=2, outlettype=["float", "bang"])
    del buf

    # Active when roll > 1.0%
    active_ex = p.newobj("expr $f1 > 1.", 240.0, 75.0, w=90.0, numinlets=1, numoutlets=1, outlettype=[""])
    rec_ex = p.newobj("expr $f1 <= 1.", 350.0, 75.0, w=90.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_roll, 0, active_ex, 0)
    p.connect(in_roll, 0, rec_ex, 0)

    rec = p.newobj("record~ #0_roll 2 @loop 1", 40.0, 140.0, w=150.0, numinlets=4, numoutlets=1, outlettype=["signal"])
    p.connect(in_l, 0, rec, 0)
    p.connect(in_r, 0, rec, 1)
    p.connect(rec_ex, 0, rec, 0)

    # Loop length in ms: 1/4 -> 1/32 based on roll knob (1..100) and BPM
    len_ex = p.newobj(
        "expr (60000. / max(40.\\, $f2)) * pow(2.\\, -int(min(3.\\, max(0.\\, ($f1 - 1.) / 25.))))",
        240.0,
        130.0,
        w=390.0,
        numinlets=2,
        numoutlets=1,
        outlettype=[""],
    )
    p.connect(in_roll, 0, len_ex, 0)
    p.connect(in_bpm, 0, len_ex, 1)

    sig_one = p.newobj("sig~ 1.", 160.0, 185.0, w=55.0, numinlets=1, numoutlets=1, outlettype=["signal"])
    grv = p.newobj("groove~ #0_roll 2 @loop 1 @loopinterp 1", 160.0, 235.0, w=210.0, numinlets=3, numoutlets=3, outlettype=["signal", "signal", "signal"])
    p.connect(sig_one, 0, grv, 0)

    msg_zero = p.message("0.", 230.0, 185.0, w=35.0)
    p.connect(msg_zero, 0, grv, 1)
    p.connect(len_ex, 0, grv, 2)

    # Trigger playback start when active toggles to 1
    sel_act = p.newobj("sel 1", 240.0, 185.0, w=45.0, numinlets=1, numoutlets=2, outlettype=["bang", ""])
    p.connect(active_ex, 0, sel_act, 0)
    p.connect(sel_act, 0, msg_zero, 0)

    # Wet/Dry crossfade
    wet_pk, wet_ln = smooth_sig(p, 400.0, 260.0, 8.0)
    dry_ex = p.newobj("expr 1. - $i1", 500.0, 225.0, w=80.0, numinlets=1, numoutlets=1, outlettype=[""])
    dry_pk, dry_ln = smooth_sig(p, 500.0, 260.0, 8.0)
    p.connect(active_ex, 0, wet_pk, 0)
    p.connect(active_ex, 0, dry_ex, 0)
    p.connect(dry_ex, 0, dry_pk, 0)

    for idx, (ch_in, ch_out, cx) in enumerate([(in_l, out_l, 40.0), (in_r, out_r, 150.0)]):
        m_wet = p.newobj("*~ 0.", cx, 330.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        m_dry = p.newobj("*~ 1.", cx + 50.0, 330.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sum_out = p.newobj("+~", cx, 375.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        p.connect(grv, idx, m_wet, 0)
        p.connect(wet_ln, 0, m_wet, 1)
        p.connect(ch_in, 0, m_dry, 0)
        p.connect(dry_ln, 0, m_dry, 1)
        p.connect(m_wet, 0, sum_out, 0)
        p.connect(m_dry, 0, sum_out, 1)
        p.connect(sum_out, 0, ch_out, 0)

    return p


def build_stutter_scratch_subpatch() -> PatchBuilder:
    """Sample-driven Stutter Scratch: 4-slice scratch_tools.wav + delta jog + 80ms auto-mute + stutter cross-gate."""
    p = PatchBuilder("stutter_scratch", 860.0, 620.0)
    in_l, in_r, in_sample, in_jog, in_rate, in_bpm = add_inlets(p, 6)
    out_l, out_r = add_outlets(p, 2, y=560.0)

    # Sample buffer + reliable host loading
    buf = p.newobj("buffer~ #0_scratch scratch_tools.wav", 520.0, 20.0, w=210.0, numinlets=1, numoutlets=2, outlettype=["float", "bang"])
    thisdev = p.newobj("live.thisdevice", 520.0, 55.0, w=90.0, numinlets=1, numoutlets=3, outlettype=["bang", "int", "int"])
    dfl = p.newobj("deferlow", 520.0, 85.0, w=55.0, numinlets=1, numoutlets=1, outlettype=[""])
    read_msg = p.message("read scratch_tools.wav", 520.0, 115.0, w=130.0)
    p.connect(thisdev, 0, dfl, 0)
    p.connect(dfl, 0, read_msg, 0)
    p.connect(read_msg, 0, buf, 0)

    # 4-slice coll from delta-orchid/scratch-tools
    lb_slice = p.newobj("loadbang", 220.0, 55.0, w=60.0, numinlets=1, numoutlets=1, outlettype=["bang"])
    def_slice = p.message("0", 220.0, 85.0, w=30.0)
    add_one = p.newobj("+ 1", 160.0, 115.0, w=35.0, numinlets=2, numoutlets=1, outlettype=["int"])
    p.connect(lb_slice, 0, def_slice, 0)
    p.connect(def_slice, 0, add_one, 0)
    p.connect(in_sample, 0, add_one, 0)

    coll = p.add_box(
        {
            "maxclass": "newobj",
            "text": "coll #0_slice_points @embed 1",
            "patching_rect": [160.0, 150.0, 175.0, 22.0],
            "numinlets": 1,
            "numoutlets": 4,
            "outlettype": ["", "", "", ""],
            "saved_object_attributes": {"embed": 1, "precision": 6},
            "coll_data": {
                "count": 4,
                "data": [
                    {"key": 1, "value": [0.0, 250.0]},
                    {"key": 2, "value": [250.0, 540.0]},
                    {"key": 3, "value": [540.0, 850.0]},
                    {"key": 4, "value": [850.0, 1200.0]},
                ],
            },
        }
    )
    unpk = p.newobj("unpack 0. 0.", 160.0, 185.0, w=85.0, numinlets=1, numoutlets=2, outlettype=["float", "float"])
    t_start = p.newobj("t f f", 160.0, 220.0, w=40.0, numinlets=1, numoutlets=2, outlettype=["float", "float"])
    p.connect(add_one, 0, coll, 0)
    p.connect(coll, 0, unpk, 0)
    p.connect(unpk, 0, t_start, 0)

    # Jog velocity/delta detector (bucket 2 -> '-' -> speed + 80ms auto-mute VCA)
    bkt = p.newobj("bucket 2", 360.0, 75.0, w=60.0, numinlets=1, numoutlets=2, outlettype=["", ""])
    diff = p.newobj("- 0.", 360.0, 110.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["float"])
    p.connect(in_jog, 0, bkt, 0)
    p.connect(bkt, 1, diff, 1)
    p.connect(bkt, 0, diff, 0)

    spd_ex = p.newobj("expr max(-4.0\\, min(4.0\\, $f1 * 0.6))", 360.0, 145.0, w=185.0, numinlets=1, numoutlets=1, outlettype=[""])
    spd_pk = p.newobj("pack 0. 10.", 360.0, 180.0, w=70.0, numinlets=2, numoutlets=1, outlettype=[""])
    spd_ln = p.newobj("line~ 0.", 360.0, 215.0, w=55.0, numinlets=2, numoutlets=2, outlettype=["signal", "bang"])
    p.connect(diff, 0, spd_ex, 0)
    p.connect(spd_ex, 0, spd_pk, 0)
    p.connect(spd_pk, 0, spd_ln, 0)

    # Auto-mute VCA: opens in 8ms on movement, closes in 80ms after 80ms idle
    t_act = p.newobj("t b f", 560.0, 145.0, w=40.0, numinlets=1, numoutlets=2, outlettype=["bang", "float"])
    mv_ex = p.newobj("expr abs($f1) > 0.01", 610.0, 180.0, w=120.0, numinlets=1, numoutlets=1, outlettype=[""])
    mv_sel = p.newobj("sel 1", 610.0, 210.0, w=45.0, numinlets=1, numoutlets=2, outlettype=["bang", ""])
    vca_on = p.message("1. 8", 610.0, 240.0, w=45.0)
    idle_del = p.newobj("delay 80", 520.0, 180.0, w=65.0, numinlets=2, numoutlets=1, outlettype=["bang"])
    t_idle = p.newobj("t b b", 520.0, 210.0, w=45.0, numinlets=1, numoutlets=2, outlettype=["bang", "bang"])
    vca_off = p.message("0. 80", 520.0, 240.0, w=50.0)
    spd_zero = p.message("0. 20", 450.0, 215.0, w=50.0)
    vca_ln = p.newobj("line~ 0.", 560.0, 280.0, w=55.0, numinlets=2, numoutlets=2, outlettype=["signal", "bang"])

    p.connect(diff, 0, t_act, 0)
    p.connect(t_act, 1, mv_ex, 0)
    p.connect(mv_ex, 0, mv_sel, 0)
    p.connect(mv_sel, 0, vca_on, 0)
    p.connect(vca_on, 0, vca_ln, 0)
    p.connect(t_act, 0, idle_del, 0)
    p.connect(idle_del, 0, t_idle, 0)
    p.connect(t_idle, 1, vca_off, 0)
    p.connect(vca_off, 0, vca_ln, 0)
    p.connect(t_idle, 0, spd_zero, 0)
    p.connect(spd_zero, 0, spd_ln, 0)

    grv = p.newobj("groove~ #0_scratch 2 @loop 1 @loopinterp 1", 160.0, 265.0, w=230.0, numinlets=3, numoutlets=3, outlettype=["signal", "signal", "signal"])
    p.connect(spd_ln, 0, grv, 0)
    p.connect(t_start, 0, grv, 0)
    p.connect(t_start, 1, grv, 1)
    p.connect(unpk, 1, grv, 2)

    # Stutter Gate (0=Off, 1=1/4 .. 5=1/64)
    rate_hz_ex = p.newobj(
        "expr ($i1 > 0) * (max(40.\\, $f2) / 60.) * pow(2.\\, max(0\\, $i1 - 1))",
        680.0,
        255.0,
        w=175.0,
        numinlets=2,
        numoutlets=1,
        outlettype=[""],
    )
    p.connect(in_rate, 0, rate_hz_ex, 0)
    p.connect(in_bpm, 0, rate_hz_ex, 1)

    ph = p.newobj("phasor~ 4.", 680.0, 290.0, w=70.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    cmp_gate = p.newobj("<~ 0.5", 680.0, 325.0, w=50.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    stut_pulse = p.newobj("slide~ 40 40", 680.0, 360.0, w=75.0, numinlets=3, numoutlets=1, outlettype=["signal"])
    p.connect(rate_hz_ex, 0, ph, 0)
    p.connect(ph, 0, cmp_gate, 0)
    p.connect(cmp_gate, 0, stut_pulse, 0)

    is_stut = p.newobj("expr $i1 > 0", 520.0, 325.0, w=85.0, numinlets=1, numoutlets=1, outlettype=[""])
    stut_pk, stut_on = smooth_sig(p, 520.0, 355.0, 8.0)
    p.connect(in_rate, 0, is_stut, 0)
    p.connect(is_stut, 0, stut_pk, 0)

    # scratch_gate = (1 - stut_on) + (stut_on * stut_pulse)
    inv_stut = p.newobj("!-~ 1.", 520.0, 415.0, w=55.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    stut_mod = p.newobj("*~ 0.", 620.0, 415.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    scr_gate = p.newobj("+~", 560.0, 450.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    p.connect(stut_on, 0, inv_stut, 0)
    p.connect(stut_on, 0, stut_mod, 0)
    p.connect(stut_pulse, 0, stut_mod, 1)
    p.connect(inv_stut, 0, scr_gate, 0)
    p.connect(stut_mod, 0, scr_gate, 1)

    # master_gain = 1.0 - (vca_ln * stut_on * scr_gate)
    duck_1 = p.newobj("*~ 0.", 430.0, 415.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    duck_2 = p.newobj("*~ 0.", 430.0, 450.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    mst_gain = p.newobj("!-~ 1.", 430.0, 485.0, w=55.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    p.connect(vca_ln, 0, duck_1, 0)
    p.connect(stut_on, 0, duck_1, 1)
    p.connect(duck_1, 0, duck_2, 0)
    p.connect(scr_gate, 0, duck_2, 1)
    p.connect(duck_2, 0, mst_gain, 0)

    # scratch_amp = vca_ln * scr_gate
    scr_amp = p.newobj("*~ 0.", 340.0, 450.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    p.connect(vca_ln, 0, scr_amp, 0)
    p.connect(scr_gate, 0, scr_amp, 1)

    for idx, (ch_in, ch_out, cx) in enumerate([(in_l, out_l, 40.0), (in_r, out_r, 180.0)]):
        m_mst = p.newobj("*~ 1.", cx, 485.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        m_scr = p.newobj("*~ 0.", cx + 55.0, 485.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sum_out = p.newobj("+~", cx, 525.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        p.connect(ch_in, 0, m_mst, 0)
        p.connect(mst_gain, 0, m_mst, 1)
        p.connect(grv, idx, m_scr, 0)
        p.connect(scr_amp, 0, m_scr, 1)
        p.connect(m_mst, 0, sum_out, 0)
        p.connect(m_scr, 0, sum_out, 1)
        p.connect(sum_out, 0, ch_out, 0)

    return p


def build_vinyl_brake_subpatch() -> PatchBuilder:
    """Vinyl Brake: smoothly ramps delay time upward to simulate turntable power-off."""
    p = PatchBuilder("vinyl_brake", 560.0, 440.0)
    in_l, in_r, in_brk = add_inlets(p, 3)
    out_l, out_r = add_outlets(p, 2, y=380.0)

    # Target delay time (0..1800 ms) with 900 ms ramp for turntable inertia
    del_ex = p.newobj("expr ($f1 / 100.) * 1800.", 240.0, 80.0, w=145.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_brk, 0, del_ex, 0)
    del_pk, del_ln = smooth_sig(p, 240.0, 115.0, 900.0)
    p.connect(del_ex, 0, del_pk, 0)

    # Mute tail when fully braked (> 95%)
    amp_ex = p.newobj("expr 1. - max(0.\\, ($f1 - 92.) / 8.)", 400.0, 80.0, w=175.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_brk, 0, amp_ex, 0)
    amp_pk, amp_ln = smooth_sig(p, 400.0, 115.0, 60.0)
    p.connect(amp_ex, 0, amp_pk, 0)

    for ch_in, ch_out, cx in [(in_l, out_l, 40.0), (in_r, out_r, 140.0)]:
        ti = p.newobj("tapin~ 2000", cx, 180.0, w=80.0, numinlets=1, numoutlets=1, outlettype=["tapconnect"])
        to = p.newobj("tapout~ 0.", cx, 225.0, w=70.0, numinlets=1, numoutlets=1, outlettype=["signal"])
        mul = p.newobj("*~ 1.", cx, 285.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        p.connect(ch_in, 0, ti, 0)
        p.connect(ti, 0, to, 0)
        p.connect(del_ln, 0, to, 0)
        p.connect(to, 0, mul, 0)
        p.connect(amp_ln, 0, mul, 1)
        p.connect(mul, 0, ch_out, 0)

    return p


def build_drive_crush_subpatch() -> PatchBuilder:
    """Saturation (tanh~) + Bit/Sample-Rate Crush (degrade~) with wet/dry blend."""
    p = PatchBuilder("drive_crush", 640.0, 460.0)
    in_l, in_r, in_drv = add_inlets(p, 3)
    out_l, out_r = add_outlets(p, 2, y=400.0)

    gain_ex = p.newobj("expr 1. + ($f1 / 100.) * 5.", 240.0, 75.0, w=140.0, numinlets=1, numoutlets=1, outlettype=[""])
    sr_ex = p.newobj("expr 1. - ($f1 / 100.) * 0.85", 240.0, 115.0, w=150.0, numinlets=1, numoutlets=1, outlettype=[""])
    bit_ex = p.newobj("expr int(24 - ($f1 / 100.) * 19)", 410.0, 115.0, w=150.0, numinlets=1, numoutlets=1, outlettype=[""])
    wet_ex = p.newobj("expr $f1 / 100.", 410.0, 75.0, w=90.0, numinlets=1, numoutlets=1, outlettype=[""])
    dry_ex = p.newobj("expr 1. - ($f1 / 100.)", 510.0, 75.0, w=100.0, numinlets=1, numoutlets=1, outlettype=[""])

    for ex in (gain_ex, sr_ex, bit_ex, wet_ex, dry_ex):
        p.connect(in_drv, 0, ex, 0)

    g_pk, g_ln = smooth_sig(p, 240.0, 155.0, 10.0)
    w_pk, w_ln = smooth_sig(p, 410.0, 155.0, 10.0)
    d_pk, d_ln = smooth_sig(p, 510.0, 155.0, 10.0)
    p.connect(gain_ex, 0, g_pk, 0)
    p.connect(wet_ex, 0, w_pk, 0)
    p.connect(dry_ex, 0, d_pk, 0)

    for ch_in, ch_out, cx in [(in_l, out_l, 40.0), (in_r, out_r, 140.0)]:
        pre = p.newobj("*~ 1.", cx, 210.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sat = p.newobj("tanh~", cx, 245.0, w=45.0, numinlets=1, numoutlets=1, outlettype=["signal"])
        deg = p.newobj("degrade~ 1. 24", cx, 280.0, w=85.0, numinlets=3, numoutlets=1, outlettype=["signal"])
        m_w = p.newobj("*~ 0.", cx, 325.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        m_d = p.newobj("*~ 1.", cx + 50.0, 325.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        s = p.newobj("+~", cx, 365.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])

        p.connect(ch_in, 0, pre, 0)
        p.connect(g_ln, 0, pre, 1)
        p.connect(pre, 0, sat, 0)
        p.connect(sat, 0, deg, 0)
        p.connect(sr_ex, 0, deg, 1)
        p.connect(bit_ex, 0, deg, 2)
        p.connect(deg, 0, m_w, 0)
        p.connect(w_ln, 0, m_w, 1)
        p.connect(ch_in, 0, m_d, 0)
        p.connect(d_ln, 0, m_d, 1)
        p.connect(m_w, 0, s, 0)
        p.connect(m_d, 0, s, 1)
        p.connect(s, 0, ch_out, 0)

    return p


def build_echo_wash_subpatch() -> PatchBuilder:
    """Tempo-synced stereo Echo Wash with HPF in feedback loop."""
    p = PatchBuilder("echo_wash", 640.0, 460.0)
    in_l, in_r, in_wet, in_fdbk, in_bpm = add_inlets(p, 5)
    out_l, out_r = add_outlets(p, 2, y=400.0)

    # Dotted-1/8th delay time in ms
    del_ex = p.newobj("expr min(1950.\\, max(20.\\, (60000. / max(40.\\, $f1)) * 0.75))", 260.0, 75.0, w=320.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_bpm, 0, del_ex, 0)
    del_pk, del_ln = smooth_sig(p, 260.0, 110.0, 25.0)
    p.connect(del_ex, 0, del_pk, 0)

    wet_ex = p.newobj("expr $f1 / 100.", 400.0, 110.0, w=85.0, numinlets=1, numoutlets=1, outlettype=[""])
    fb_ex = p.newobj("expr ($f1 / 100.) * 0.92", 500.0, 110.0, w=125.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_wet, 0, wet_ex, 0)
    p.connect(in_fdbk, 0, fb_ex, 0)
    w_pk, w_ln = smooth_sig(p, 400.0, 150.0, 12.0)
    fb_pk, fb_ln = smooth_sig(p, 500.0, 150.0, 12.0)
    p.connect(wet_ex, 0, w_pk, 0)
    p.connect(fb_ex, 0, fb_pk, 0)

    for ch_in, ch_out, cx in [(in_l, out_l, 40.0), (in_r, out_r, 150.0)]:
        ti = p.newobj("tapin~ 2000", cx, 195.0, w=80.0, numinlets=1, numoutlets=1, outlettype=["tapconnect"])
        to = p.newobj("tapout~ 375.", cx, 235.0, w=75.0, numinlets=1, numoutlets=1, outlettype=["signal"])
        hpf = p.newobj("svf~ 350. 0.3", cx, 275.0, w=85.0, numinlets=3, numoutlets=4, outlettype=["signal"] * 4)
        fb = p.newobj("*~ 0.", cx + 55.0, 315.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        wet_m = p.newobj("*~ 0.", cx, 315.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sum_out = p.newobj("+~", cx, 355.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])

        p.connect(ch_in, 0, ti, 0)
        p.connect(ti, 0, to, 0)
        p.connect(del_ln, 0, to, 0)
        p.connect(to, 0, hpf, 0)
        p.connect(hpf, 1, fb, 0)
        p.connect(fb_ln, 0, fb, 1)
        p.connect(fb, 0, ti, 0)
        p.connect(hpf, 1, wet_m, 0)
        p.connect(w_ln, 0, wet_m, 1)
        p.connect(ch_in, 0, sum_out, 0)
        p.connect(wet_m, 0, sum_out, 1)
        p.connect(sum_out, 0, ch_out, 0)

    return p


def build_reverb_wash_subpatch() -> PatchBuilder:
    """Stereo Schroeder Reverb Wash using core comb~ and allpass~ objects."""
    p = PatchBuilder("reverb_wash", 640.0, 480.0)
    in_l, in_r, in_wet = add_inlets(p, 3)
    out_l, out_r = add_outlets(p, 2, y=420.0)

    wet_ex = p.newobj("expr ($f1 / 100.) * 0.45", 320.0, 75.0, w=130.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_wet, 0, wet_ex, 0)
    w_pk, w_ln = smooth_sig(p, 320.0, 110.0, 15.0)
    p.connect(wet_ex, 0, w_pk, 0)

    comb_times_l = [29.7, 37.1, 41.1, 43.7]
    comb_times_r = [31.3, 38.9, 42.3, 45.1]

    for ch_in, ch_out, times, cx in [(in_l, out_l, comb_times_l, 40.0), (in_r, out_r, comb_times_r, 320.0)]:
        hpf = p.newobj("svf~ 280. 0.25", cx, 140.0, w=90.0, numinlets=3, numoutlets=4, outlettype=["signal"] * 4)
        p.connect(ch_in, 0, hpf, 0)

        comb_sum = p.newobj("+~", cx, 240.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        for i, dt in enumerate(times):
            cb = p.newobj(f"comb~ 100 {dt} 0.35 0.78", cx + i * 60.0, 190.0, w=125.0, numinlets=5, numoutlets=1, outlettype=["signal"])
            p.connect(hpf, 1, cb, 0)
            p.connect(cb, 0, comb_sum, 0 if i < 2 else 1)

        ap1 = p.newobj("allpass~ 50 5.0 0.7", cx, 280.0, w=115.0, numinlets=3, numoutlets=1, outlettype=["signal"])
        ap2 = p.newobj("allpass~ 50 1.7 0.7", cx, 315.0, w=115.0, numinlets=3, numoutlets=1, outlettype=["signal"])
        wet_m = p.newobj("*~ 0.", cx, 350.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sum_out = p.newobj("+~", cx, 385.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])

        p.connect(comb_sum, 0, ap1, 0)
        p.connect(ap1, 0, ap2, 0)
        p.connect(ap2, 0, wet_m, 0)
        p.connect(w_ln, 0, wet_m, 1)
        p.connect(ch_in, 0, sum_out, 0)
        p.connect(wet_m, 0, sum_out, 1)
        p.connect(sum_out, 0, ch_out, 0)

    return p


def build_width_limiter_subpatch() -> PatchBuilder:
    """M/S Stereo Width (0..200%) + Master Soft Limiter (tanh~ + clip~)."""
    p = PatchBuilder("width_and_limiter", 640.0, 480.0)
    in_l, in_r, in_width, in_lim = add_inlets(p, 4)
    out_l, out_r = add_outlets(p, 2, y=420.0)

    w_ex = p.newobj("expr $f1 / 100.", 240.0, 75.0, w=85.0, numinlets=1, numoutlets=1, outlettype=[""])
    lim_ex = p.newobj("expr 1. + ($f1 / 100.) * 0.8", 360.0, 75.0, w=145.0, numinlets=1, numoutlets=1, outlettype=[""])
    p.connect(in_width, 0, w_ex, 0)
    p.connect(in_lim, 0, lim_ex, 0)
    w_pk, w_ln = smooth_sig(p, 240.0, 110.0, 12.0)
    l_pk, l_ln = smooth_sig(p, 360.0, 110.0, 12.0)
    p.connect(w_ex, 0, w_pk, 0)
    p.connect(lim_ex, 0, l_pk, 0)

    # M = (L + R) * 0.5, S = (L - R) * 0.5
    add_lr = p.newobj("+~", 40.0, 120.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    sub_lr = p.newobj("-~", 120.0, 120.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    p.connect(in_l, 0, add_lr, 0)
    p.connect(in_r, 0, add_lr, 1)
    p.connect(in_l, 0, sub_lr, 0)
    p.connect(in_r, 0, sub_lr, 1)

    mid = p.newobj("*~ 0.5", 40.0, 160.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    side = p.newobj("*~ 0.5", 120.0, 160.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    side_w = p.newobj("*~ 1.", 120.0, 200.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    p.connect(add_lr, 0, mid, 0)
    p.connect(sub_lr, 0, side, 0)
    p.connect(side, 0, side_w, 0)
    p.connect(w_ln, 0, side_w, 1)

    rec_l = p.newobj("+~", 40.0, 250.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    rec_r = p.newobj("-~", 120.0, 250.0, w=40.0, numinlets=2, numoutlets=1, outlettype=["signal"])
    p.connect(mid, 0, rec_l, 0)
    p.connect(side_w, 0, rec_l, 1)
    p.connect(mid, 0, rec_r, 0)
    p.connect(side_w, 0, rec_r, 1)

    for rec_ch, ch_out, cx in [(rec_l, out_l, 40.0), (rec_r, out_r, 140.0)]:
        drv = p.newobj("*~ 1.", cx, 300.0, w=45.0, numinlets=2, numoutlets=1, outlettype=["signal"])
        sat = p.newobj("tanh~", cx, 335.0, w=45.0, numinlets=1, numoutlets=1, outlettype=["signal"])
        clp = p.newobj("clip~ -0.98 0.98", cx, 370.0, w=95.0, numinlets=3, numoutlets=1, outlettype=["signal"])
        p.connect(rec_ch, 0, drv, 0)
        p.connect(l_ln, 0, drv, 1)
        p.connect(drv, 0, sat, 0)
        p.connect(sat, 0, clp, 0)
        p.connect(clp, 0, ch_out, 0)

    return p


def build_root_patch() -> PatchBuilder:
    root = PatchBuilder("MasterDJFX", 1040.0, 680.0)

    # Presentation header labels
    root.comment("MASTER DJ FX  |  BANK 1: MAIN DJ", 14.0, 6.0, 240.0, 18.0, presentation=True, presentation_rect=[14.0, 6.0, 260.0, 18.0], fontsize=11.0)
    root.comment("BANK 2: FX & MASTER", 14.0, 88.0, 240.0, 18.0, presentation=True, presentation_rect=[14.0, 88.0, 240.0, 18.0], fontsize=11.0)

    # 16 Controls (Bank 1: y=26, Bank 2: y=108)
    b1_y, b2_y = 26.0, 108.0
    col_w = 72.0

    # Bank 1: Main DJ
    k_filter = root.live_dial("filter", "Filter", "Filter", 1, -100.0, 100.0, 0.0, 5, 14.0 + 0 * col_w, b1_y, 20.0, 30.0, modmode=3)
    k_reso = root.live_dial("filter_reso", "Filter Reso", "Reso", 2, 0.0, 100.0, 15.0, 5, 14.0 + 1 * col_w, b1_y, 85.0, 30.0)
    k_low = root.live_dial("low_kill", "Low Kill", "Low", 3, -70.0, 6.0, 0.0, 4, 14.0 + 2 * col_w, b1_y, 150.0, 30.0)
    k_mid = root.live_dial("mid_kill", "Mid Kill", "Mid", 4, -70.0, 6.0, 0.0, 4, 14.0 + 3 * col_w, b1_y, 215.0, 30.0)
    k_high = root.live_dial("high_kill", "High Kill", "High", 5, -70.0, 6.0, 0.0, 4, 14.0 + 4 * col_w, b1_y, 280.0, 30.0)
    k_scrsample = root.live_menu(
        "scratch_sample",
        "Scratch Sample",
        "Sample",
        6,
        ["Baby 1", "Baby 2", "Chirp", "Flare"],
        0,
        14.0 + 5 * col_w,
        b1_y + 14.0,
        345.0,
        40.0,
    )
    root.comment("Sample", 14.0 + 5 * col_w, b1_y, 62.0, 14.0, presentation=True, presentation_rect=[14.0 + 5 * col_w, b1_y, 62.0, 14.0], fontsize=9.5, textjustification=1)
    k_scrjog = root.live_dial("scratch_jog", "Scratch Jog", "Jog", 7, -100.0, 100.0, 0.0, 5, 14.0 + 6 * col_w, b1_y, 410.0, 30.0, modmode=3)
    k_stutter = root.live_menu(
        "stutter_rate",
        "Stutter Rate",
        "Stutter",
        8,
        ["Off", "1/4", "1/8", "1/16", "1/32", "1/64"],
        0,
        14.0 + 7 * col_w,
        b1_y + 14.0,
        475.0,
        40.0,
    )
    root.comment("Stutter", 14.0 + 7 * col_w, b1_y, 62.0, 14.0, presentation=True, presentation_rect=[14.0 + 7 * col_w, b1_y, 62.0, 14.0], fontsize=9.5, textjustification=1)

    # Bank 2: FX & Master
    k_roll = root.live_dial("beat_repeat", "Beat Repeat", "Roll", 9, 0.0, 100.0, 0.0, 5, 14.0 + 0 * col_w, b2_y, 20.0, 100.0)
    k_echo = root.live_dial("echo_wash", "Echo Wash", "Echo", 10, 0.0, 100.0, 0.0, 5, 14.0 + 1 * col_w, b2_y, 85.0, 100.0)
    k_fdbk = root.live_dial("echo_fdbk", "Echo Fdbk", "Fdbk", 11, 0.0, 100.0, 45.0, 5, 14.0 + 2 * col_w, b2_y, 150.0, 100.0)
    k_verb = root.live_dial("reverb_wash", "Reverb Wash", "Reverb", 12, 0.0, 100.0, 0.0, 5, 14.0 + 3 * col_w, b2_y, 215.0, 100.0)
    k_brake = root.live_dial("vinyl_brake", "Vinyl Brake", "Brake", 13, 0.0, 100.0, 0.0, 5, 14.0 + 4 * col_w, b2_y, 280.0, 100.0)
    k_drive = root.live_dial("drive_crush", "Drive Crush", "Drive", 14, 0.0, 100.0, 0.0, 5, 14.0 + 5 * col_w, b2_y, 345.0, 100.0)
    k_width = root.live_dial("stereo_width", "Stereo Width", "Width", 15, 0.0, 200.0, 100.0, 5, 14.0 + 6 * col_w, b2_y, 410.0, 100.0)
    k_limit = root.live_dial("master_limit", "Master Limit", "Limit", 16, 0.0, 100.0, 25.0, 5, 14.0 + 7 * col_w, b2_y, 475.0, 100.0)

    # Ableton Push 2x8 Banks
    root.add_box(
        {
            "maxclass": "newobj",
            "text": "live.banks",
            "patching_rect": [620.0, 40.0, 75.0, 22.0],
            "numinlets": 1,
            "numoutlets": 0,
            "saved_object_attributes": {
                "banks": [
                    {
                        "name": "Main DJ",
                        "parameters": [
                            "Filter",
                            "Filter Reso",
                            "Low Kill",
                            "Mid Kill",
                            "High Kill",
                            "Scratch Sample",
                            "Scratch Jog",
                            "Stutter Rate",
                        ],
                    },
                    {
                        "name": "FX & Master",
                        "parameters": [
                            "Beat Repeat",
                            "Echo Wash",
                            "Echo Fdbk",
                            "Reverb Wash",
                            "Vinyl Brake",
                            "Drive Crush",
                            "Stereo Width",
                            "Master Limit",
                        ],
                    },
                ]
            },
        }
    )

    # Audio I/O & Transport Sync
    plug_in = root.newobj("plugin~", 40.0, 190.0, w=55.0, numinlets=2, numoutlets=2, outlettype=["signal", "signal"])
    plug_out = root.newobj("plugout~", 40.0, 620.0, w=60.0, numinlets=2, numoutlets=0, outlettype=[])
    sync = root.newobj("plugsync~", 620.0, 100.0, w=70.0, numinlets=1, numoutlets=9, outlettype=["int", "int", "int", "float", "int", "int", "float", "float", "int"])

    lb = root.newobj("loadbang", 740.0, 60.0, w=60.0, numinlets=1, numoutlets=1, outlettype=["bang"])
    bpm_def = root.message("120.", 740.0, 95.0, w=45.0)
    bpm_f = root.newobj("float 120.", 680.0, 145.0, w=60.0, numinlets=2, numoutlets=1, outlettype=["float"])
    root.connect(lb, 0, bpm_def, 0)
    root.connect(bpm_def, 0, bpm_f, 0)
    root.connect(sync, 6, bpm_f, 0)

    # Subpatchers in signal order
    p_iso = root.subpatcher("isolator_eq", build_isolator_subpatch(), 40.0, 235.0, 120.0, 22.0, 5, 2)
    p_flt = root.subpatcher("dj_filter", build_filter_subpatch(), 40.0, 280.0, 120.0, 22.0, 4, 2)
    p_roll = root.subpatcher("beat_repeat", build_beat_repeat_subpatch(), 40.0, 325.0, 120.0, 22.0, 4, 2)
    p_scr = root.subpatcher("stutter_scratch", build_stutter_scratch_subpatch(), 40.0, 370.0, 130.0, 22.0, 6, 2)
    p_brk = root.subpatcher("vinyl_brake", build_vinyl_brake_subpatch(), 40.0, 415.0, 120.0, 22.0, 3, 2)
    p_drv = root.subpatcher("drive_crush", build_drive_crush_subpatch(), 40.0, 460.0, 120.0, 22.0, 3, 2)
    p_echo = root.subpatcher("echo_wash", build_echo_wash_subpatch(), 40.0, 505.0, 120.0, 22.0, 5, 2)
    p_verb = root.subpatcher("reverb_wash", build_reverb_wash_subpatch(), 40.0, 545.0, 120.0, 22.0, 3, 2)
    p_lim = root.subpatcher("width_and_limiter", build_width_limiter_subpatch(), 40.0, 585.0, 140.0, 22.0, 4, 2)

    # Stereo audio chain
    chain = [plug_in, p_iso, p_flt, p_roll, p_scr, p_brk, p_drv, p_echo, p_verb, p_lim, plug_out]
    for src, dst in zip(chain, chain[1:]):
        root.connect(src, 0, dst, 0)
        root.connect(src, 1, dst, 1)

    # Control wiring
    root.connect(k_low, 0, p_iso, 2)
    root.connect(k_mid, 0, p_iso, 3)
    root.connect(k_high, 0, p_iso, 4)

    root.connect(k_filter, 0, p_flt, 2)
    root.connect(k_reso, 0, p_flt, 3)

    root.connect(k_roll, 0, p_roll, 2)
    root.connect(bpm_f, 0, p_roll, 3)

    root.connect(k_scrsample, 0, p_scr, 2)
    root.connect(k_scrjog, 0, p_scr, 3)
    root.connect(k_stutter, 0, p_scr, 4)
    root.connect(bpm_f, 0, p_scr, 5)

    root.connect(k_brake, 0, p_brk, 2)
    root.connect(k_drive, 0, p_drv, 2)

    root.connect(k_echo, 0, p_echo, 2)
    root.connect(k_fdbk, 0, p_echo, 3)
    root.connect(bpm_f, 0, p_echo, 4)

    root.connect(k_verb, 0, p_verb, 2)

    root.connect(k_width, 0, p_lim, 2)
    root.connect(k_limit, 0, p_lim, 3)

    return root


def write_amxd(patcher_dict: dict[str, Any], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    json_bytes = json.dumps({"patcher": patcher_dict}, indent=2).encode("utf-8") + b"\n"
    header = (
        b"ampf"
        + struct.pack("<I", 4)
        + b"aaaa"
        + b"meta"
        + struct.pack("<I", 4)
        + b"\x00\x00\x00\x00"
        + b"ptch"
        + struct.pack("<I", len(json_bytes))
    )
    out_path.write_bytes(header + json_bytes)


def main() -> None:
    root = build_root_patch()
    write_amxd(root.to_patcher_dict(is_root=True), OUTPUT_PATH)
    print(f"Built {OUTPUT_PATH} ({OUTPUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
