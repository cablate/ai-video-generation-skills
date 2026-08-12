"""Compare ASR output with an approved script, including Chinese script normalization."""

from __future__ import annotations

import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path


def normalize_text(value: str) -> str:
    return re.sub(r"[^\w\u3400-\u9fff]", "", value.casefold())


def similarity(left: str, right: str) -> float:
    return round(SequenceMatcher(None, left, right).ratio(), 6)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("asr_json", type=Path)
    parser.add_argument("--expected")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--dependency-path", type=Path)
    args = parser.parse_args()

    if args.dependency_path is not None:
        dependency_path = args.dependency_path.resolve()
        if not dependency_path.is_dir():
            raise RuntimeError(
                f"Missing text-normalization dependency path: {dependency_path}"
            )
        sys.path.insert(0, str(dependency_path))
    try:
        from opencc import OpenCC  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Missing opencc-python-reimplemented. Install it in an isolated dependency "
            "directory and pass --dependency-path."
        ) from exc

    data = json.loads(args.asr_json.read_text(encoding="utf-8"))
    actual = str(data.get("transcription", ""))
    expected = args.expected if args.expected is not None else data.get("expected")
    if expected is None:
        raise ValueError(
            "Provide --expected or use an ASR JSON file containing an expected field."
        )
    expected = str(expected)

    raw_expected = normalize_text(expected)
    raw_actual = normalize_text(actual)
    converter = OpenCC("t2s")
    normalized_expected = normalize_text(converter.convert(expected))
    normalized_actual = normalize_text(converter.convert(actual))

    result = {
        "asr_json": str(args.asr_json.resolve()),
        "expected": expected,
        "actual": actual,
        "raw_character_similarity": similarity(raw_expected, raw_actual),
        "chinese_script_normalized_expected": normalized_expected,
        "chinese_script_normalized_actual": normalized_actual,
        "chinese_script_normalized_similarity": similarity(
            normalized_expected, normalized_actual
        ),
        "chinese_script_normalized_exact_match": normalized_expected
        == normalized_actual,
        "normalization": "OpenCC t2s followed by punctuation/whitespace removal",
        "warning": (
            "Script-normalized equality checks textual content only; it does not prove "
            "pronunciation quality, timing accuracy, speaker identity, or commercial approval."
        ),
    }

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
