import argparse
import json
from pathlib import Path

import av
import numpy as np
from scipy.signal import correlate, correlation_lags, resample_poly


def decode(path):
    chunks = []
    rate = None
    with av.open(str(path)) as container:
        stream = next((s for s in container.streams if s.type == "audio"), None)
        if stream is None:
            raise ValueError("no audio stream")
        for frame in container.decode(stream):
            rate = frame.sample_rate or stream.codec_context.sample_rate
            data = frame.to_ndarray()
            if data.ndim == 1:
                data = data[:, None]
            elif frame.format.is_planar:
                data = data.T
            else:
                # PyAV represents packed audio as one interleaved row. Reshape
                # it into samples x channels so a short final frame can be
                # concatenated with earlier frames safely.
                channels = len(frame.layout.channels)
                data = data.reshape(-1, channels)
            if data.dtype.kind in "iu":
                info = np.iinfo(data.dtype)
                data = data.astype(np.float64) / float(max(abs(info.min), info.max))
            else:
                data = data.astype(np.float64)
            chunks.append(data)
    return np.concatenate(chunks, axis=0), int(rate)


def pearson(a, b):
    a = a - a.mean()
    b = b - b.mean()
    denominator = np.sqrt(np.sum(a * a) * np.sum(b * b))
    return float(np.sum(a * b) / denominator) if denominator else 0.0


def main():
    parser = argparse.ArgumentParser(description="Compare decoded audio waveform similarity and timing.")
    parser.add_argument("reference")
    parser.add_argument("candidate")
    parser.add_argument("--max-lag-ms", type=float, default=250.0)
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    reference, reference_rate = decode(args.reference)
    candidate, candidate_rate = decode(args.candidate)
    if candidate_rate != reference_rate:
        candidate = resample_poly(candidate, reference_rate, candidate_rate, axis=0)
    channels = min(reference.shape[1], candidate.shape[1])
    reference = reference[:, :channels]
    candidate = candidate[:, :channels]
    count = min(len(reference), len(candidate))
    reference = reference[:count]
    candidate = candidate[:count]
    ref_mono = reference.mean(axis=1)
    cand_mono = candidate.mean(axis=1)

    # Downsample only for lag search; report full-rate aligned correlation.
    step = max(1, reference_rate // 4000)
    ref_search = ref_mono[::step] - ref_mono[::step].mean()
    cand_search = cand_mono[::step] - cand_mono[::step].mean()
    corr = correlate(cand_search, ref_search, mode="full", method="fft")
    lags = correlation_lags(len(cand_search), len(ref_search), mode="full")
    max_lag = round(args.max_lag_ms * reference_rate / 1000 / step)
    allowed = np.abs(lags) <= max_lag
    best_lag_samples = int(lags[allowed][np.argmax(corr[allowed])]) * step

    if best_lag_samples > 0:
        aligned_ref = ref_mono[:-best_lag_samples]
        aligned_cand = cand_mono[best_lag_samples:]
    elif best_lag_samples < 0:
        aligned_ref = ref_mono[-best_lag_samples:]
        aligned_cand = cand_mono[:best_lag_samples]
    else:
        aligned_ref, aligned_cand = ref_mono, cand_mono

    report = {
        "reference": str(Path(args.reference).resolve()),
        "candidate": str(Path(args.candidate).resolve()),
        "sample_rate_hz": reference_rate,
        "channels_compared": channels,
        "duration_compared_s": round(count / reference_rate, 6),
        "zero_lag_mono_pearson": round(pearson(ref_mono, cand_mono), 6),
        "best_lag_ms_candidate_after_reference": round(best_lag_samples * 1000 / reference_rate, 3),
        "best_lag_aligned_mono_pearson": round(pearson(aligned_ref, aligned_cand), 6),
        "normalized_rmse_zero_lag": round(float(np.sqrt(np.mean((ref_mono - cand_mono) ** 2)) / (np.sqrt(np.mean(ref_mono ** 2)) + 1e-12)), 6),
        "boundary": "High waveform correlation supports signal reuse; low correlation does not rule out semantic, rhythmic, or timbral reference. Human listening remains required.",
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_path:
        Path(args.json_path).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
