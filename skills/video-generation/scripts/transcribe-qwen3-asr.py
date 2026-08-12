import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import av
import numpy as np
import torch
from transformers import AutoModelForMultimodalLM, AutoProcessor


def decode_mono_16k(path: Path) -> np.ndarray:
    chunks = []
    with av.open(str(path)) as container:
        stream = next(stream for stream in container.streams if stream.type == "audio")
        resampler = av.AudioResampler(format="fltp", layout="mono", rate=16000)
        for frame in container.decode(stream):
            for converted in resampler.resample(frame):
                chunks.append(converted.to_ndarray().reshape(-1))
        for converted in resampler.resample(None):
            chunks.append(converted.to_ndarray().reshape(-1))
    if not chunks:
        raise RuntimeError(f"No audio decoded from {path}")
    return np.concatenate(chunks).astype(np.float32, copy=False)


def normalize_text(value: str) -> str:
    return re.sub(r"[^\w\u3400-\u9fff]", "", value.casefold())


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("--model", default="Qwen/Qwen3-ASR-0.6B-hf")
    parser.add_argument("--language", default="Chinese")
    parser.add_argument("--expected")
    parser.add_argument("--json", dest="json_path", type=Path)
    parser.add_argument(
        "--normalize-peak-dbfs",
        type=float,
        help="Optionally apply analysis-only peak normalization before ASR (for example -3).",
    )
    args = parser.parse_args()

    waveform = decode_mono_16k(args.audio)
    input_peak = float(np.max(np.abs(waveform)))
    input_rms = float(np.sqrt(np.mean(waveform**2)))
    gain_db = 0.0
    if args.normalize_peak_dbfs is not None and input_peak > 0:
        target_peak = 10 ** (args.normalize_peak_dbfs / 20.0)
        gain = target_peak / input_peak
        waveform = waveform * gain
        gain_db = 20.0 * np.log10(gain)
    processor = AutoProcessor.from_pretrained(args.model)
    model = AutoModelForMultimodalLM.from_pretrained(
        args.model,
        dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device).eval()
    inputs = processor.apply_transcription_request(
        audio=waveform, language=args.language, return_tensors="pt"
    )
    inputs = inputs.to(device, model.dtype)
    with torch.inference_mode():
        output_ids = model.generate(**inputs, max_new_tokens=256)
    generated_ids = output_ids[:, inputs["input_ids"].shape[1] :]
    parsed = processor.decode(generated_ids, return_format="parsed")[0]
    transcription = parsed.get("transcription", "")

    result = {
        "audio": str(args.audio.resolve()),
        "model": args.model,
        "language_hint": args.language,
        "detected_language": parsed.get("language"),
        "duration_seconds": round(len(waveform) / 16000, 3),
        "transcription": transcription,
        "analysis_normalization": {
            "requested_peak_dbfs": args.normalize_peak_dbfs,
            "input_peak_dbfs": round(20.0 * np.log10(max(input_peak, 1e-12)), 3),
            "input_rms_dbfs": round(20.0 * np.log10(max(input_rms, 1e-12)), 3),
            "gain_db": round(float(gain_db), 3),
        },
    }
    if args.expected is not None:
        expected = normalize_text(args.expected)
        actual = normalize_text(transcription)
        result.update(
            {
                "expected": args.expected,
                "expected_normalized": expected,
                "actual_normalized": actual,
                "character_sequence_similarity": round(
                    SequenceMatcher(None, expected, actual).ratio(), 6
                ),
            }
        )
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
