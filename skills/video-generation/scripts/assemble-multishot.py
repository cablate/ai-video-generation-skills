#!/usr/bin/env python3
"""Normalize and concatenate approved video shots into one deterministic master."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be greater than zero")
    return parsed


def positive_float(value: str) -> float:
    parsed = float(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be greater than zero")
    return parsed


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


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", action="append", required=True, help="Approved shot; repeat in edit order.")
    result.add_argument("--output", required=True, help="Destination MP4 master.")
    result.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg executable or command name.")
    result.add_argument("--width", type=positive_int, required=True)
    result.add_argument("--height", type=positive_int, required=True)
    result.add_argument("--fps", type=positive_float, default=24.0)
    result.add_argument(
        "--shot-frames",
        action="append",
        type=positive_int,
        help="Optional per-shot frame budget after FPS normalization; repeat once per input.",
    )
    result.add_argument("--frames", type=positive_int, help="Optional exact final frame cap.")
    result.add_argument("--audio", help="Optional approved audio master. Generated shot audio is never inherited.")
    result.add_argument("--audio-delay-ms", type=int, default=0)
    result.add_argument("--crf", type=int, default=18)
    result.add_argument("--preset", default="medium")
    result.add_argument("--manifest", help="Assembly manifest path; defaults beside the output.")
    result.add_argument("--overwrite", action="store_true")
    result.add_argument("--dry-run", action="store_true", help="Print the planned command without writing files.")
    return result


def main() -> int:
    args = parser().parse_args()
    if len(args.input) < 2:
        raise SystemExit("At least two --input shots are required.")
    if args.shot_frames and len(args.shot_frames) != len(args.input):
        raise SystemExit("Repeat --shot-frames exactly once per --input, or omit it entirely.")
    if not 0 <= args.crf <= 51:
        raise SystemExit("--crf must be between 0 and 51.")
    if args.audio_delay_ms < 0:
        raise SystemExit("--audio-delay-ms cannot be negative.")

    inputs = [Path(value).expanduser().resolve() for value in args.input]
    for path in inputs:
        if not path.is_file():
            raise SystemExit(f"Input does not exist: {path}")
    output = Path(args.output).expanduser().resolve()
    if output.suffix.lower() != ".mp4":
        raise SystemExit("--output must use the .mp4 extension.")
    if output in inputs:
        raise SystemExit("Output must not overwrite an input shot.")
    if output.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; pass --overwrite to replace it: {output}")

    audio = Path(args.audio).expanduser().resolve() if args.audio else None
    if audio and not audio.is_file():
        raise SystemExit(f"Approved audio does not exist: {audio}")
    manifest = (
        Path(args.manifest).expanduser().resolve()
        if args.manifest
        else output.with_suffix(output.suffix + ".assembly.json")
    )
    if manifest.exists() and not args.overwrite and not args.dry_run:
        raise SystemExit(f"Manifest exists; pass --overwrite to replace it: {manifest}")

    ffmpeg = resolve_executable(args.ffmpeg)
    command = [ffmpeg, "-y" if args.overwrite else "-n"]
    for path in inputs:
        command.extend(["-i", str(path)])
    if audio:
        command.extend(["-i", str(audio)])

    fps_text = f"{args.fps:.12g}"
    filter_parts: list[str] = []
    video_labels: list[str] = []
    for index in range(len(inputs)):
        chain = (
            f"[{index}:v:0]scale={args.width}:{args.height}:force_original_aspect_ratio=increase,"
            f"crop={args.width}:{args.height},fps={fps_text},setsar=1,format=yuv420p"
        )
        if args.shot_frames:
            chain += f",trim=start_frame=0:end_frame={args.shot_frames[index]}"
        chain += f",setpts=PTS-STARTPTS[v{index}]"
        filter_parts.append(chain)
        video_labels.append(f"[v{index}]")
    filter_parts.append("".join(video_labels) + f"concat=n={len(inputs)}:v=1:a=0[vcat]")
    if args.frames:
        filter_parts.append(f"[vcat]trim=start_frame=0:end_frame={args.frames},setpts=PTS-STARTPTS[vout]")
    else:
        filter_parts.append("[vcat]null[vout]")

    if audio:
        audio_index = len(inputs)
        audio_chain = (
            f"[{audio_index}:a:0]aresample=48000,"
            "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
        )
        if args.audio_delay_ms:
            audio_chain += f",adelay=delays={args.audio_delay_ms}:all=1"
        audio_chain += ",apad"
        if args.frames:
            duration = args.frames / args.fps
            audio_chain += f",atrim=start=0:end={duration:.12f}"
        audio_chain += ",asetpts=PTS-STARTPTS[aout]"
        filter_parts.append(audio_chain)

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
        ]
    )
    if args.frames:
        command.extend(["-frames:v", str(args.frames)])
    if audio:
        command.extend(["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest"])
    command.extend(["-movflags", "+faststart", str(output)])

    plan = {
        "inputs": [str(path) for path in inputs],
        "output": str(output),
        "width": args.width,
        "height": args.height,
        "fps": args.fps,
        "shot_frames": args.shot_frames,
        "final_frames": args.frames,
        "approved_audio": str(audio) if audio else None,
        "generated_shot_audio_inherited": False,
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
        raise SystemExit("FFmpeg returned success but no non-empty output was created.")

    version = subprocess.run([ffmpeg, "-version"], text=True, capture_output=True, check=False)
    result = {
        "schema_version": "1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        **plan,
        "input_sha256": {str(path): file_hash(path) for path in inputs},
        "approved_audio_sha256": file_hash(audio) if audio else None,
        "output_bytes": output.stat().st_size,
        "output_sha256": file_hash(output),
        "ffmpeg_version": version.stdout.splitlines()[0] if version.stdout else None,
        "validation_required": True,
        "validation_instruction": "Run validate-video.py and review every shot, seam, and the full delivery.",
    }
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "manifest": str(manifest)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)
