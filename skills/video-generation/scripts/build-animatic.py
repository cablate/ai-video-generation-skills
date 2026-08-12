#!/usr/bin/env python3
"""Build an exact-frame animatic from approved storyboard panels in a production pack."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def resolve_executable(value: str) -> str:
    candidate = Path(value).expanduser()
    if candidate.is_file():
        return str(candidate.resolve())
    resolved = shutil.which(value)
    if resolved:
        return resolved
    raise FileNotFoundError(f"Executable not found: {value}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", required=True, help="Validated production-pack JSON.")
    parser.add_argument("--output", required=True, help="Destination MP4 animatic.")
    parser.add_argument("--audio", help="Optional scratch or approved audio master.")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg executable or command name.")
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--preset", default="medium")
    parser.add_argument("--manifest", help="Manifest path; defaults beside the output.")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not 0 <= args.crf <= 51:
        raise SystemExit("--crf must be between 0 and 51")

    pack_path = Path(args.pack).expanduser().resolve()
    try:
        pack = json.loads(pack_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read production pack: {exc}") from exc

    delivery = pack.get("project", {}).get("delivery", {})
    try:
        width = int(delivery["width"])
        height = int(delivery["height"])
        fps = float(delivery["fps"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SystemExit("Pack delivery requires numeric width, height, and fps") from exc
    if min(width, height, fps) <= 0:
        raise SystemExit("Pack delivery width, height, and fps must be positive")

    shots = pack.get("shots")
    order = pack.get("edit_plan", {}).get("shot_order")
    if not isinstance(shots, list) or not isinstance(order, list) or not order:
        raise SystemExit("Pack requires non-empty shots and edit_plan.shot_order")
    shot_map = {shot.get("shot_id"): shot for shot in shots if isinstance(shot, dict)}
    if len(order) != len(shot_map) or set(order) != set(shot_map):
        raise SystemExit("edit_plan.shot_order must list every shot exactly once")

    panels: list[Path] = []
    frame_budgets: list[int] = []
    for shot_id in order:
        shot = shot_map[shot_id]
        first = shot.get("keyframes", {}).get("first", {})
        if first.get("status") != "approved":
            raise SystemExit(f"Shot {shot_id} first keyframe is not approved")
        value = first.get("path")
        if not isinstance(value, str) or not value.strip():
            raise SystemExit(f"Shot {shot_id} first keyframe path is missing")
        panel = Path(value).expanduser()
        if not panel.is_absolute():
            panel = pack_path.parent / panel
        panel = panel.resolve()
        if not panel.is_file():
            raise SystemExit(f"Shot {shot_id} keyframe does not exist: {panel}")
        cut_frames = shot.get("cut_frames")
        if not isinstance(cut_frames, int) or isinstance(cut_frames, bool) or cut_frames <= 0:
            raise SystemExit(f"Shot {shot_id} cut_frames must be a positive integer")
        panels.append(panel)
        frame_budgets.append(cut_frames)

    total_frames = sum(frame_budgets)
    output = Path(args.output).expanduser().resolve()
    if output.suffix.lower() != ".mp4":
        raise SystemExit("--output must use the .mp4 extension")
    if output.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; pass --overwrite to replace it: {output}")
    manifest = Path(args.manifest).expanduser().resolve() if args.manifest else output.with_suffix(".mp4.animatic.json")
    if manifest.exists() and not args.overwrite and not args.dry_run:
        raise SystemExit(f"Manifest exists; pass --overwrite to replace it: {manifest}")
    audio = Path(args.audio).expanduser().resolve() if args.audio else None
    if audio and not audio.is_file():
        raise SystemExit(f"Audio does not exist: {audio}")

    ffmpeg = resolve_executable(args.ffmpeg)
    fps_text = f"{fps:.12g}"
    command = [ffmpeg, "-y" if args.overwrite else "-n"]
    for panel in panels:
        command.extend(["-loop", "1", "-framerate", fps_text, "-i", str(panel)])
    if audio:
        command.extend(["-i", str(audio)])

    filter_parts: list[str] = []
    labels: list[str] = []
    for index, frames in enumerate(frame_budgets):
        filter_parts.append(
            f"[{index}:v:0]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},fps={fps_text},setsar=1,format=yuv420p,"
            f"trim=start_frame=0:end_frame={frames},setpts=PTS-STARTPTS[v{index}]"
        )
        labels.append(f"[v{index}]")
    filter_parts.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[vout]")
    if audio:
        duration = total_frames / fps
        audio_index = len(panels)
        filter_parts.append(
            f"[{audio_index}:a:0]aresample=48000,"
            "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"apad,atrim=start=0:end={duration:.12f},asetpts=PTS-STARTPTS[aout]"
        )

    command.extend(["-filter_complex", ";".join(filter_parts), "-map", "[vout]"])
    if audio:
        command.extend(["-map", "[aout]"])
    command.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            args.preset,
            "-crf",
            str(args.crf),
            "-pix_fmt",
            "yuv420p",
            "-r",
            fps_text,
            "-fps_mode",
            "cfr",
            "-frames:v",
            str(total_frames),
        ]
    )
    if audio:
        command.extend(["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"])
    command.extend(["-movflags", "+faststart", str(output)])

    plan = {
        "pack": str(pack_path),
        "output": str(output),
        "width": width,
        "height": height,
        "fps": fps,
        "total_frames": total_frames,
        "shots": [
            {"shot_id": shot_id, "panel": str(panel), "cut_frames": frames}
            for shot_id, panel, frames in zip(order, panels, frame_budgets)
        ],
        "audio": str(audio) if audio else None,
        "command": command,
    }
    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    if completed.returncode:
        tail = "\n".join(completed.stderr.splitlines()[-80:])
        raise SystemExit(f"FFmpeg failed with exit code {completed.returncode}:\n{tail}")
    if not output.is_file() or output.stat().st_size == 0:
        raise SystemExit("FFmpeg returned success but no non-empty animatic was created")

    result = {
        "schema_version": "1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        **plan,
        "pack_sha256": file_hash(pack_path),
        "panel_sha256": {str(path): file_hash(path) for path in panels},
        "audio_sha256": file_hash(audio) if audio else None,
        "output_bytes": output.stat().st_size,
        "output_sha256": file_hash(output),
        "approval_instruction": "Review normal-speed playback with and without sound before setting approvals.animatic to approved.",
    }
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"animatic": str(output), "manifest": str(manifest)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)
