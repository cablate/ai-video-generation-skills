import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def run(command, *, cwd=None, env=None):
    print("+", subprocess.list2cmdline([str(value) for value in command]), flush=True)
    completed = subprocess.run([str(value) for value in command], cwd=cwd, env=env)
    if completed.returncode:
        raise RuntimeError(f"Command failed with exit code {completed.returncode}")


def run_monitored(command, *, cwd, env):
    print("+", subprocess.list2cmdline([str(value) for value in command]), flush=True)
    started = time.perf_counter()
    process = subprocess.Popen([str(value) for value in command], cwd=cwd, env=env)
    peak_mib = 0
    while process.poll() is None:
        try:
            sample = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            peak_mib = max(peak_mib, int(sample.stdout.splitlines()[0].strip()))
        except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
            pass
        time.sleep(1)
    elapsed = time.perf_counter() - started
    if process.returncode:
        raise RuntimeError(f"MuseTalk failed with exit code {process.returncode}")
    return elapsed, peak_mib or None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="One command: MuseTalk lip sync for an H3 visual, then Qwen captions, title card, and deterministic approved-master delivery."
    )
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--master-audio", type=Path, required=True)
    parser.add_argument("--title-background", type=Path, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-lyrics")
    parser.add_argument("--language", default="Chinese")
    parser.add_argument("--size", default="480x864")
    parser.add_argument("--intro-seconds", type=float, default=0.75)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--ffmpeg", type=Path, required=True)
    parser.add_argument(
        "--musetalk-root",
        type=Path,
        default=Path.home() / "AI" / "LipSync" / "MuseTalk",
    )
    parser.add_argument(
        "--face-detection-root",
        type=Path,
        default=Path.home() / "AI" / "LipSync" / "Wav2Lip-face-detection",
    )
    args = parser.parse_args()

    video = args.video.resolve()
    master_audio = args.master_audio.resolve()
    title_background = args.title_background.resolve()
    output = args.output.resolve()
    ffmpeg = args.ffmpeg.resolve()
    musetalk_root = args.musetalk_root.resolve()
    face_detection_root = args.face_detection_root.resolve()
    musetalk_python = musetalk_root / ".venv" / "Scripts" / "python.exe"
    for required in (video, master_audio, title_background, ffmpeg, musetalk_python, face_detection_root):
        if not required.exists():
            raise FileNotFoundError(required)

    scripts = Path(__file__).resolve().parent
    report_dir = output.parent / f".{output.stem}-pipeline"
    muse_result_dir = report_dir / "musetalk"
    report_dir.mkdir(parents=True, exist_ok=True)
    driving_wav = report_dir / "driving-audio-16k-mono.wav"
    result_name = f"lipsynced-{os.getpid()}.mp4"
    lipsynced = muse_result_dir / "v15" / result_name
    config = report_dir / "musetalk-config.yaml"

    run(
        [
            ffmpeg,
            "-y",
            "-i",
            master_audio,
            "-vn",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            driving_wav,
        ]
    )
    config.write_text(
        "task_0:\n"
        f"  video_path: {json.dumps(video.as_posix())}\n"
        f"  audio_path: {json.dumps(driving_wav.as_posix())}\n"
        f"  result_name: {json.dumps(result_name)}\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    prior_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(face_detection_root) + (os.pathsep + prior_pythonpath if prior_pythonpath else "")
    env.setdefault("TORCH_HOME", str(musetalk_root.parent / "model-cache"))
    env["PATH"] = str(ffmpeg.parent) + os.pathsep + env.get("PATH", "")
    muse_command = [
        musetalk_python,
        "-m",
        "scripts.inference",
        "--inference_config",
        config,
        "--result_dir",
        muse_result_dir,
        "--unet_model_path",
        musetalk_root / "models" / "musetalkV15" / "unet.pth",
        "--unet_config",
        musetalk_root / "models" / "musetalkV15" / "musetalk.json",
        "--version",
        "v15",
        "--ffmpeg_path",
        ffmpeg.parent,
        "--use_float16",
        "--batch_size",
        str(args.batch_size),
        "--saved_coord",
    ]
    coordinate_cache = report_dir / f"{video.stem}.pkl"
    if coordinate_cache.exists():
        muse_command.append("--use_saved_coord")
    muse_seconds, peak_mib = run_monitored(muse_command, cwd=musetalk_root, env=env)
    if not lipsynced.exists() or lipsynced.stat().st_size == 0:
        raise RuntimeError("MuseTalk returned without a fresh output file; inspect its console log.")

    post_command = [
        sys.executable,
        "-s",
        scripts / "run-mv-post-pipeline.py",
        "--video",
        lipsynced,
        "--master-audio",
        master_audio,
        "--title-background",
        title_background,
        "--title",
        args.title,
        "--subtitle",
        args.subtitle,
        "--output",
        output,
        "--language",
        args.language,
        "--size",
        args.size,
        "--intro-seconds",
        str(args.intro_seconds),
        "--ffmpeg",
        ffmpeg,
    ]
    if args.expected_lyrics:
        post_command.extend(["--expected-lyrics", args.expected_lyrics])
    post_started = time.perf_counter()
    run(post_command)
    post_seconds = time.perf_counter() - post_started

    summary = {
        "output": str(output),
        "source_h3_video": str(video),
        "approved_master_audio": str(master_audio),
        "musetalk_visual": str(lipsynced),
        "musetalk_seconds": round(muse_seconds, 3),
        "musetalk_peak_observed_gpu_mib": peak_mib,
        "post_seconds": round(post_seconds, 3),
        "audio_policy": "MuseTalk receives a 16k mono driving derivative; final delivery discards it and restores the approved master.",
    }
    (report_dir / "end-to-end-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
