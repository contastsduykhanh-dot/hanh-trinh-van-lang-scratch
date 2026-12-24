"""Scratch 3.0 (.sb3) project builder utilities.

Provides a clean, schema-accurate API to construct Scratch 3.0 targets,
blocks, costumes (SVG), sounds (PCM WAV), monitors, variables, lists,
and package everything into a valid .sb3 archive.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import struct
import wave
import zipfile
from typing import Any


class ScratchIdGen:
    """Deterministic unique ID generator for Scratch 3.0 blocks/vars."""

    def __init__(self, prefix: str = "id") -> None:
        self._prefix = prefix
        self._counter = 0

    def next(self, hint: str = "b") -> str:
        self._counter += 1
        return f"{self._prefix}_{hint}_{self._counter:04d}"


def md5_hex(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def make_wav_pcm16(samples: list[float], sample_rate: int = 22050) -> tuple[bytes, int, int]:
    """Encode mono normalized float samples [-1.0, 1.0] into 16-bit PCM WAV."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        clamped = [max(-1.0, min(1.0, s)) for s in samples]
        pcm = struct.pack(f"<{len(clamped)}h", *(int(s * 32767) for s in clamped))
        wf.writeframes(pcm)
    return buf.getvalue(), len(samples), sample_rate


def synth_melody_wav(
    notes: list[tuple[float, float, float]],
    sample_rate: int = 22050,
    waveform: str = "plucked",
) -> tuple[bytes, int, int]:
    """Synthesize a gentle melody or SFX.

    notes: list of (freq_hz, duration_sec, volume). freq_hz <= 0 means silence.
    """
    samples: list[float] = []
    for freq, dur, vol in notes:
        n_samp = max(1, int(dur * sample_rate))
        for i in range(n_samp):
            t = i / sample_rate
            if freq <= 0:
                samples.append(0.0)
                continue
            # Smooth attack/decay envelope to avoid clicks
            attack = min(1.0, i / max(1, int(0.012 * sample_rate)))
            release = min(1.0, (n_samp - 1 - i) / max(1, int(0.03 * sample_rate)))
            if waveform == "plucked":
                # Dan tranh / bamboo marimba inspired harmonic decay
                decay = math.exp(-3.2 * t / max(dur, 0.05))
                val = (
                    0.65 * math.sin(2 * math.pi * freq * t)
                    + 0.25 * math.sin(2 * math.pi * 2 * freq * t) * math.exp(-5.0 * t)
                    + 0.10 * math.sin(2 * math.pi * 3 * freq * t) * math.exp(-8.0 * t)
                )
                env = attack * min(1.0, decay + 0.15) * release
            elif waveform == "drum":
                # Bronze drum / trong dong resonant low boom
                decay = math.exp(-4.5 * t / max(dur, 0.08))
                pitch_drop = freq * (1.0 + 0.25 * math.exp(-20.0 * t))
                val = (
                    0.75 * math.sin(2 * math.pi * pitch_drop * t)
                    + 0.25 * math.sin(2 * math.pi * 1.5 * freq * t) * math.exp(-7.0 * t)
                )
                env = attack * decay * release
            elif waveform == "bonk":
                decay = math.exp(-6.0 * t / max(dur, 0.05))
                val = math.sin(2 * math.pi * freq * (1.0 - 0.3 * (t / max(dur, 0.05))) * t)
                env = attack * decay * release
            else:
                # Soft flute / chime
                val = 0.8 * math.sin(2 * math.pi * freq * t) + 0.2 * math.sin(4 * math.pi * freq * t)
                env = attack * release
            samples.append(vol * env * val)
    return make_wav_pcm16(samples, sample_rate)


