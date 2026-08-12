import argparse
import json
import sys
from pathlib import Path

import av
import numpy as np
import torch
from transformers import AutoModelForTokenClassification, AutoProcessor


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


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("transcript")
    parser.add_argument("--language", default="Chinese")
    parser.add_argument("--model", default="Qwen/Qwen3-ForcedAligner-0.6B-hf")
    parser.add_argument("--json", dest="json_path", type=Path, required=True)
    args = parser.parse_args()

    waveform = decode_mono_16k(args.audio)
    processor = AutoProcessor.from_pretrained(args.model)
    model = AutoModelForTokenClassification.from_pretrained(
        args.model,
        dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device).eval()
    inputs, word_lists = processor.prepare_forced_aligner_inputs(
        audio=waveform,
        transcript=args.transcript,
        language=args.language,
        return_tensors="pt",
    )
    inputs = inputs.to(device, model.dtype)
    with torch.inference_mode():
        outputs = model(**inputs)
    timestamps = processor.decode_forced_alignment(
        logits=outputs.logits,
        input_ids=inputs["input_ids"],
        word_lists=word_lists,
        timestamp_token_id=model.config.timestamp_token_id,
    )[0]
    result = {
        "audio": str(args.audio.resolve()),
        "model": args.model,
        "language": args.language,
        "transcript": args.transcript,
        "duration_seconds": round(len(waveform) / 16000, 3),
        "timestamps": timestamps,
        "warning": "Qwen3 ForcedAligner is officially documented for speech; singing alignment is experimental and must be visually reviewed.",
    }
    args.json_path.parent.mkdir(parents=True, exist_ok=True)
    args.json_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
