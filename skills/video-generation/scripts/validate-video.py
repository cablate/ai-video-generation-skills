import argparse
import json
import math
from pathlib import Path


def load_dependencies():
    global av, np, Image, ImageDraw
    try:
        import av
        import numpy as np
        from PIL import Image, ImageDraw
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "Missing media-validation dependencies. Use a Python environment containing PyAV, NumPy, and Pillow. "
            f"Original import error: {exc}"
        ) from exc


def stream_record(stream):
    context = stream.codec_context
    return {
        "type": stream.type,
        "codec": context.name,
        "width": getattr(context, "width", None),
        "height": getattr(context, "height", None),
        "average_rate": str(getattr(stream, "average_rate", None)),
        "frames": getattr(stream, "frames", None),
        "channels": getattr(context, "channels", None),
        "sample_rate": getattr(context, "sample_rate", None),
    }


def create_contact_sheet(path, output, samples):
    container = av.open(str(path))
    video = next(stream for stream in container.streams if stream.type == "video")
    decoded = []
    for frame in container.decode(video):
        decoded.append(frame.to_image().convert("RGB"))
    container.close()
    if not decoded:
        raise RuntimeError("Video contains no decodable frames")
    indices = sorted({round(i * (len(decoded) - 1) / max(samples - 1, 1)) for i in range(samples)})
    thumbs = [decoded[index] for index in indices]
    thumb_width = min(480, thumbs[0].width)
    thumb_height = round(thumbs[0].height * thumb_width / thumbs[0].width)
    columns = min(5, len(thumbs))
    rows = math.ceil(len(thumbs) / columns)
    label_height = 28
    sheet = Image.new("RGB", (columns * thumb_width, rows * (thumb_height + label_height)), "#111111")
    draw = ImageDraw.Draw(sheet)
    for position, (index, image) in enumerate(zip(indices, thumbs)):
        x = (position % columns) * thumb_width
        y = (position // columns) * (thumb_height + label_height)
        sheet.paste(image.resize((thumb_width, thumb_height), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 8, y + thumb_height + 6), f"frame {index}/{len(decoded)-1}", fill="white")
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)
    return {"decoded_frames": len(decoded), "sample_indices": indices, "contact_sheet": str(output)}


def audio_metrics(path):
    container = av.open(str(path))
    audio_streams = [stream for stream in container.streams if stream.type == "audio"]
    if not audio_streams:
        container.close()
        return None
    chunks = []
    for frame in container.decode(audio_streams[0]):
        values = frame.to_ndarray()
        if np.issubdtype(values.dtype, np.integer):
            scale = max(abs(np.iinfo(values.dtype).min), np.iinfo(values.dtype).max)
            values = values.astype(np.float64) / scale
        else:
            values = values.astype(np.float64)
        chunks.append(values.reshape(-1))
    container.close()
    if not chunks:
        return None
    samples = np.concatenate(chunks)
    rms = float(np.sqrt(np.mean(np.square(samples))))
    peak = float(np.max(np.abs(samples)))
    return {
        "sample_values": int(samples.size),
        "rms_dbfs": round(20 * math.log10(max(rms, 1e-12)), 2),
        "peak_dbfs": round(20 * math.log10(max(peak, 1e-12)), 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Validate a generated video and optionally create a dense contact sheet.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--contact-sheet", type=Path)
    parser.add_argument("--samples", type=int, default=10)
    args = parser.parse_args()
    load_dependencies()

    container = av.open(str(args.video))
    record = {
        "path": str(args.video.resolve()),
        "file_size_bytes": args.video.stat().st_size,
        "duration_s": float(container.duration / av.time_base) if container.duration else None,
        "streams": [stream_record(stream) for stream in container.streams],
    }
    container.close()
    record["audio_metrics"] = audio_metrics(args.video)
    if args.contact_sheet:
        record["visual_sampling"] = create_contact_sheet(args.video, args.contact_sheet, args.samples)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(record, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
