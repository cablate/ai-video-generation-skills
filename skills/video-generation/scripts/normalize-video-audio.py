import argparse
import json
import math
import re
import subprocess
from pathlib import Path


def run(command):
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise SystemExit(result.stderr or result.stdout)
    return result.stdout + "\n" + result.stderr


def extract_measurement(output):
    objects = re.findall(r"\{[^{}]+\}", output, re.DOTALL)
    for candidate in reversed(objects):
        try:
            value = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if "input_i" in value and "input_tp" in value:
            return value
    raise SystemExit("FFmpeg loudnorm analysis did not return a measurement object.")


def main():
    parser = argparse.ArgumentParser(description="Analysis-first FFmpeg loudness normalization for video audio.")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--ffmpeg", required=True)
    parser.add_argument("--target-lufs", type=float, default=-16.0)
    parser.add_argument("--true-peak", type=float, default=-1.5)
    parser.add_argument("--lra", type=float, default=11.0)
    parser.add_argument(
        "--codec-headroom-db", type=float, default=1.5,
        help="Extra processing headroom for lossy-codec overshoot (default: 1.5 dB).",
    )
    parser.add_argument("--report")
    args = parser.parse_args()

    source = Path(args.input).resolve()
    destination = Path(args.output).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    processing_peak = args.true_peak - args.codec_headroom_db
    base = f"I={args.target_lufs}:TP={processing_peak}:LRA={args.lra}"

    analysis = run([
        args.ffmpeg, "-hide_banner", "-nostats", "-i", str(source),
        "-map", "0:a:0", "-af", f"loudnorm={base}:print_format=json",
        "-f", "null", "NUL",
    ])
    measured = extract_measurement(analysis)
    if measured.get("normalization_type") == "linear":
        normalization_filter = (
            f"loudnorm={base}"
            f":measured_I={measured['input_i']}"
            f":measured_TP={measured['input_tp']}"
            f":measured_LRA={measured['input_lra']}"
            f":measured_thresh={measured['input_thresh']}"
            f":offset={measured['target_offset']}"
            ":linear=true:print_format=summary"
        )
        processing_mode = "measured linear second pass"
    else:
        # A measured linear pass is invalid when the requested loudness/peak pair
        # requires dynamics processing. Let loudnorm run dynamically instead.
        normalization_filter = f"loudnorm={base}:print_format=summary"
        processing_mode = "dynamic loudnorm after analysis"
    limiter = 10 ** (processing_peak / 20.0)
    second_pass = f"{normalization_filter},alimiter=limit={limiter:.8f}:level=false"
    render_log = run([
        args.ffmpeg, "-hide_banner", "-nostats", "-y", "-i", str(source),
        "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
        "-af", second_pass, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", str(destination),
    ])

    report = {
        "source": str(source),
        "output": str(destination),
        "target_lufs": args.target_lufs,
        "true_peak_ceiling_dbtp": args.true_peak,
        "processing_true_peak_dbtp": processing_peak,
        "codec_headroom_db": args.codec_headroom_db,
        "target_lra_lu": args.lra,
        "first_pass": measured,
        "processing_mode": processing_mode,
        "video_stream": "stream-copied; no video re-encode",
        "audio_stream": "AAC 192 kb/s, 48 kHz after analysis-guided FFmpeg loudnorm and safety limiter",
        "warning": (
            "Keep the source as the unmodified master. Re-measure the encoded output and "
            "perform listening review before delivery; short transient-heavy clips may not "
            "reach the loudness target while respecting the peak ceiling."
        ),
    }
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
