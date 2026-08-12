import argparse
import json
import math
from pathlib import Path

import av
import numpy as np
from PIL import Image


def luma(rgb):
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def metrics(actual, reference):
    if actual.shape != reference.shape:
        image = Image.fromarray(actual.astype(np.uint8)).resize(
            (reference.shape[1], reference.shape[0]), Image.Resampling.LANCZOS
        )
        actual = np.asarray(image, dtype=np.float32)
    mse = float(np.mean((actual - reference) ** 2))
    mae = float(np.mean(np.abs(actual - reference)))
    psnr = 99.0 if mse == 0 else 20 * math.log10(255.0 / math.sqrt(mse))
    a = luma(actual)
    b = luma(reference)
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    mean_a, mean_b = float(a.mean()), float(b.mean())
    var_a, var_b = float(a.var()), float(b.var())
    covariance = float(((a - mean_a) * (b - mean_b)).mean())
    ssim = ((2 * mean_a * mean_b + c1) * (2 * covariance + c2)) / (
        (mean_a**2 + mean_b**2 + c1) * (var_a + var_b + c2)
    )
    return {
        "global_luma_ssim": round(ssim, 6),
        "psnr_db": round(psnr, 3),
        "mean_absolute_error_0_255": round(mae, 3),
    }


def main():
    parser = argparse.ArgumentParser(description="Compare decoded video endpoints with reference images.")
    parser.add_argument("video")
    parser.add_argument("first_reference")
    parser.add_argument("last_reference")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    with av.open(args.video) as container:
        frames = list(container.decode(video=0))
    if not frames:
        raise SystemExit("Input contains no decodable video frames.")
    first = np.asarray(frames[0].to_image().convert("RGB"), dtype=np.float32)
    last = np.asarray(frames[-1].to_image().convert("RGB"), dtype=np.float32)
    first_reference = np.asarray(Image.open(args.first_reference).convert("RGB"), dtype=np.float32)
    last_reference = np.asarray(Image.open(args.last_reference).convert("RGB"), dtype=np.float32)
    report = {
        "video": str(Path(args.video).resolve()),
        "decoded_frames": len(frames),
        "first_reference": str(Path(args.first_reference).resolve()),
        "last_reference": str(Path(args.last_reference).resolve()),
        "first": metrics(first, first_reference),
        "last": metrics(last, last_reference),
        "metric_boundary": "Global luma SSIM and pixel PSNR/MAE measure frame similarity, not identity, semantic correctness, or path naturalness.",
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_path:
        Path(args.json_path).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
