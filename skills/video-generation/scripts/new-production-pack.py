#!/usr/bin/env python3
"""Create a model-agnostic studio production pack from the bundled template."""

from __future__ import annotations

import argparse
import json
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="Destination production-pack JSON.")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--duration", type=positive_float, required=True, help="Exact delivery duration in seconds.")
    parser.add_argument("--fps", type=positive_float, default=24.0)
    parser.add_argument("--width", type=positive_int, required=True)
    parser.add_argument("--height", type=positive_int, required=True)
    parser.add_argument("--language", default="zh-Hant")
    parser.add_argument("--platform", default="unspecified")
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output = Path(args.output).expanduser().resolve()
    if output.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; pass --overwrite to replace it: {output}")

    template = Path(__file__).resolve().parents[1] / "assets" / "production-pack-template.json"
    payload = json.loads(template.read_text(encoding="utf-8"))
    delivery = payload["project"]["delivery"]
    total_frames = round(args.duration * args.fps)
    if abs(total_frames / args.fps - args.duration) > 1e-6:
        raise SystemExit("Duration must resolve to an exact whole-frame budget at the selected FPS.")

    payload["project"]["project_id"] = args.project_id
    payload["project"]["title"] = args.title
    delivery.update(
        {
            "duration_s": args.duration,
            "fps": args.fps,
            "width": args.width,
            "height": args.height,
            "aspect_ratio": f"{args.width}:{args.height}",
            "language": args.language,
            "platform": args.platform,
        }
    )
    payload["shots"][0]["cut_frames"] = total_frames
    payload["shots"][0]["generate_frames"] = total_frames

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"production_pack": str(output), "total_frames": total_frames}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
