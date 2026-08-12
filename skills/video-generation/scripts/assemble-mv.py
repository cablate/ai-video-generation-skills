import argparse
import subprocess
import sys
from pathlib import Path


def run(command, cwd=None):
    completed = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode:
        raise RuntimeError(
            f"FFmpeg failed ({completed.returncode}):\n{completed.stderr[-5000:]}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Burn ASS lyrics and prepend a deterministic title card without an NLE."
    )
    parser.add_argument("video", type=Path)
    parser.add_argument("title_card", type=Path)
    parser.add_argument("subtitles", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--master-audio",
        type=Path,
        help="Approved source whose audio replaces generated video audio.",
    )
    parser.add_argument("--intro-seconds", type=float, default=0.75)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--size", default="480x864")
    parser.add_argument("--ffmpeg", type=Path)
    args = parser.parse_args()

    video = args.video.resolve()
    title_card = args.title_card.resolve()
    subtitles = args.subtitles.resolve()
    output = args.output.resolve()
    master_audio = args.master_audio.resolve() if args.master_audio else None

    if args.ffmpeg:
        ffmpeg = str(args.ffmpeg.resolve())
    else:
        try:
            import imageio_ffmpeg
        except ImportError as exc:
            raise RuntimeError("Pass --ffmpeg or install imageio-ffmpeg.") from exc
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    width, height = (int(value) for value in args.size.lower().split("x", 1))
    work = output.parent / f".{output.stem}-work"
    work.mkdir(parents=True, exist_ok=True)
    title_clip = work / "title.mp4"
    subtitled_clip = work / "subtitled.mp4"

    run(
        [
            ffmpeg,
            "-y",
            "-loop",
            "1",
            "-i",
            str(title_card),
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=32000:cl=stereo",
            "-t",
            str(args.intro_seconds),
            "-r",
            str(args.fps),
            "-vf",
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},format=yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "17",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "32000",
            "-shortest",
            str(title_clip),
        ]
    )

    local_ass = work / "captions.ass"
    local_ass.write_bytes(subtitles.read_bytes())
    command = [ffmpeg, "-y", "-i", str(video)]
    if master_audio:
        command.extend(["-i", str(master_audio)])
    command.extend(["-vf", "subtitles=captions.ass"])
    if master_audio:
        command.extend(["-map", "0:v:0", "-map", "1:a:0", "-shortest"])
    command.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "copy",
            str(subtitled_clip),
        ]
    )
    run(command, cwd=work)

    output.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(title_clip),
            "-i",
            str(subtitled_clip),
            "-filter_complex",
            "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-r",
            str(args.fps),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "32000",
            "-movflags",
            "+faststart",
            str(output),
        ]
    )
    print(output)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
