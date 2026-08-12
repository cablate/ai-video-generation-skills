#!/usr/bin/env python3
"""Create a person-only semantic motion reference from a video.

The output intentionally discards source pixels and audio. It uses torchvision's
pretrained LRASPP MobileNet V3 Large person class and renders a flat silhouette
on a neutral background so reference generation receives motion rather than
source-scene color or texture.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import av
import numpy as np
import torch
from PIL import Image
from scipy import ndimage
from torchvision.models.segmentation import (
    LRASPP_MobileNet_V3_Large_Weights,
    lraspp_mobilenet_v3_large,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--threshold", type=float, default=0.45)
    parser.add_argument("--close", type=int, default=7)
    parser.add_argument("--dilate", type=int, default=1)
    args = parser.parse_args()

    weights = LRASPP_MobileNet_V3_Large_Weights.DEFAULT
    model = lraspp_mobilenet_v3_large(weights=weights).eval()
    preprocess = weights.transforms()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with av.open(str(args.input)) as source:
        stream = source.streams.video[0]
        fps = float(stream.average_rate or 24)
        width, height = stream.width, stream.height
        output = av.open(str(args.output), mode="w")
        out_stream = output.add_stream("libx264", rate=fps)
        out_stream.width = width
        out_stream.height = height
        out_stream.pix_fmt = "yuv420p"
        out_stream.options = {"crf": "16", "preset": "medium"}

        for frame in source.decode(stream):
            image = frame.to_image().convert("RGB")
            tensor = preprocess(image).unsqueeze(0).to(device)
            with torch.inference_mode():
                logits = model(tensor)["out"][0]
                probability = logits.softmax(0)[15].detach().cpu().numpy()
            mask = probability >= args.threshold
            if args.close > 1:
                mask = ndimage.binary_closing(mask, iterations=args.close)
            if args.dilate > 0:
                mask = ndimage.binary_dilation(mask, iterations=args.dilate)
            resized = Image.fromarray(mask.astype(np.uint8) * 255).resize(
                (width, height), Image.Resampling.BILINEAR
            )
            mask = np.asarray(resized) >= 128

            yy = np.linspace(0, 1, height, dtype=np.float32)[:, None]
            background = np.empty((height, width, 3), dtype=np.uint8)
            background[:, :, 0] = 224 - (18 * yy).astype(np.uint8)
            background[:, :, 1] = 226 - (16 * yy).astype(np.uint8)
            background[:, :, 2] = 230 - (14 * yy).astype(np.uint8)
            background[mask] = np.array([24, 43, 67], dtype=np.uint8)
            ground = int(height * 0.82)
            background[max(0, ground - 1):ground + 1, :] = np.array([150, 153, 158], dtype=np.uint8)

            out_frame = av.VideoFrame.from_ndarray(background, format="rgb24")
            for packet in out_stream.encode(out_frame):
                output.mux(packet)

        for packet in out_stream.encode():
            output.mux(packet)
        output.close()


if __name__ == "__main__":
    main()
