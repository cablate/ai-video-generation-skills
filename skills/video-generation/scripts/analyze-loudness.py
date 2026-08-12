import argparse
import json
import math
import sys
from pathlib import Path


def db(value):
    if value <= 0:
        return float("-inf")
    return 20.0 * math.log10(value)


def decode_audio(path, av, np):
    chunks = []
    sample_rate = None
    with av.open(str(path)) as container:
        streams = [stream for stream in container.streams if stream.type == "audio"]
        if not streams:
            raise ValueError("no audio stream")
        stream = streams[0]
        for frame in container.decode(stream):
            sample_rate = frame.sample_rate or stream.codec_context.sample_rate
            data = frame.to_ndarray()
            if data.ndim == 1:
                data = data[:, None]
            elif frame.format.is_planar:
                data = data.T
            if data.dtype.kind in "iu":
                info = np.iinfo(data.dtype)
                scale = float(max(abs(info.min), info.max))
                data = data.astype(np.float64) / scale
            else:
                data = data.astype(np.float64)
            chunks.append(data)
    if not chunks or not sample_rate:
        raise ValueError("audio stream contains no decoded samples")
    audio = np.concatenate(chunks, axis=0)
    return audio, int(sample_rate)


def analyze(path, av, np, pyloudnorm, resample_poly):
    audio, sample_rate = decode_audio(path, av, np)
    meter = pyloudnorm.Meter(sample_rate)
    integrated_lufs = float(meter.integrated_loudness(audio))
    sample_peak = float(np.max(np.abs(audio)))
    oversampled = resample_poly(audio, 4, 1, axis=0)
    approximate_true_peak = float(np.max(np.abs(oversampled)))
    return {
        "path": str(path.resolve()),
        "sample_rate_hz": sample_rate,
        "channels": int(audio.shape[1]),
        "decoded_samples_per_channel": int(audio.shape[0]),
        "duration_seconds": round(audio.shape[0] / sample_rate, 6),
        "integrated_loudness_lufs": round(integrated_lufs, 2),
        "sample_peak_dbfs": round(db(sample_peak), 2),
        "approximate_true_peak_dbtp_4x": round(db(approximate_true_peak), 2),
        "approximate_true_peak_linear_4x": round(approximate_true_peak, 8),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Measure integrated loudness and approximate 4x-oversampled true peak."
    )
    parser.add_argument("videos", nargs="+")
    parser.add_argument(
        "--dependency-path",
        help="Optional directory containing pyloudnorm when it is not installed globally.",
    )
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    if args.dependency_path:
        sys.path.insert(0, str(Path(args.dependency_path).resolve()))

    try:
        import av
        import numpy as np
        import pyloudnorm
        from scipy.signal import resample_poly
    except ImportError as error:
        raise SystemExit(
            f"Missing dependency: {error}. Run this script with the ComfyUI Python runtime "
            "and install pyloudnorm, or pass --dependency-path."
        ) from error

    rows = []
    errors = []
    for value in args.videos:
        path = Path(value)
        try:
            rows.append(analyze(path, av, np, pyloudnorm, resample_poly))
        except Exception as error:
            errors.append({"path": str(path.resolve()), "error": str(error)})

    report = {
        "method": {
            "integrated_loudness": "ITU-R BS.1770 via pyloudnorm Meter",
            "true_peak": "4x scipy resample_poly screening approximation",
            "warning": (
                "The dBTP value is a screening approximation, not a certified true-peak "
                "measurement. Listening review is still required for semantic sync and artifacts."
            ),
        },
        "videos_analyzed": len(rows),
        "videos_failed": len(errors),
        "rows": rows,
        "errors": errors,
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    if args.json_path:
        Path(args.json_path).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
