#!/usr/bin/env python3
"""Validate MasterDJFX.amxd binary container, patcher graph, and 2x8 Push banks."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path
from typing import Any


AMXD_PATH = Path(__file__).resolve().parent.parent / "dist" / "MasterDJFX.amxd"


def validate_patcher(patcher: dict[str, Any], path: str = "root") -> list[str]:
    errors: list[str] = []
    boxes = patcher.get("boxes", [])
    lines = patcher.get("lines", [])

    box_map: dict[str, dict[str, Any]] = {}
    for item in boxes:
        box = item.get("box", {})
        bid = box.get("id")
        if not bid:
            errors.append(f"{path}: box missing id")
            continue
        if bid in box_map:
            errors.append(f"{path}: duplicate box id {bid}")
        box_map[bid] = box

        text = box.get("text", "")
        if "gen~" in text or box.get("maxclass") == "gen~":
            errors.append(f"{path}: forbidden gen~ object found in {bid} ({text})")

        if "patcher" in box:
            errors.extend(validate_patcher(box["patcher"], f"{path}.{text or bid}"))

    for idx, item in enumerate(lines):
        pl = item.get("patchline", {})
        src = pl.get("source", [])
        dst = pl.get("destination", [])
        if len(src) < 2 or len(dst) < 2:
            errors.append(f"{path}: malformed patchline #{idx}")
            continue
        src_id, src_out = src[0], src[1]
        dst_id, dst_in = dst[0], dst[1]
        if src_id not in box_map:
            errors.append(f"{path}: patchline #{idx} unknown source {src_id}")
        else:
            nout = box_map[src_id].get("numoutlets", 0)
            if src_out >= nout:
                errors.append(f"{path}: patchline #{idx} {src_id} outlet {src_out} >= {nout}")
        if dst_id not in box_map:
            errors.append(f"{path}: patchline #{idx} unknown destination {dst_id}")
        else:
            nin = box_map[dst_id].get("numinlets", 0)
            if dst_in >= nin:
                errors.append(f"{path}: patchline #{idx} {dst_id} inlet {dst_in} >= {nin}")

    return errors


def main() -> int:
    if not AMXD_PATH.exists():
        print(f"ERROR: {AMXD_PATH} does not exist")
        return 1

    raw = AMXD_PATH.read_bytes()
    if len(raw) < 32:
        print("ERROR: file too small to be valid .amxd")
        return 1

    if raw[0:4] != b"ampf" or raw[8:12] != b"aaaa" or raw[12:16] != b"meta" or raw[24:28] != b"ptch":
        print("ERROR: invalid .amxd binary header")
        return 1

    json_len = struct.unpack("<I", raw[28:32])[0]
    json_bytes = raw[32:]
    if len(json_bytes) != json_len:
        print(f"ERROR: header ptch length {json_len} != actual {len(json_bytes)}")
        return 1

    data = json.loads(json_bytes.decode("utf-8"))
    patcher = data.get("patcher", {})
    errors = validate_patcher(patcher)

    # Check 16 parameters + 2x8 live.banks
    param_names: set[str] = set()
    banks: list[dict[str, Any]] = []
    for item in patcher.get("boxes", []):
        box = item.get("box", {})
        val = box.get("saved_attribute_attributes", {}).get("valueof", {})
        if "parameter_longname" in val:
            param_names.add(val["parameter_longname"])
        if box.get("text") == "live.banks":
            banks = box.get("saved_object_attributes", {}).get("banks", [])

    if not (AMXD_PATH.parent / "scratch_tools.wav").exists():
        errors.append("Missing dist/scratch_tools.wav alongside MasterDJFX.amxd")

    if len(param_names) != 14:
        errors.append(f"Expected 14 parameters, found {len(param_names)}: {sorted(param_names)}")
    elif "Scratch Sample" not in param_names or "Duck Amt" not in param_names or "Sample Volume" not in param_names:
        errors.append("Expected 'Scratch Sample', 'Duck Amt', and 'Sample Volume' parameters in root patch")
    if len(banks) != 2:
        errors.append(f"Expected 2 live.banks, found {len(banks)}")
    else:
        expected_counts = [8, 6]
        for idx, b in enumerate(banks):
            bparams = b.get("parameters", [])
            if len(bparams) != expected_counts[idx]:
                errors.append(f"Bank '{b.get('name')}' has {len(bparams)} params, expected {expected_counts[idx]}")
            missing = [p for p in bparams if p not in param_names]
            if missing:
                errors.append(f"Bank '{b.get('name')}' references unknown params: {missing}")

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"VALIDATION PASSED: {AMXD_PATH.name} ({len(raw)} bytes, 14 params, 2 Push banks (8+6), 0 gen~)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
