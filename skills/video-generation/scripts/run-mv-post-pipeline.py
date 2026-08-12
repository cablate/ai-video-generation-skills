import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(command: list[str]) -> None:
    print("+", subprocess.list2cmdline(command), flush=True)
    completed = subprocess.run(
        command, text=True, encoding="utf-8", errors="replace"
    )
    if completed.returncode:
        raise SystemExit(completed.returncode)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="One-command ASR, singing-alignment QA, title render, subtitles, and deterministic master-audio assembly."
    )
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--master-audio", type=Path, required=True)
    parser.add_argument("--title-background", type=Path, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-lyrics")
    parser.add_argument("--language", default="Chinese")
    parser.add_argument("--asr-model", default="Qwen/Qwen3-ASR-1.7B-hf")
    parser.add_argument("--size", default="480x864")
    parser.add_argument("--intro-seconds", type=float, default=0.75)
    parser.add_argument("--ffmpeg", type=Path)
    args = parser.parse_args()

    video = args.video.resolve()
    master_audio = args.master_audio.resolve()
    title_background = args.title_background.resolve()
    output = args.output.resolve()
    ffmpeg = args.ffmpeg.resolve() if args.ffmpeg else None
    scripts = Path(__file__).resolve().parent
    report_dir = output.parent / f".{output.stem}-reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    transcript_json = report_dir / "transcript.json"
    alignment_json = report_dir / "alignment.json"
    alignment_qa = report_dir / "alignment-qa.json"
    captions = report_dir / "captions.ass"
    title_card = report_dir / "title-card.jpg"

    asr = [
        sys.executable,
        "-s",
        str(scripts / "transcribe-qwen3-asr.py"),
        str(master_audio),
        "--model",
        args.asr_model,
        "--language",
        args.language,
        "--json",
        str(transcript_json),
    ]
    if args.expected_lyrics:
        asr.extend(["--expected", args.expected_lyrics])
    run(asr)
    transcript = json.loads(transcript_json.read_text(encoding="utf-8"))[
        "transcription"
    ].strip()
    if not transcript:
        raise RuntimeError("ASR returned an empty transcript.")
    run(
        [
            sys.executable,
            "-s",
            str(scripts / "align-qwen3.py"),
            str(master_audio),
            transcript,
            "--language",
            args.language,
            "--json",
            str(alignment_json),
        ]
    )
    run(
        [
            sys.executable,
            "-s",
            str(scripts / "alignment-to-ass.py"),
            str(alignment_json),
            str(captions),
            "--size",
            args.size,
            "--qa-json",
            str(alignment_qa),
        ]
    )
    run(
        [
            sys.executable,
            "-s",
            str(scripts / "render-title-card.py"),
            str(title_background),
            str(title_card),
            "--title",
            args.title,
            "--subtitle",
            args.subtitle,
            "--size",
            args.size,
        ]
    )
    assembly = [
        sys.executable,
        "-s",
        str(scripts / "assemble-mv.py"),
        str(video),
        str(title_card),
        str(captions),
        str(output),
        "--master-audio",
        str(master_audio),
        "--intro-seconds",
        str(args.intro_seconds),
        "--size",
        args.size,
    ]
    if ffmpeg:
        assembly.extend(["--ffmpeg", str(ffmpeg)])
    run(assembly)

    summary = {
        "output": str(output),
        "generated_video": str(video),
        "approved_master_audio": str(master_audio),
        "transcription": transcript,
        "alignment_qa": json.loads(alignment_qa.read_text(encoding="utf-8")),
        "reports": str(report_dir.resolve()),
        "audio_policy": "generated audio discarded; approved master muxed deterministically",
    }
    (report_dir / "pipeline-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
