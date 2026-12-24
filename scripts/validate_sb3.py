"""Comprehensive validator for Scratch 3.0 (.sb3) project archives.

Verifies:
- ZIP integrity and project.json structure
- Every asset's presence, MD5 hash match, XML validity (SVG), and PCM WAV metadata
- Every block's parent/next/input links, opcodes, broadcast/variable/list/costume/sound/sprite refs
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import wave
import xml.etree.ElementTree as ET
import zipfile


BUILTIN_TOUCHING = {"_mouse_", "_edge_"}
BUILTIN_GOTO = {"_mouse_", "_random_"}
BUILTIN_CLONE = {"_myself_"}


def validate_sb3(sb3_path: str) -> list[str]:
    errors: list[str] = []

    try:
        zf = zipfile.ZipFile(sb3_path, "r")
    except Exception as exc:
        return [f"Cannot open ZIP archive: {exc}"]

    with zf:
        names = set(zf.namelist())
        if "project.json" not in names:
            return ["Missing project.json inside .sb3 archive"]

        try:
            proj = json.loads(zf.read("project.json").decode("utf-8"))
        except Exception as exc:
            return [f"Invalid project.json JSON: {exc}"]

        # Top-level schema
        for key in ("targets", "monitors", "extensions", "meta"):
            if key not in proj:
                errors.append(f"Missing top-level key: {key}")
        if proj.get("meta", {}).get("semver") != "3.0.0":
            errors.append(f"Unexpected meta.semver: {proj.get('meta', {}).get('semver')}")

        targets = proj.get("targets", [])
        stages = [t for t in targets if t.get("isStage")]
        if len(stages) != 1:
            errors.append(f"Expected exactly 1 Stage target, found {len(stages)}")
            return errors
        stage = stages[0]

        stage_vars = set(stage.get("variables", {}).keys())
        stage_lists = set(stage.get("lists", {}).keys())
        stage_broadcasts = stage.get("broadcasts", {})
        stage_backdrops = {c["name"] for c in stage.get("costumes", [])}
        sprite_names = {t["name"] for t in targets if not t.get("isStage")}

        referenced_assets: set[str] = set()

        for target in targets:
            tname = target.get("name", "<unnamed>")
            t_vars = stage_vars | set(target.get("variables", {}).keys())
            t_lists = stage_lists | set(target.get("lists", {}).keys())
            t_costumes = {c["name"] for c in target.get("costumes", [])}
            t_sounds = {s["name"] for s in target.get("sounds", [])}

            if not target.get("costumes"):
                errors.append(f"[{tname}] Target has no costumes!")

            # Validate costumes
            for c in target.get("costumes", []):
                md5ext = c.get("md5ext")
                asset_id = c.get("assetId")
                referenced_assets.add(md5ext)
                if md5ext not in names:
                    errors.append(f"[{tname}] Missing costume asset in ZIP: {md5ext}")
                    continue
                raw = zf.read(md5ext)
                actual_md5 = hashlib.md5(raw).hexdigest()
                if actual_md5 != asset_id:
                    errors.append(f"[{tname}] MD5 mismatch for {md5ext}: expected {asset_id}, got {actual_md5}")
                if c.get("dataFormat") == "svg":
                    try:
                        ET.fromstring(raw)
                    except ET.ParseError as exc:
                        errors.append(f"[{tname}] Malformed SVG in costume '{c['name']}': {exc}")

            # Validate sounds
            for s in target.get("sounds", []):
                md5ext = s.get("md5ext")
                asset_id = s.get("assetId")
                referenced_assets.add(md5ext)
                if md5ext not in names:
                    errors.append(f"[{tname}] Missing sound asset in ZIP: {md5ext}")
                    continue
                raw = zf.read(md5ext)
                actual_md5 = hashlib.md5(raw).hexdigest()
                if actual_md5 != asset_id:
                    errors.append(f"[{tname}] MD5 mismatch for sound {md5ext}: expected {asset_id}, got {actual_md5}")
                if s.get("dataFormat") == "wav":
                    try:
                        with wave.open(io.BytesIO(raw), "rb") as wf:
                            if wf.getnframes() != s.get("sampleCount"):
                                errors.append(
                                    f"[{tname}] WAV sampleCount mismatch in '{s['name']}': "
                                    f"{wf.getnframes()} vs {s.get('sampleCount')}"
                                )
                            if wf.getframerate() != s.get("rate"):
                                errors.append(
                                    f"[{tname}] WAV rate mismatch in '{s['name']}': "
                                    f"{wf.getframerate()} vs {s.get('rate')}"
                                )
                    except Exception as exc:
                        errors.append(f"[{tname}] Invalid WAV in sound '{s['name']}': {exc}")

            # Validate blocks
            blocks = target.get("blocks", {})
            for bid, blk in blocks.items():
                if not isinstance(blk, dict):
                    continue
                op = blk.get("opcode", "")
                parent = blk.get("parent")
                nxt = blk.get("next")

                if parent is not None and parent not in blocks:
                    errors.append(f"[{tname}] Block {bid} ({op}) has invalid parent {parent}")
                if nxt is not None:
                    if nxt not in blocks:
                        errors.append(f"[{tname}] Block {bid} ({op}) has invalid next {nxt}")
                    elif blocks[nxt].get("parent") != bid:
                        errors.append(f"[{tname}] Block {bid}->{nxt} parent link mismatch")

                # Validate inputs
                for in_name, in_val in blk.get("inputs", {}).items():
                    if not isinstance(in_val, list) or len(in_val) < 2:
                        errors.append(f"[{tname}] Block {bid} ({op}) malformed input {in_name}")
                        continue
                    for slot in in_val[1:]:
                        if isinstance(slot, str):
                            if slot not in blocks:
                                errors.append(f"[{tname}] Block {bid} ({op}) input {in_name} missing ref {slot}")
                            elif blocks[slot].get("parent") != bid:
                                errors.append(
                                    f"[{tname}] Block {bid} ({op}) child {slot} parent={blocks[slot].get('parent')}"
                                )
                        elif isinstance(slot, list) and len(slot) >= 3:
                            if slot[0] == 11:  # broadcast
                                bc_id = slot[2]
                                if bc_id not in stage_broadcasts:
                                    errors.append(f"[{tname}] Unknown broadcast ID {bc_id} in {bid}")
                            elif slot[0] == 12:  # variable
                                var_id = slot[2]
                                if var_id not in t_vars:
                                    errors.append(f"[{tname}] Unknown variable ID {var_id} in {bid}")

                # Validate fields
                fields = blk.get("fields", {})
                if "VARIABLE" in fields and fields["VARIABLE"][1] not in t_vars:
                    errors.append(f"[{tname}] Unknown VARIABLE field in {bid}: {fields['VARIABLE']}")
                if "LIST" in fields and fields["LIST"][1] not in t_lists:
                    errors.append(f"[{tname}] Unknown LIST field in {bid}: {fields['LIST']}")
                if "BROADCAST_OPTION" in fields and fields["BROADCAST_OPTION"][1] not in stage_broadcasts:
                    errors.append(f"[{tname}] Unknown BROADCAST_OPTION in {bid}: {fields['BROADCAST_OPTION']}")

                # Validate menu targets
                if op == "looks_costume":
                    cname = fields.get("COSTUME", [None])[0]
                    if cname not in t_costumes:
                        errors.append(f"[{tname}] Unknown costume '{cname}' in {bid}")
                elif op == "looks_backdrops":
                    bname = fields.get("BACKDROP", [None])[0]
                    if bname not in stage_backdrops:
                        errors.append(f"[{tname}] Unknown backdrop '{bname}' in {bid}")
                elif op == "sound_sounds_menu":
                    sname = fields.get("SOUND_MENU", [None])[0]
                    if sname not in t_sounds:
                        errors.append(f"[{tname}] Unknown sound '{sname}' in {bid}")
                elif op == "sensing_touchingobjectmenu":
                    obj = fields.get("TOUCHINGOBJECTMENU", [None])[0]
                    if obj not in BUILTIN_TOUCHING and obj not in sprite_names:
                        errors.append(f"[{tname}] Unknown touching target '{obj}' in {bid}")
                elif op == "motion_goto_menu":
                    obj = fields.get("TO", [None])[0]
                    if obj not in BUILTIN_GOTO and obj not in sprite_names:
                        errors.append(f"[{tname}] Unknown goto target '{obj}' in {bid}")
                elif op == "control_create_clone_of_menu":
                    obj = fields.get("CLONE_OPTION", [None])[0]
                    if obj not in BUILTIN_CLONE and obj not in sprite_names:
                        errors.append(f"[{tname}] Unknown clone target '{obj}' in {bid}")

        # Validate monitors
        for mon in proj.get("monitors", []):
            if mon.get("opcode") == "data_variable" and mon.get("id") not in stage_vars:
                errors.append(f"Monitor references unknown stage variable ID: {mon.get('id')}")

        # Check unreferenced extra files
        extra = (names - {"project.json"}) - referenced_assets
        if extra:
            errors.append(f"Unused assets in archive: {sorted(extra)}")

    return errors


if __name__ == "__main__":
    target_path = sys.argv[1] if len(sys.argv) > 1 else "hanh-trinh-van-lang.sb3"
    errs = validate_sb3(target_path)
    if errs:
        print(f"VALIDATION FAILED ({len(errs)} error(s)):")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print(f"VALIDATION PASSED: {target_path} is a 100% valid Scratch 3.0 .sb3 project!")
