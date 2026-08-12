import argparse
import json
from pathlib import Path

import av


def main():
    parser = argparse.ArgumentParser(description="Extract the first and last decoded video frames as PNG anchors.")
    parser.add_argument("input")
    parser.add_argument("output_dir")
    parser.add_argument("--prefix", default="endpoint")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    container = av.open(args.input)
    frames = container.decode(video=0)
    first = next(frames, None)
    if first is None:
        raise SystemExit("Input contains no decodable video frames.")
    last = first
    count = 1
    for frame in frames:
        last = frame
        count += 1
    container.close()

    first_path = output_dir / f"{args.prefix}-first.png"
    last_path = output_dir / f"{args.prefix}-last.png"
    first.to_image().save(first_path)
    last.to_image().save(last_path)
    result = {
        "input": str(Path(args.input).resolve()),
        "decoded_frames": count,
        "first_frame_index": 0,
        "last_frame_index": count - 1,
        "first_path": str(first_path.resolve()),
        "last_path": str(last_path.resolve()),
        "width": first.width,
        "height": first.height,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
