#!/usr/bin/env python3
import argparse
import hashlib
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

REPO = "Comfy-Org/MiniMax-H3"
CORE_FILES = {
    "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors": (
        20_970_379_616,
        "e889202c41dafb67b10d67b97f0d8541508036a6090af23425a5c2615d03c47a",
    ),
    "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors": (
        15_687_142_551,
        "35a88d51044231fe332301d7a62aa81e3f2cba62febeb446e2c1e3e0ef76f2c6",
    ),
    "vae/minimax_h3_video_vae_fp16.safetensors": (
        5_207_808_496,
        "7c1f131492e7eddacaac9069a61b81bdd39de5cc96561e677c5eab1cdce5e522",
    ),
    "vae/minimax_h3_audio_vae_fp32.safetensors": (
        605_254_808,
        "8e505d95dd1561d47abd43d4238fd40d9bb1ae9e147ed0a4cba778d76ae4db48",
    ),
}

REF2VA_FILES = {
    "diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors": (
        20_970_379_616,
        "9255f52b6677845ad238f20dfaafa94727053694127ab7f255c048f0f9365779",
    ),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(16 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Download and verify official MiniMax-H3 models sequentially.")
    parser.add_argument("--portable-root", required=True, type=Path)
    parser.add_argument(
        "--include-ref2va",
        action="store_true",
        help="Also download the separate official Ref2VA diffusion checkpoint.",
    )
    args = parser.parse_args()

    files = dict(CORE_FILES)
    if args.include_ref2va:
        files.update(REF2VA_FILES)

    models_root = args.portable_root.resolve() / "ComfyUI" / "models"
    python_path = args.portable_root.resolve() / "python_embeded" / "python.exe"
    if not python_path.exists():
        raise SystemExit(f"Portable embedded Python not found: {python_path}")
    models_root.mkdir(parents=True, exist_ok=True)

    required = sum(
        size
        for filename, (size, _) in files.items()
        if not (models_root / filename).exists()
    )
    free = shutil.disk_usage(models_root).free
    if free < required + 20 * 1024**3:
        raise SystemExit(f"Insufficient free disk space: {free / 1024**3:.1f} GiB available")

    for filename, (expected_size, expected_hash) in files.items():
        print(f"\nDownloading {filename} ...", flush=True)
        downloaded = Path(hf_hub_download(REPO, filename, local_dir=models_root))
        actual_size = downloaded.stat().st_size
        if actual_size != expected_size:
            raise SystemExit(f"Size mismatch for {downloaded}: {actual_size} != {expected_size}")
        actual_hash = sha256(downloaded)
        if actual_hash != expected_hash:
            raise SystemExit(f"SHA-256 mismatch for {downloaded}: {actual_hash}")
        print(f"Verified {downloaded.name}: {actual_size} bytes, {actual_hash}", flush=True)

    profile = "core plus official Ref2VA" if args.include_ref2va else "core FL2VA"
    print(f"\nAll MiniMax-H3 {profile} models downloaded and verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
