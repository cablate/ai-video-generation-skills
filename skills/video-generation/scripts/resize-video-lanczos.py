import argparse
import json
import time
from pathlib import Path

import av
from PIL import Image


def main():
    parser = argparse.ArgumentParser(
        description="Resize a video with Lanczos while preserving its frame rate and audio."
    )
    parser.add_argument("source")
    parser.add_argument("destination")
    parser.add_argument(
        "size",
        nargs="?",
        default="2",
        help="Integer scale factor or exact WIDTHxHEIGHT (default: 2)",
    )
    args = parser.parse_args()

    source_path = Path(args.source)
    destination_path = Path(args.destination)
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    with av.open(str(source_path)) as source, av.open(str(destination_path), "w") as destination:
        source_video = source.streams.video[0]
        source_audio = next((stream for stream in source.streams if stream.type == "audio"), None)
        if "x" in args.size.lower():
            target_width, target_height = map(int, args.size.lower().split("x", 1))
        else:
            scale = int(args.size)
            if scale < 1:
                raise ValueError("Scale factor must be positive.")
            target_width = source_video.codec_context.width * scale
            target_height = source_video.codec_context.height * scale

        output_video = destination.add_stream("libx264", rate=source_video.average_rate)
        output_video.width = target_width
        output_video.height = target_height
        output_video.pix_fmt = "yuv420p"
        output_video.options = {"crf": "18", "preset": "medium"}

        output_audio = None
        resampler = None
        if source_audio:
            sample_rate = source_audio.codec_context.sample_rate
            output_audio = destination.add_stream("aac", rate=sample_rate)
            output_audio.layout = "stereo"
            resampler = av.AudioResampler(format="fltp", layout="stereo", rate=sample_rate)

        for frame in source.decode(video=0, audio=0 if source_audio else None):
            if isinstance(frame, av.VideoFrame):
                image = frame.to_image().resize(
                    (target_width, target_height), Image.Resampling.LANCZOS
                )
                output_frame = av.VideoFrame.from_image(image)
                output_frame.pts = frame.pts
                output_frame.time_base = frame.time_base
                for packet in output_video.encode(output_frame):
                    destination.mux(packet)
            elif output_audio and isinstance(frame, av.AudioFrame):
                converted = resampler.resample(frame)
                if not isinstance(converted, list):
                    converted = [converted]
                for audio_frame in converted:
                    for packet in output_audio.encode(audio_frame):
                        destination.mux(packet)

        for packet in output_video.encode():
            destination.mux(packet)
        if output_audio:
            for audio_frame in resampler.resample(None):
                for packet in output_audio.encode(audio_frame):
                    destination.mux(packet)
            for packet in output_audio.encode():
                destination.mux(packet)

    print(
        json.dumps(
            {
                "source": str(source_path.resolve()),
                "output": str(destination_path.resolve()),
                "target_resolution": f"{target_width}x{target_height}",
                "elapsed_seconds": round(time.perf_counter() - started, 3),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
