"""Convert Qwen3 ForcedAligner JSON into safe-area ASS subtitles with QA."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Approved,{font},{font_size},&H00FFFFFF,&H0044D7FF,&H00140A33,&H78000000,-1,0,0,0,100,100,1,0,1,{outline},1,{alignment},{margin_horizontal},{margin_horizontal},{margin_vertical},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass_time(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    hours, remainder = divmod(centiseconds, 360000)
    minutes, remainder = divmod(remainder, 6000)
    secs, centis = divmod(remainder, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def escape_ass(text: str) -> str:
    return text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("alignment", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--size", default="1080x1920")
    parser.add_argument("--chars-per-line", type=int, default=8)
    parser.add_argument("--offset-seconds", type=float, default=0.0)
    parser.add_argument("--font", default="Microsoft JhengHei")
    parser.add_argument("--font-size", type=int, default=72)
    parser.add_argument("--outline", type=int, default=4)
    parser.add_argument("--margin-horizontal", type=int, default=72)
    parser.add_argument("--placement", choices=("bottom", "top"), default="bottom")
    parser.add_argument("--margin-top", type=int, default=180)
    parser.add_argument("--margin-bottom", type=int, default=300)
    parser.add_argument("--video-duration", type=float)
    parser.add_argument("--qa-json", type=Path)
    args = parser.parse_args()

    if args.chars_per_line < 1:
        raise ValueError("--chars-per-line must be at least 1")
    width, height = (int(value) for value in args.size.lower().split("x", 1))
    if width < 1 or height < 1:
        raise ValueError("Subtitle canvas dimensions must be positive")
    if args.margin_horizontal < 0 or args.margin_top < 0 or args.margin_bottom < 0:
        raise ValueError("Subtitle margins must be non-negative")

    style_alignment = 8 if args.placement == "top" else 2
    vertical_margin = (
        args.margin_top if args.placement == "top" else args.margin_bottom
    )

    data = json.loads(args.alignment.read_text(encoding="utf-8"))
    original_items = list(data["timestamps"])
    durations = [
        max(0.0, float(item["end_time"]) - float(item["start_time"]))
        for item in original_items
    ]
    span_start = min(
        (float(item["start_time"]) for item in original_items), default=0.0
    )
    span_end = max(
        (float(item["end_time"]) for item in original_items), default=0.0
    )
    span = max(0.0, span_end - span_start)
    zero_fraction = sum(duration <= 0.001 for duration in durations) / max(
        1, len(durations)
    )
    largest_fraction = max(durations, default=0.0) / max(span, 0.001)
    pathological = zero_fraction > 0.2 or largest_fraction > 0.45
    mode = "forced_alignment"
    items = original_items
    if pathological and items and span > 0:
        mode = "uniform_fallback"
        step = span / len(items)
        items = [
            {
                "text": item["text"],
                "start_time": span_start + index * step,
                "end_time": span_start + (index + 1) * step,
            }
            for index, item in enumerate(items)
        ]

    events: list[str] = []
    event_ranges: list[tuple[float, float]] = []
    for start_index in range(0, len(items), args.chars_per_line):
        group = items[start_index : start_index + args.chars_per_line]
        if not group:
            continue
        parts = []
        for item in group:
            duration_cs = max(
                1,
                round(
                    (float(item["end_time"]) - float(item["start_time"])) * 100
                ),
            )
            parts.append(f"{{\\k{duration_cs}}}{escape_ass(str(item['text']))}")
        start = max(0.0, float(group[0]["start_time"]) + args.offset_seconds)
        end = max(start + 0.01, float(group[-1]["end_time"]) + args.offset_seconds)
        event_ranges.append((start, end))
        events.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Approved,,0,0,0,,"
            f"{{\\fad(80,100)}}{''.join(parts)}"
        )

    header = HEADER.format(
        width=width,
        height=height,
        font=args.font,
        font_size=args.font_size,
        outline=args.outline,
        alignment=style_alignment,
        margin_horizontal=args.margin_horizontal,
        margin_vertical=vertical_margin,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")

    first_event = min((item[0] for item in event_ranges), default=None)
    last_event = max((item[1] for item in event_ranges), default=None)
    fits_video = (
        args.video_duration is None
        or last_event is None
        or last_event <= args.video_duration + 0.001
    )
    qa = {
        "alignment_mode": mode,
        "pathological_forced_alignment": pathological,
        "zero_duration_fraction": round(zero_fraction, 6),
        "largest_token_duration_fraction": round(largest_fraction, 6),
        "aligned_span_seconds": round(span, 3),
        "offset_seconds": round(args.offset_seconds, 3),
        "event_count": len(events),
        "first_event_seconds": None if first_event is None else round(first_event, 3),
        "last_event_seconds": None if last_event is None else round(last_event, 3),
        "video_duration_seconds": args.video_duration,
        "fits_video": fits_video,
        "subtitle_placement": args.placement,
        "safe_vertical_margin_px": vertical_margin,
        "safe_vertical_margin_ratio": round(vertical_margin / height, 6),
        "safe_top_margin_ratio": (
            round(args.margin_top / height, 6) if args.placement == "top" else None
        ),
        "safe_bottom_margin_ratio": (
            round(args.margin_bottom / height, 6)
            if args.placement == "bottom"
            else None
        ),
        "warning": (
            "Uniform fallback is approximate and must not be described as precise timing."
            if pathological
            else None
        ),
    }
    if not fits_video:
        qa["warning"] = "The final subtitle event extends beyond the target video duration."
    if args.qa_json:
        args.qa_json.parent.mkdir(parents=True, exist_ok=True)
        args.qa_json.write_text(
            json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(json.dumps(qa, ensure_ascii=False, indent=2))
    if not fits_video:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
