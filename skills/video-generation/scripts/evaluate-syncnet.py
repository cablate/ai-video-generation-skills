import argparse
import json
from pathlib import Path

import cv2
import librosa
import numpy as np
import torch
from omegaconf import OmegaConf

from face_detection import FaceAlignment, LandmarksType
from musetalk.data import audio as audio_features
from musetalk.models.syncnet import SyncNet


def read_video(path: Path):
    capture = cv2.VideoCapture(str(path))
    fps = float(capture.get(cv2.CAP_PROP_FPS))
    frames = []
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        frames.append(frame)
    capture.release()
    if not frames or fps <= 0:
        raise RuntimeError(f"Unable to decode {path}")
    return frames, fps


def face_tensors(frames, detector):
    tensors = []
    missing = 0
    previous = None
    for frame in frames:
        detections = detector.get_detections_for_batch(np.asarray([frame]))
        box = detections[0] if detections else None
        if box is None:
            missing += 1
            box = previous
        if box is None:
            raise RuntimeError("Face missing before any valid face box was found")
        previous = box
        x1, y1, x2, y2 = (int(value) for value in box)
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2 + 10)
        crop = cv2.resize(frame[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)
        crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        tensors.append(torch.from_numpy(crop).permute(2, 0, 1).float() / 127.5 - 1.0)
    return tensors, missing


def main():
    parser = argparse.ArgumentParser(
        description="Compare audio/video alignment with the LatentSync SyncNet used by MuseTalk training."
    )
    parser.add_argument("video", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--window-step", type=int, default=8)
    parser.add_argument("--offset-range", type=int, default=8)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    config = OmegaConf.to_container(OmegaConf.load(args.config).model)
    model = SyncNet(config)
    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    model.load_state_dict(checkpoint["state_dict"])
    dtype = torch.float16 if device.type == "cuda" else torch.float32
    model.to(device=device, dtype=dtype).eval()

    frames, fps = read_video(args.video)
    detector = FaceAlignment(LandmarksType._2D, flip_input=False, device=str(device))
    crops, missing = face_tensors(frames, detector)
    waveform, _ = librosa.load(args.audio, sr=16000, mono=True)
    mel = audio_features.melspectrogram(waveform).T

    starts = list(range(0, len(crops) - 15, args.window_step))
    vision = []
    for start in starts:
        vision.append(torch.cat(crops[start : start + 16], dim=0)[:, 128:, :])
    vision = torch.stack(vision).to(device=device, dtype=dtype)
    with torch.inference_mode():
        vision_embeddings = model.get_image_embed(vision)

    scores_by_offset = {}
    with torch.inference_mode():
        for offset in range(-args.offset_range, args.offset_range + 1):
            audio_windows = []
            valid_indices = []
            for index, start in enumerate(starts):
                shifted = start + offset
                mel_start = int(80.0 * shifted / fps)
                mel_end = mel_start + 52
                if mel_start < 0 or mel_end > len(mel):
                    continue
                audio_windows.append(torch.from_numpy(mel[mel_start:mel_end].T).unsqueeze(0))
                valid_indices.append(index)
            if not audio_windows:
                continue
            audio_batch = torch.stack(audio_windows).to(device=device, dtype=dtype)
            audio_embeddings = model.get_audio_embed(audio_batch)
            values = torch.nn.functional.cosine_similarity(
                vision_embeddings[valid_indices], audio_embeddings
            ).float().cpu().numpy()
            scores_by_offset[str(offset)] = {
                "mean": round(float(values.mean()), 6),
                "median": round(float(np.median(values)), 6),
                "minimum": round(float(values.min()), 6),
                "maximum": round(float(values.max()), 6),
                "windows": len(values),
            }

    aligned = scores_by_offset["0"]["mean"]
    best_key = max(scores_by_offset, key=lambda key: scores_by_offset[key]["mean"])
    nonzero = [value["mean"] for key, value in scores_by_offset.items() if key != "0"]
    report = {
        "video": str(args.video.resolve()),
        "audio": str(args.audio.resolve()),
        "checkpoint": str(args.checkpoint.resolve()),
        "frames": len(frames),
        "fps": fps,
        "face_detection_missing_frames": missing,
        "window_frames": 16,
        "window_step_frames": args.window_step,
        "aligned_mean_cosine": aligned,
        "best_offset_frames": int(best_key),
        "best_offset_ms": round(int(best_key) * 1000 / fps, 3),
        "best_mean_cosine": scores_by_offset[best_key]["mean"],
        "aligned_margin_over_nonzero_mean": round(aligned - float(np.mean(nonzero)), 6),
        "scores_by_audio_offset_frames": scores_by_offset,
        "boundary": (
            "SyncNet cosine is a model-specific screening metric, not human perceptual proof. "
            "Compare controlled inputs with identical preprocessing."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
