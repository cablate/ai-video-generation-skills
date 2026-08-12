import json
import math
import sys
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageOps


run_dir = Path(sys.argv[1])
results = json.loads((run_dir / "results.json").read_text(encoding="utf-8-sig"))
if isinstance(results, dict):
    results = [results]
sample_times = [0.25, 0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75, 4.25, 4.75]
validation = []

for result in results:
    path = Path(result["output"])
    container = av.open(str(path))
    video = container.streams.video[0]
    audio = next((stream for stream in container.streams if stream.type == "audio"), None)

    frames = []
    target_index = 0
    for frame in container.decode(video=0):
        timestamp = float(frame.pts * frame.time_base)
        if target_index < len(sample_times) and timestamp >= sample_times[target_index]:
            frames.append(frame.to_image())
            target_index += 1
        if target_index == len(sample_times):
            break

    columns = 5
    cell_width = 288
    image_height = 256
    cell_height = 281
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGB", (cell_width * columns, cell_height * rows), "black")
    draw = ImageDraw.Draw(sheet)
    for index, (second, frame) in enumerate(zip(sample_times, frames)):
        x = (index % columns) * cell_width
        y = (index // columns) * cell_height
        preview = ImageOps.contain(frame, (cell_width, image_height))
        px = x + (cell_width - preview.width) // 2
        py = y + (image_height - preview.height) // 2
        sheet.paste(preview, (px, py))
        draw.text((x + 8, y + image_height + 4), f"{second:.2f}s", fill="white")
    contact_path = run_dir / f"{result['id']}-contact.jpg"
    sheet.save(contact_path, quality=92)

    crop_contact_path = None
    if result.get("inspection_mode") == "center_9x16_crop":
        crop_frames = []
        for frame in frames:
            crop_width = max(1, round(frame.height * 9 / 16))
            left = (frame.width - crop_width) // 2
            crop_frames.append(frame.crop((left, 0, left + crop_width, frame.height)))
        crop_sheet = Image.new("RGB", (cell_width * columns, cell_height * rows), "black")
        crop_draw = ImageDraw.Draw(crop_sheet)
        for index, (second, frame) in enumerate(zip(sample_times, crop_frames)):
            x = (index % columns) * cell_width
            y = (index // columns) * cell_height
            preview = ImageOps.contain(frame, (cell_width, image_height))
            px = x + (cell_width - preview.width) // 2
            py = y + (image_height - preview.height) // 2
            crop_sheet.paste(preview, (px, py))
            crop_draw.text((x + 8, y + image_height + 4), f"{second:.2f}s", fill="white")
        crop_contact_path = run_dir / f"{result['id']}-center-9x16-contact.jpg"
        crop_sheet.save(crop_contact_path, quality=92)

    audio_rms_dbfs = None
    audio_peak_dbfs = None
    if audio:
        audio_container = av.open(str(path))
        chunks = []
        for audio_frame in audio_container.decode(audio=0):
            raw = audio_frame.to_ndarray()
            if np.issubdtype(raw.dtype, np.integer):
                normalized = raw.astype(np.float32) / float(np.iinfo(raw.dtype).max)
            else:
                normalized = raw.astype(np.float32)
            chunks.append(normalized.reshape(-1))
        audio_container.close()
        if chunks:
            samples = np.concatenate(chunks)
            rms = float(np.sqrt(np.mean(np.square(samples))))
            peak = float(np.max(np.abs(samples)))
            audio_rms_dbfs = 20 * math.log10(max(rms, 1e-12))
            audio_peak_dbfs = 20 * math.log10(max(peak, 1e-12))

    validation.append(
        {
            "id": result["id"],
            "file_size": path.stat().st_size,
            "duration_s": float(container.duration / av.time_base),
            "video_codec": video.codec_context.name,
            "width": video.codec_context.width,
            "height": video.codec_context.height,
            "fps": str(video.average_rate),
            "video_frames": video.frames,
            "audio_codec": audio.codec_context.name if audio else None,
            "audio_channels": audio.codec_context.channels if audio else None,
            "audio_sample_rate": audio.codec_context.sample_rate if audio else None,
            "audio_frames": audio.frames if audio else None,
            "audio_rms_dbfs": round(audio_rms_dbfs, 2) if audio_rms_dbfs is not None else None,
            "audio_peak_dbfs": round(audio_peak_dbfs, 2) if audio_peak_dbfs is not None else None,
            "contact_sheet": str(contact_path),
            "center_9x16_contact_sheet": str(crop_contact_path) if crop_contact_path else None,
        }
    )
    container.close()

(run_dir / "validation.json").write_text(
    json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(validation, ensure_ascii=False, indent=2))
