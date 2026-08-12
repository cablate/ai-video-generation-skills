#!/usr/bin/env python3
"""Validate studio production-pack structure, timing, continuity, and approval gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


APPROVAL_VALUES = {"pending", "approved", "rejected", "not_required"}
SHOT_STATUS = {"planned", "keyframe_ready", "render_ready", "rendered", "approved", "rejected"}
KEYFRAME_EXEMPTIONS = {"t2v_feasibility_probe", "faceless_plate_or_insert"}
HIGH_CONTROL_RISKS = {
    "multiple_identities",
    "face_closeup",
    "hand_object_contact",
    "object_ownership_change",
    "precise_mechanics",
    "long_continuity",
    "dialogue_lipsync",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", help="Production-pack JSON path.")
    parser.add_argument("--strict", action="store_true", help="Return non-zero when warnings exist.")
    return parser.parse_args()


def present_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def require_object(payload: dict[str, Any], key: str, errors: list[str]) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        errors.append(f"{key} must be an object")
        return {}
    return value


def require_list(payload: dict[str, Any], key: str, errors: list[str]) -> list[Any]:
    value = payload.get(key)
    if not isinstance(value, list):
        errors.append(f"{key} must be a list")
        return []
    return value


def unique_ids(rows: list[Any], field: str, label: str, errors: list[str]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"{label}[{index}] must be an object")
            continue
        value = row.get(field)
        if not present_text(value):
            errors.append(f"{label}[{index}].{field} must be non-empty")
            continue
        if value in result:
            errors.append(f"duplicate {field}: {value}")
            continue
        result[value] = row
    return result


def main() -> int:
    args = parse_args()
    path = Path(args.pack).expanduser().resolve()
    try:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 2
    if not isinstance(payload, dict):
        print(json.dumps({"valid": False, "errors": ["root must be an object"]}, ensure_ascii=False, indent=2))
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    if payload.get("schema_version") != "1.0":
        errors.append("schema_version must equal 1.0")

    project = require_object(payload, "project", errors)
    delivery = require_object(project, "delivery", errors)
    duration = delivery.get("duration_s")
    fps = delivery.get("fps")
    width = delivery.get("width")
    height = delivery.get("height")
    for field, value in (("duration_s", duration), ("fps", fps), ("width", width), ("height", height)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            errors.append(f"project.delivery.{field} must be a positive number")
    target_frames: int | None = None
    if isinstance(duration, (int, float)) and isinstance(fps, (int, float)) and duration > 0 and fps > 0:
        target_frames = round(duration * fps)
        if abs(target_frames / fps - duration) > 1e-6:
            errors.append("project duration does not resolve to a whole-frame budget at the selected FPS")

    script = require_object(payload, "script_contract", errors)
    for field in ("audience", "objective", "premise", "final_takeaway"):
        if not present_text(script.get(field)):
            errors.append(f"script_contract.{field} must be non-empty")

    assets = require_list(payload, "assets", errors)
    beats = require_list(payload, "beats", errors)
    shots = require_list(payload, "shots", errors)
    asset_map = unique_ids(assets, "asset_id", "assets", errors)
    beat_map = unique_ids(beats, "beat_id", "beats", errors)
    shot_map = unique_ids(shots, "shot_id", "shots", errors)

    for beat_id, beat in beat_map.items():
        for field in ("purpose", "opening_state", "change", "closing_state"):
            if not present_text(beat.get(field)):
                errors.append(f"beat {beat_id}: {field} must be non-empty")

    total_cut_frames = 0
    previous_chain_out: str | None = None
    previous_shot_id: str | None = None
    for shot_id, shot in shot_map.items():
        beat_id = shot.get("beat_id")
        if beat_id not in beat_map:
            errors.append(f"shot {shot_id}: unknown beat_id {beat_id!r}")
        for field in ("story_function", "opening_state"):
            if not present_text(shot.get(field)):
                errors.append(f"shot {shot_id}: {field} must be non-empty")

        cut_frames = shot.get("cut_frames")
        generate_frames = shot.get("generate_frames")
        if not isinstance(cut_frames, int) or isinstance(cut_frames, bool) or cut_frames <= 0:
            errors.append(f"shot {shot_id}: cut_frames must be a positive integer")
        else:
            total_cut_frames += cut_frames
        if not isinstance(generate_frames, int) or isinstance(generate_frames, bool) or generate_frames <= 0:
            errors.append(f"shot {shot_id}: generate_frames must be a positive integer")
        elif isinstance(cut_frames, int) and generate_frames < cut_frames:
            errors.append(f"shot {shot_id}: generate_frames cannot be less than cut_frames")

        blocking = shot.get("blocking")
        if not isinstance(blocking, dict):
            errors.append(f"shot {shot_id}: blocking must be an object")
        else:
            for field in ("start", "motion", "end"):
                if not present_text(blocking.get(field)):
                    errors.append(f"shot {shot_id}: blocking.{field} must be non-empty")

        camera = shot.get("camera")
        if not isinstance(camera, dict):
            errors.append(f"shot {shot_id}: camera must be an object")
        else:
            behavior = camera.get("dominant_behavior")
            if not present_text(behavior):
                errors.append(f"shot {shot_id}: camera.dominant_behavior must name one behavior or locked")
            if camera.get("locked") is True and behavior != "locked":
                errors.append(f"shot {shot_id}: locked camera must use dominant_behavior 'locked'")
            if camera.get("locked") is False and behavior == "locked":
                errors.append(f"shot {shot_id}: unlocked camera cannot use dominant_behavior 'locked'")
            if not present_text(camera.get("motivation")):
                warnings.append(f"shot {shot_id}: camera motivation is missing")

        continuity = shot.get("continuity")
        if not isinstance(continuity, dict):
            errors.append(f"shot {shot_id}: continuity must be an object")
            continuity = {}
        chain_in = continuity.get("chain_in")
        chain_out = continuity.get("chain_out")
        if not present_text(chain_in) or not present_text(chain_out):
            errors.append(f"shot {shot_id}: continuity chain_in and chain_out must be non-empty")
        if (
            previous_chain_out is not None
            and chain_in != previous_chain_out
            and continuity.get("intentional_discontinuity") is not True
        ):
            errors.append(
                f"shot {shot_id}: chain_in {chain_in!r} does not match {previous_shot_id} chain_out {previous_chain_out!r}"
            )
        previous_chain_out = chain_out if present_text(chain_out) else None
        previous_shot_id = shot_id
        asset_refs = continuity.get("asset_refs")
        if not isinstance(asset_refs, list):
            errors.append(f"shot {shot_id}: continuity.asset_refs must be a list")
        else:
            for asset_ref in asset_refs:
                if asset_ref not in asset_map:
                    errors.append(f"shot {shot_id}: unknown asset reference {asset_ref!r}")
        risk_flags = continuity.get("risk_flags")
        if not isinstance(risk_flags, list) or any(not present_text(flag) for flag in risk_flags):
            errors.append(f"shot {shot_id}: continuity.risk_flags must be a list of non-empty strings")
            risk_flags = []

        gates = shot.get("acceptance_gates")
        if not isinstance(gates, list) or not gates or any(not present_text(gate) for gate in gates):
            errors.append(f"shot {shot_id}: acceptance_gates must contain non-empty strings")

        status = shot.get("status")
        if status not in SHOT_STATUS:
            errors.append(f"shot {shot_id}: unsupported status {status!r}")
        keyframes = shot.get("keyframes")
        if not isinstance(keyframes, dict):
            errors.append(f"shot {shot_id}: keyframes must be an object")
            keyframes = {}
        first = keyframes.get("first")
        first_status = first.get("status") if isinstance(first, dict) else None
        exemption = keyframes.get("keyframe_exemption")
        if exemption is not None and exemption not in KEYFRAME_EXEMPTIONS:
            errors.append(f"shot {shot_id}: unsupported keyframe_exemption {exemption!r}")
        needs_approved_keyframe = status in {"render_ready", "rendered", "approved"}
        if needs_approved_keyframe and first_status != "approved" and exemption not in KEYFRAME_EXEMPTIONS:
            errors.append(f"shot {shot_id}: {status} requires an approved first keyframe or explicit exemption")
        if set(risk_flags) & HIGH_CONTROL_RISKS and status == "render_ready" and first_status != "approved":
            errors.append(f"shot {shot_id}: high-control risk cannot be render_ready without an approved first keyframe")

    if target_frames is not None and total_cut_frames != target_frames:
        errors.append(f"sum of shot cut_frames is {total_cut_frames}; delivery requires {target_frames}")

    edit_plan = require_object(payload, "edit_plan", errors)
    shot_order = edit_plan.get("shot_order")
    if not isinstance(shot_order, list):
        errors.append("edit_plan.shot_order must be a list")
    elif shot_order != list(shot_map):
        errors.append("edit_plan.shot_order must list every shot exactly once in the same production order")
    if edit_plan.get("graphics_and_text_in_post") is not True:
        warnings.append("exact graphics/text are not explicitly routed to deterministic post")
    if edit_plan.get("approved_audio_replaces_clip_audio") is not True:
        warnings.append("generated clip audio may be inherited accidentally")

    approvals = require_object(payload, "approvals", errors)
    for field in ("brief", "script", "canon", "storyboard", "animatic", "renders", "cut", "delivery"):
        value = approvals.get(field)
        if value not in APPROVAL_VALUES:
            errors.append(f"approvals.{field} must be one of {sorted(APPROVAL_VALUES)}")
    if any(shot.get("status") == "render_ready" for shot in shot_map.values()) and approvals.get("animatic") != "approved":
        errors.append("render_ready shots require approvals.animatic='approved'")
    if approvals.get("delivery") == "approved":
        if any(approvals.get(field) != "approved" for field in ("brief", "script", "canon", "storyboard", "animatic", "renders", "cut")):
            errors.append("delivery approval requires every upstream approval to be approved")
        if any(shot.get("status") != "approved" for shot in shot_map.values()):
            errors.append("delivery approval requires every shot status to be approved")

    result = {
        "valid": not errors and (not args.strict or not warnings),
        "pack": str(path),
        "project_id": project.get("project_id"),
        "shot_count": len(shot_map),
        "beat_count": len(beat_map),
        "asset_count": len(asset_map),
        "target_frames": target_frames,
        "cut_frames": total_cut_frames,
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        return 1
    if args.strict and warnings:
        return 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
        raise SystemExit(130)