class TargetBuilder:
    """Builds a Scratch 3.0 Target (Stage or Sprite)."""

    def __init__(
        self,
        project: "ScratchProject",
        name: str,
        is_stage: bool = False,
        x: float = 0,
        y: float = 0,
        size: float = 100,
        direction: float = 90,
        visible: bool = True,
        draggable: bool = False,
        rotation_style: str = "all around",
        layer_order: int = 0,
    ) -> None:
        self.project = project
        self.name = name
        self.is_stage = is_stage
        self.x = x
        self.y = y
        self.size = size
        self.direction = direction
        self.visible = visible
        self.draggable = draggable
        self.rotation_style = rotation_style
        self.layer_order = layer_order

        self.variables: dict[str, list[Any]] = {}
        self.lists: dict[str, list[Any]] = {}
        self.broadcasts: dict[str, str] = {}
        self.blocks: dict[str, dict[str, Any]] = {}
        self.costumes: list[dict[str, Any]] = []
        self.sounds: list[dict[str, Any]] = []
        self._idgen = project.idgen
        self._var_lookup: dict[str, str] = {}
        self._list_lookup: dict[str, str] = {}

    def add_variable(self, name: str, initial_value: Any = 0) -> str:
        vid = self._idgen.next("var")
        self.variables[vid] = [name, initial_value]
        self._var_lookup[name] = vid
        return vid

    def add_list(self, name: str, initial_items: list[Any] | None = None) -> str:
        lid = self._idgen.next("list")
        self.lists[lid] = [name, list(initial_items or [])]
        self._list_lookup[name] = lid
        return lid

    def get_var_ref(self, name: str) -> tuple[str, str]:
        if name in self._var_lookup:
            return name, self._var_lookup[name]
        if name in self.project.stage._var_lookup:
            return name, self.project.stage._var_lookup[name]
        raise KeyError(f"Variable not found: {name}")

    def get_list_ref(self, name: str) -> tuple[str, str]:
        if name in self._list_lookup:
            return name, self._list_lookup[name]
        if name in self.project.stage._list_lookup:
            return name, self.project.stage._list_lookup[name]
        raise KeyError(f"List not found: {name}")

    def add_svg_costume(
        self,
        name: str,
        svg_str: str,
        rotation_center_x: float,
        rotation_center_y: float,
    ) -> dict[str, Any]:
        raw = svg_str.encode("utf-8")
        asset_id = md5_hex(raw)
        md5ext = f"{asset_id}.svg"
        self.project.assets[md5ext] = raw
        entry = {
            "name": name,
            "bitmapResolution": 1,
            "dataFormat": "svg",
            "assetId": asset_id,
            "md5ext": md5ext,
            "rotationCenterX": rotation_center_x,
            "rotationCenterY": rotation_center_y,
        }
        self.costumes.append(entry)
        return entry

    def add_wav_sound(
        self,
        name: str,
        wav_bytes: bytes,
        sample_count: int,
        rate: int = 22050,
    ) -> dict[str, Any]:
        asset_id = md5_hex(wav_bytes)
        md5ext = f"{asset_id}.wav"
        self.project.assets[md5ext] = wav_bytes
        entry = {
            "name": name,
            "assetId": asset_id,
            "dataFormat": "wav",
            "format": "",
            "rate": rate,
            "sampleCount": sample_count,
            "md5ext": md5ext,
        }
        self.sounds.append(entry)
        return entry

    # --- Low-level block construction helpers ---

    def _new_block(
        self,
        opcode: str,
        inputs: dict[str, Any] | None = None,
        fields: dict[str, Any] | None = None,
        shadow: bool = False,
        top_level: bool = False,
        x: int = 0,
        y: int = 0,
        mutation: dict[str, Any] | None = None,
    ) -> str:
        bid = self._idgen.next("blk")
        blk: dict[str, Any] = {
            "opcode": opcode,
            "next": None,
            "parent": None,
            "inputs": inputs or {},
            "fields": fields or {},
            "shadow": shadow,
            "topLevel": top_level,
        }
        if top_level:
            blk["x"] = x
            blk["y"] = y
        if mutation is not None:
            blk["mutation"] = mutation
        self.blocks[bid] = blk
        return bid

    def _attach_child(self, parent_id: str, child_id: str | None) -> None:
        if child_id and child_id in self.blocks:
            self.blocks[child_id]["parent"] = parent_id

    def chain(self, block_ids: list[str]) -> str | None:
        """Link a list of statement block IDs sequentially via next/parent."""
        valid = [b for b in block_ids if b]
        if not valid:
            return None
        for i in range(len(valid) - 1):
            curr, nxt = valid[i], valid[i + 1]
            self.blocks[curr]["next"] = nxt
            self.blocks[nxt]["parent"] = curr
        return valid[0]

    def script(self, hat_id: str, body: list[str], x: int = 40, y: int = 40) -> str:
        """Attach a statement sequence to a top-level hat block."""
        self.blocks[hat_id]["topLevel"] = True
        self.blocks[hat_id]["x"] = x
        self.blocks[hat_id]["y"] = y
        first = self.chain(body)
        if first:
            self.blocks[hat_id]["next"] = first
            self.blocks[first]["parent"] = hat_id
        return hat_id

    # --- Input encoding helpers ---

    def inp_num(self, val: Any, parent_id: str | None = None) -> list[Any]:
        return self._encode_value(val, shadow_type=4, default="0", parent_id=parent_id)

    def inp_str(self, val: Any, parent_id: str | None = None) -> list[Any]:
        return self._encode_value(val, shadow_type=10, default="", parent_id=parent_id)

    def inp_angle(self, val: Any, parent_id: str | None = None) -> list[Any]:
        return self._encode_value(val, shadow_type=8, default="90", parent_id=parent_id)

    def _encode_value(self, val: Any, shadow_type: int, default: str, parent_id: str | None) -> list[Any]:
        # Tuple ("var", var_name) -> variable reporter
        if isinstance(val, tuple) and len(val) == 2 and val[0] == "var":
            vname, vid = self.get_var_ref(val[1])
            return [3, [12, vname, vid], [shadow_type, default]]
        # Tuple ("blk", block_id) -> reporter block
        if isinstance(val, tuple) and len(val) == 2 and val[0] == "blk":
            bid = val[1]
            if parent_id:
                self._attach_child(parent_id, bid)
            return [3, bid, [shadow_type, default]]
        return [1, [shadow_type, str(val)]]

    def var(self, name: str) -> tuple[str, str]:
        # Validate immediately so typos fail at build time
        self.get_var_ref(name)
        return ("var", name)

    def blk(self, block_id: str) -> tuple[str, str]:
        return ("blk", block_id)

    def _make_menu(self, opcode: str, field_name: str, value: str) -> str:
        return self._new_block(opcode, fields={field_name: [value, None]}, shadow=True)

    # --- Hat blocks ---

    def hat_flag(self) -> str:
        return self._new_block("event_whenflagclicked")

    def hat_clicked(self) -> str:
        return self._new_block("event_whenthisspriteclicked")

    def hat_broadcast(self, msg_name: str) -> str:
        bid = self.project.ensure_broadcast(msg_name)
        return self._new_block("event_whenbroadcastreceived", fields={"BROADCAST_OPTION": [msg_name, bid]})

    def hat_clone(self) -> str:
        return self._new_block("control_start_as_clone")

    # --- Events ---

    def broadcast(self, msg_name: str, wait: bool = False) -> str:
        bid = self.project.ensure_broadcast(msg_name)
        op = "event_broadcastandwait" if wait else "event_broadcast"
        return self._new_block(op, inputs={"BROADCAST_INPUT": [1, [11, msg_name, bid]]})

    # --- Motion ---

    def goto_xy(self, x: Any, y: Any) -> str:
        bid = self._new_block("motion_gotoxy")
        self.blocks[bid]["inputs"] = {"X": self.inp_num(x, bid), "Y": self.inp_num(y, bid)}
        return bid

    def glide_xy(self, secs: Any, x: Any, y: Any) -> str:
        bid = self._new_block("motion_glidesecstoxy")
        self.blocks[bid]["inputs"] = {
            "SECS": self.inp_num(secs, bid),
            "X": self.inp_num(x, bid),
            "Y": self.inp_num(y, bid),
        }
        return bid

    def goto_target(self, target: str) -> str:
        menu = self._make_menu("motion_goto_menu", "TO", target)
        bid = self._new_block("motion_goto", inputs={"TO": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def change_x(self, dx: Any) -> str:
        bid = self._new_block("motion_changexby")
        self.blocks[bid]["inputs"] = {"DX": self.inp_num(dx, bid)}
        return bid

    def change_y(self, dy: Any) -> str:
        bid = self._new_block("motion_changeyby")
        self.blocks[bid]["inputs"] = {"DY": self.inp_num(dy, bid)}
        return bid

    def set_x(self, x: Any) -> str:
        bid = self._new_block("motion_setx")
        self.blocks[bid]["inputs"] = {"X": self.inp_num(x, bid)}
        return bid

    def set_y(self, y: Any) -> str:
        bid = self._new_block("motion_sety")
        self.blocks[bid]["inputs"] = {"Y": self.inp_num(y, bid)}
        return bid

    def point_dir(self, angle: Any) -> str:
        bid = self._new_block("motion_pointindirection")
        self.blocks[bid]["inputs"] = {"DIRECTION": self.inp_angle(angle, bid)}
        return bid

    def set_rotation_style(self, style: str = "left-right") -> str:
        return self._new_block("motion_setrotationstyle", fields={"STYLE": [style, None]})

    def x_pos(self) -> tuple[str, str]:
        return self.blk(self._new_block("motion_xposition"))

    def y_pos(self) -> tuple[str, str]:
        return self.blk(self._new_block("motion_yposition"))

    # --- Looks ---

    def show(self) -> str:
        return self._new_block("looks_show")

    def hide(self) -> str:
        return self._new_block("looks_hide")

    def switch_costume(self, costume: Any) -> str:
        if isinstance(costume, tuple):
            # Dynamic costume expression with shadow menu fallback
            fallback = self.costumes[0]["name"] if self.costumes else "costume1"
            menu = self._make_menu("looks_costume", "COSTUME", fallback)
            bid = self._new_block("looks_switchcostumeto")
            self._attach_child(bid, menu)
            if costume[0] == "var":
                vname, vid = self.get_var_ref(costume[1])
                self.blocks[bid]["inputs"] = {"COSTUME": [3, [12, vname, vid], menu]}
            else:
                self._attach_child(bid, costume[1])
                self.blocks[bid]["inputs"] = {"COSTUME": [3, costume[1], menu]}
            return bid
        menu = self._make_menu("looks_costume", "COSTUME", str(costume))
        bid = self._new_block("looks_switchcostumeto", inputs={"COSTUME": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def switch_backdrop(self, backdrop_name: str) -> str:
        menu = self._make_menu("looks_backdrops", "BACKDROP", backdrop_name)
        bid = self._new_block("looks_switchbackdropto", inputs={"BACKDROP": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def say_for(self, msg: Any, secs: Any) -> str:
        bid = self._new_block("looks_sayforsecs")
        self.blocks[bid]["inputs"] = {"MESSAGE": self.inp_str(msg, bid), "SECS": self.inp_num(secs, bid)}
        return bid

    def say(self, msg: Any = "") -> str:
        bid = self._new_block("looks_say")
        self.blocks[bid]["inputs"] = {"MESSAGE": self.inp_str(msg, bid)}
        return bid

    def set_size(self, size: Any) -> str:
        bid = self._new_block("looks_setsizeto")
        self.blocks[bid]["inputs"] = {"SIZE": self.inp_num(size, bid)}
        return bid

    def set_effect(self, effect: str, val: Any) -> str:
        bid = self._new_block("looks_seteffectto", fields={"EFFECT": [effect, None]})
        self.blocks[bid]["inputs"] = {"VALUE": self.inp_num(val, bid)}
        return bid

    def clear_effects(self) -> str:
        return self._new_block("looks_cleargraphiceffects")

    def goto_layer(self, layer: str = "front") -> str:
        return self._new_block("looks_gotofrontback", fields={"FRONT_BACK": [layer, None]})

    # --- Sound ---

    def play_sound(self, sound_name: str, until_done: bool = False) -> str:
        menu = self._make_menu("sound_sounds_menu", "SOUND_MENU", sound_name)
        op = "sound_playuntildone" if until_done else "sound_play"
        bid = self._new_block(op, inputs={"SOUND_MENU": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def stop_all_sounds(self) -> str:
        return self._new_block("sound_stopallsounds")

    # --- Control ---

    def wait(self, secs: Any) -> str:
        bid = self._new_block("control_wait")
        self.blocks[bid]["inputs"] = {"DURATION": self.inp_num(secs, bid)}
        return bid

    def forever(self, body: list[str]) -> str:
        bid = self._new_block("control_forever")
        first = self.chain(body)
        if first:
            self.blocks[bid]["inputs"]["SUBSTACK"] = [2, first]
            self._attach_child(bid, first)
        return bid

    def repeat(self, times: Any, body: list[str]) -> str:
        bid = self._new_block("control_repeat")
        self.blocks[bid]["inputs"]["TIMES"] = self.inp_num(times, bid)
        first = self.chain(body)
        if first:
            self.blocks[bid]["inputs"]["SUBSTACK"] = [2, first]
            self._attach_child(bid, first)
        return bid

    def repeat_until(self, cond_id: str, body: list[str]) -> str:
        bid = self._new_block("control_repeat_until")
        self.blocks[bid]["inputs"]["CONDITION"] = [2, cond_id]
        self._attach_child(bid, cond_id)
        first = self.chain(body)
        if first:
            self.blocks[bid]["inputs"]["SUBSTACK"] = [2, first]
            self._attach_child(bid, first)
        return bid

    def if_then(self, cond_id: str, body: list[str]) -> str:
        bid = self._new_block("control_if")
        self.blocks[bid]["inputs"]["CONDITION"] = [2, cond_id]
        self._attach_child(bid, cond_id)
        first = self.chain(body)
        if first:
            self.blocks[bid]["inputs"]["SUBSTACK"] = [2, first]
            self._attach_child(bid, first)
        return bid

    def if_else(self, cond_id: str, then_body: list[str], else_body: list[str]) -> str:
        bid = self._new_block("control_if_else")
        self.blocks[bid]["inputs"]["CONDITION"] = [2, cond_id]
        self._attach_child(bid, cond_id)
        first1 = self.chain(then_body)
        if first1:
            self.blocks[bid]["inputs"]["SUBSTACK"] = [2, first1]
            self._attach_child(bid, first1)
        first2 = self.chain(else_body)
        if first2:
            self.blocks[bid]["inputs"]["SUBSTACK2"] = [2, first2]
            self._attach_child(bid, first2)
        return bid

    def stop(self, option: str = "other scripts in sprite") -> str:
        has_next = "true" if option == "other scripts in sprite" else "false"
        return self._new_block(
            "control_stop",
            fields={"STOP_OPTION": [option, None]},
            mutation={"tagName": "mutation", "children": [], "hasnext": has_next},
        )

    def create_clone(self, target: str = "_myself_") -> str:
        menu = self._make_menu("control_create_clone_of_menu", "CLONE_OPTION", target)
        bid = self._new_block("control_create_clone_of", inputs={"CLONE_OPTION": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def delete_clone(self) -> str:
        return self._new_block("control_delete_this_clone")

    # --- Sensing ---

    def key_pressed(self, key: str) -> str:
        menu = self._make_menu("sensing_keyoptions", "KEY_OPTION", key)
        bid = self._new_block("sensing_keypressed", inputs={"KEY_OPTION": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def touching(self, target: str) -> str:
        menu = self._make_menu("sensing_touchingobjectmenu", "TOUCHINGOBJECTMENU", target)
        bid = self._new_block("sensing_touchingobject", inputs={"TOUCHINGOBJECTMENU": [1, menu]})
        self._attach_child(bid, menu)
        return bid

    def distance_to(self, target: str) -> tuple[str, str]:
        menu = self._make_menu("sensing_distancetomenu", "DISTANCETOMENU", target)
        bid = self._new_block("sensing_distanceto", inputs={"DISTANCETOMENU": [1, menu]})
        self._attach_child(bid, menu)
        return self.blk(bid)

    def mouse_down(self) -> str:
        return self._new_block("sensing_mousedown")

    def set_drag_mode(self, mode: str = "not draggable") -> str:
        return self._new_block("sensing_setdragmode", fields={"DRAG_MODE": [mode, None]})

    # --- Operators ---

    def eq(self, a: Any, b: Any) -> str:
        bid = self._new_block("operator_equals")
        self.blocks[bid]["inputs"] = {"OPERAND1": self.inp_str(a, bid), "OPERAND2": self.inp_str(b, bid)}
        return bid

    def lt(self, a: Any, b: Any) -> str:
        bid = self._new_block("operator_lt")
        self.blocks[bid]["inputs"] = {"OPERAND1": self.inp_str(a, bid), "OPERAND2": self.inp_str(b, bid)}
        return bid

    def gt(self, a: Any, b: Any) -> str:
        bid = self._new_block("operator_gt")
        self.blocks[bid]["inputs"] = {"OPERAND1": self.inp_str(a, bid), "OPERAND2": self.inp_str(b, bid)}
        return bid

    def op_and(self, c1: str, c2: str) -> str:
        bid = self._new_block("operator_and", inputs={"OPERAND1": [2, c1], "OPERAND2": [2, c2]})
        self._attach_child(bid, c1)
        self._attach_child(bid, c2)
        return bid

    def op_or(self, c1: str, c2: str) -> str:
        bid = self._new_block("operator_or", inputs={"OPERAND1": [2, c1], "OPERAND2": [2, c2]})
        self._attach_child(bid, c1)
        self._attach_child(bid, c2)
        return bid

    def op_not(self, c: str) -> str:
        bid = self._new_block("operator_not", inputs={"OPERAND": [2, c]})
        self._attach_child(bid, c)
        return bid

    def rand(self, low: Any, high: Any) -> tuple[str, str]:
        bid = self._new_block("operator_random")
        self.blocks[bid]["inputs"] = {"FROM": self.inp_num(low, bid), "TO": self.inp_num(high, bid)}
        return self.blk(bid)

    def join(self, s1: Any, s2: Any) -> tuple[str, str]:
        bid = self._new_block("operator_join")
        self.blocks[bid]["inputs"] = {"STRING1": self.inp_str(s1, bid), "STRING2": self.inp_str(s2, bid)}
        return self.blk(bid)

    def join_many(self, parts: list[Any]) -> tuple[str, str]:
        assert len(parts) >= 2
        acc = self.join(parts[0], parts[1])
        for p in parts[2:]:
            acc = self.join(acc, p)
        return acc

    def add(self, a: Any, b: Any) -> tuple[str, str]:
        bid = self._new_block("operator_add")
        self.blocks[bid]["inputs"] = {"NUM1": self.inp_num(a, bid), "NUM2": self.inp_num(b, bid)}
        return self.blk(bid)

    def sub(self, a: Any, b: Any) -> tuple[str, str]:
        bid = self._new_block("operator_subtract")
        self.blocks[bid]["inputs"] = {"NUM1": self.inp_num(a, bid), "NUM2": self.inp_num(b, bid)}
        return self.blk(bid)

    # --- Data (Variables & Lists) ---

    def set_var(self, name: str, val: Any) -> str:
        vname, vid = self.get_var_ref(name)
        bid = self._new_block("data_setvariableto", fields={"VARIABLE": [vname, vid]})
        self.blocks[bid]["inputs"] = {"VALUE": self.inp_str(val, bid)}
        return bid

    def change_var(self, name: str, delta: Any) -> str:
        vname, vid = self.get_var_ref(name)
        bid = self._new_block("data_changevariableby", fields={"VARIABLE": [vname, vid]})
        self.blocks[bid]["inputs"] = {"VALUE": self.inp_num(delta, bid)}
        return bid

    def show_var(self, name: str) -> str:
        vname, vid = self.get_var_ref(name)
        return self._new_block("data_showvariable", fields={"VARIABLE": [vname, vid]})

    def hide_var(self, name: str) -> str:
        vname, vid = self.get_var_ref(name)
        return self._new_block("data_hidevariable", fields={"VARIABLE": [vname, vid]})

    def item_of_list(self, list_name: str, index: Any) -> tuple[str, str]:
        lname, lid = self.get_list_ref(list_name)
        bid = self._new_block("data_itemoflist", fields={"LIST": [lname, lid]})
        self.blocks[bid]["inputs"] = {"INDEX": self.inp_num(index, bid)}
        return self.blk(bid)

    def to_dict(self) -> dict[str, Any]:
        base: dict[str, Any] = {
            "isStage": self.is_stage,
            "name": self.name,
            "variables": self.variables,
            "lists": self.lists,
            "broadcasts": self.broadcasts,
            "blocks": self.blocks,
            "comments": {},
            "currentCostume": 0,
            "costumes": self.costumes,
            "sounds": self.sounds,
            "volume": 100,
            "layerOrder": self.layer_order,
        }
        if self.is_stage:
            base.update(
                {
                    "tempo": 60,
                    "videoTransparency": 50,
                    "videoState": "on",
                    "textToSpeechLanguage": None,
                }
            )
        else:
            base.update(
                {
                    "visible": self.visible,
                    "x": self.x,
                    "y": self.y,
                    "size": self.size,
                    "direction": self.direction,
                    "draggable": self.draggable,
                    "rotationStyle": self.rotation_style,
                }
            )
        return base


class ScratchProject:
    """Top-level Scratch 3.0 project container."""

    def __init__(self) -> None:
        self.idgen = ScratchIdGen("vl")
        self.assets: dict[str, bytes] = {}
        self.stage = TargetBuilder(self, "Stage", is_stage=True, layer_order=0)
        self.sprites: list[TargetBuilder] = []
        self.monitors: list[dict[str, Any]] = []
        self._broadcast_lookup: dict[str, str] = {}

    def ensure_broadcast(self, name: str) -> str:
        if name not in self._broadcast_lookup:
            bid = self.idgen.next("bc")
            self._broadcast_lookup[name] = bid
            self.stage.broadcasts[bid] = name
        return self._broadcast_lookup[name]

    def add_sprite(self, name: str, **kwargs: Any) -> TargetBuilder:
        layer = len(self.sprites) + 1
        sp = TargetBuilder(self, name=name, is_stage=False, layer_order=layer, **kwargs)
        self.sprites.append(sp)
        return sp

    def add_var_monitor(
        self,
        var_name: str,
        x: int,
        y: int,
        visible: bool = False,
        mode: str = "default",
    ) -> None:
        vname, vid = self.stage.get_var_ref(var_name)
        self.monitors.append(
            {
                "id": vid,
                "mode": mode,
                "opcode": "data_variable",
                "params": {"VARIABLE": vname},
                "spriteName": None,
                "value": self.stage.variables[vid][1],
                "width": 0,
                "height": 0,
                "x": x,
                "y": y,
                "visible": visible,
                "sliderMin": 0,
                "sliderMax": 100,
                "isDiscrete": True,
            }
        )

    def build_project_json(self) -> dict[str, Any]:
        return {
            "targets": [self.stage.to_dict()] + [s.to_dict() for s in self.sprites],
            "monitors": self.monitors,
            "extensions": [],
            "meta": {
                "semver": "3.0.0",
                "vm": "0.2.0",
                "agent": "HanhTrinhVanLang-Builder/1.0",
            },
        }

    def save_sb3(self, output_path: str) -> dict[str, Any]:
        proj_dict = self.build_project_json()
        proj_bytes = json.dumps(proj_dict, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("project.json", proj_bytes)
            for md5ext, data in sorted(self.assets.items()):
                zf.writestr(md5ext, data)
        return proj_dict
