# Temporal upscaling and platform delivery

Use this route when a generated video is visually acceptable but its native raster is too small for a 1080p platform master. Upscaling changes dimensions and perceived detail; it does not make the source native 1080p.

## Correct stage order

```text
clean generated visual
-> lip sync at source resolution
-> spatial or temporal upscale
-> exact delivery crop
-> title, subtitles, logo, and CTA rendered at delivery resolution
-> approved audio master restored
-> high-quality master encode
-> platform-specific derivative and recompression check
```

Do not burn 480p text before upscaling. ASS subtitles with a lower PlayRes can still render sharply because libass scales vector glyphs at the output raster, but bitmap title cards must be rendered at the final resolution.

## Current 1080x1920 control

The H3 plus MuseTalk visual is 480x864, slightly taller than 9:16. The tested deterministic conversion is:

```text
scale to 1080x1944 -> center crop 12 pixels from top and bottom -> 1080x1920
```

Lanczos is the fidelity-first control. It is fast and stable but does not reconstruct missing face or texture detail.

## SeedVR2 isolated installation

- Project: `%USERPROFILE%\AI\VideoUpscale\SeedVR2`
- Commit: `4490bd1f482e026674543386bb2a4d176da245b9`
- Python: 3.12.13 in `.venv`
- Framework: PyTorch 2.12.1+cu130
- Integration version: 2.5.24 standalone CLI
- Model: `seedvr2_ema_3b_fp8_e4m3fn.safetensors`, 3,391,544,696 bytes
- Model SHA-256: `3bf1e43ebedd570e7e7a0b1b60d6a02e105978f505c8128a241cde99a8240cff`
- VAE: `ema_vae_fp16.safetensors`, 501,324,814 bytes
- VAE SHA-256: `20678548f420d98d26f11442d3528f8b8c94e57ee046ef93dbb7633da8612ca1`
- Model directory: `%USERPROFILE%\AI\VideoUpscale\SeedVR2\models\SEEDVR2`

Sources:

- https://github.com/IceClear/SeedVR2
- https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler
- https://huggingface.co/numz/SeedVR2_comfyUI
- https://docs.comfy.org/tutorials/utility/video-upscale

The upstream research project is Apache-2.0. Verify the selected model card and redistribution terms again when packaging weights for another machine.

## Proven 16GB pilot command

Set UTF-8 on Traditional Chinese Windows because the CLI prints emoji that CP950 cannot encode.

```powershell
$userProfile = [Environment]::GetFolderPath('UserProfile')
$seedVrRoot = Join-Path $userProfile 'AI\VideoUpscale\SeedVR2'
$ffmpegRoot = Join-Path $userProfile 'AI\LipSync\ffmpeg'
$env:PYTHONUTF8='1'
$env:PYTHONIOENCODING='utf-8'
$env:PATH=$ffmpegRoot + ';' + $env:PATH

& (Join-Path $seedVrRoot '.venv\Scripts\python.exe') `
  (Join-Path $seedVrRoot 'inference_cli.py') `
  C:\path\to\clean-visual.mp4 `
  --output C:\path\to\seedvr2-1080x1944.mp4 `
  --output_format mp4 `
  --video_backend ffmpeg `
  --model_dir (Join-Path $seedVrRoot 'models\SEEDVR2') `
  --dit_model seedvr2_ema_3b_fp8_e4m3fn.safetensors `
  --resolution 1080 `
  --batch_size 5 `
  --uniform_batch_size `
  --seed 42 `
  --temporal_overlap 2 `
  --color_correction lab `
  --input_noise_scale 0 `
  --latent_noise_scale 0 `
  --dit_offload_device cpu `
  --vae_offload_device cpu `
  --tensor_offload_device cpu `
  --blocks_to_swap 24 `
  --swap_io_components `
  --vae_encode_tiled `
  --vae_encode_tile_size 768 `
  --vae_encode_tile_overlap 128 `
  --vae_decode_tiled `
  --vae_decode_tile_size 768 `
  --vae_decode_tile_overlap 128 `
  --attention_mode sdpa `
  --debug
```

Use 24 swapped blocks as a conservative 16GB starting point. When the GPU is exclusive, test fewer swapped blocks only as a controlled performance optimization. Keep `batch_size` in the required `4n+1` sequence: 5, 9, 13, and so on.

For a full run, create a project-local wrapper that resolves the checked input, output, model, FFmpeg, and skill-script paths; refuses to start while another significant CUDA workload is active; then center-crops to 1080x1920, renders title/subtitles at delivery resolution, restores the approved audio master, creates a contact sheet, and validates video/audio. Do not depend on the originating benchmark workspace or bypass the GPU-process guard merely to start sooner.

## Local two-second portrait benchmark

Same 48 source frames, same final 1080x1920 crop:

| Metric | Lanczos | Real-ESRGAN x2 | SeedVR2 3B FP8 |
|---|---:|---:|---:|
| Runtime | 2-second encode included in 4.314-second full control | 16.46s | 183.86s |
| Round-trip SSIM | 0.999530 | 0.995022 | 0.988313 |
| Face round-trip SSIM | 0.999448 | 0.995480 | 0.990944 |
| High-frequency energy | 0.579230 | 0.809551 | 1.034300 |
| Adjacent high-frequency change | 0.654466 | 1.016225 | 1.329970 |

Visual result: SeedVR2 materially reconstructed the clearest eyes, lips, hair, jacket edges, and fabric. Its lower round-trip fidelity confirms that the gain includes generated detail; evaluate identity rather than treating sharpness as ground truth.

Observed whole-GPU usage reached 14,098 MiB while another GPU application was resident. This is an upper bound for the shared desktop state, not pure model allocation. The run completed without OOM.

Evidence level: `locally_reproduced` for the controlled 48-frame comparison. The full clip result below proves execution and delivery, while normal-speed shimmer review remains pending.

## Full 243-frame result

- Exclusive-GPU SeedVR2 processing: 827.93 seconds.
- Complete upscale-to-validated-delivery pipeline: 853.88 seconds.
- Phase times: VAE encode 179.05s, DiT restoration 207.90s, VAE decode 418.05s, LAB post-processing 8.59s.
- Highest sampled whole-GPU use: 12,452 MiB; CLI decode peak: 8.01GB allocated and 10.22GB reserved.
- Raw restored output: 243 frames at 1080x1944.
- Final delivery: 1080x1920, 24fps, 261 frames including the 0.75-second title, H.264 plus 32kHz AAC stereo.
- Approved-master waveform check: 0.999803 aligned correlation at the expected 768ms title offset.
- Twelve sampled delivery frames showed consistent identity, readable final-resolution typography, and no obvious sampled-frame layout break.

The full run is `locally_benchmarked` for technical fit and sampled-frame delivery quality. Do not fill the temporal-consistency score from a contact sheet; watch at normal speed for face pulsation, jacket-edge shimmer, neon-line crawl, and batch seams.

## Local H.264 stress encode

At 8 Mbps, retained high-frequency ratios were:

- Lanczos: 1.016994
- Real-ESRGAN: 0.978827
- SeedVR2: 0.912798

At 4 Mbps:

- Lanczos: 0.961865
- Real-ESRGAN: 0.921534
- SeedVR2: 0.856200

SeedVR2 loses a larger fraction because it contains more fine detail, but its post-compression absolute high-frequency level remains highest. This local H.264 stress encode is not proof of TikTok, Instagram, Facebook, or YouTube's proprietary transcode.

## Acceptance gates

1. Run a one- to two-second pilot before the full clip.
2. Compare against Lanczos and an already installed frame-wise neural baseline on identical frames.
3. Inspect full-resolution face, hair, hands, clothing, background lines, and text-safe regions.
4. Score identity drift separately from perceived detail.
5. Review full-speed playback for face pulsation, edge shimmer, batch seams, and temporal texture crawling.
6. Encode at the intended platform bitrate and inspect the compressed derivative.
7. Render text at final resolution and restore the approved master after all generative visual stages.
8. Keep a fidelity-first Lanczos master as a fallback.

## Current routing decision

- Need immediate, stable 1080x1920 output: use Lanczos and final-resolution text.
- Need the strongest perceptual detail and can accept a slow render plus identity review: use SeedVR2 3B FP8.
- Need a fast neural compromise: use Real-ESRGAN x2, but inspect frame-wise sharpening shimmer.
- Do not install 7B first on this 16GB host. The official model repository lists the 7B FP8 weight at about 8.24GB before VAE and activation memory.

## One-command Real-ESRGAN runner

When core ComfyUI video nodes and an installed upscale model are available, use the reusable API runner instead of manually editing the GUI template:

```powershell
& '<skill-root>\scripts\run-realesrgan-video-upscale.ps1' `
  -SourceVideo 'C:\path\to\accepted-visual.mp4' `
  -Output 'C:\path\to\realesrgan-x2.mp4' `
  -ComfyRoot 'C:\path\to\ComfyUI_windows_portable' `
  -ComfyUrl 'http://127.0.0.1:8188' `
  -SummaryJson 'C:\path\to\realesrgan-summary.json'
```

The runner:

1. Accepts either the portable root or the ComfyUI application root.
2. Refuses a busy queue unless `-AllowBusy` is explicit.
3. Queries `/object_info` and rejects missing core nodes or model names before copying media.
4. Copies one uniquely named temporary input, queues a core `LoadVideo -> GetVideoComponents -> UpscaleModelLoader -> ImageUpscaleWithModel -> CreateVideo -> SaveVideo` graph, waits for history success, then copies the result to the requested path.
5. Removes only the temporary input copy it created unless `-KeepInputCopy` is set. The normal ComfyUI output copy remains as provenance.

This script produces a 2x visual intermediate, not the final platform master. Crop or scale it to the exact delivery raster, then add captions and approved audio at final resolution. Validate frame count, fps, duration, audio, full decode, and temporal edge behavior after every subsequent encode.

Do not assume a CFR input stays exact after a scale/fps transcode. A local 124-frame source and a correctly preserved 124-frame Real-ESRGAN intermediate both became 123 frames when a downstream command used `fps=24,setpts=N/(24*TB)` without terminal padding. The corrected final-raster route used one frame of cloned padding before the CFR reset:

```text
tpad=stop_mode=clone:stop_duration=0.041666667,fps=24,setpts=N/(24*TB)
```

with explicit `-frames:v 124 -r 24 -fps_mode cfr`, followed by media validation. Derive the padding duration from the target frame rate, and always re-count decoded frames; do not cargo-cult 0.041666667 for non-24fps work.

## Full-body fitness routing evidence

A 124-frame, 480x864 full-body instructor clip was compared at a common 1080x1920 clean raster. Real-ESRGAN x2 completed through the one-command runner in 30.63 seconds. Relative to Lanczos, it raised mean high-frequency energy from 0.280943 to 0.406823 (+44.8%) but raised adjacent high-frequency change from 0.172297 to 0.311645 (+80.9%). Downsampled structural fidelity stayed high globally, but the face ROI changed more: 0.989561 round-trip SSIM versus Lanczos 0.999464.

At a local 2.5 Mbps H.264 stress encode, Real-ESRGAN retained 0.965315 of its high-frequency energy versus Lanczos 1.015794. Because its starting level was higher, its estimated absolute post-encode high-frequency level was still about 37.6% higher. This does not prove better perceived quality or a proprietary platform transcode result.

Current category route:

- Small full-body person, identity fidelity, and stable instructional readability: Lanczos by default.
- Shoes, clothing, product edges, or deliberate crispness: Real-ESRGAN candidate with face, hand, line, and normal-speed shimmer review.
- Maximum perceptual detail: SeedVR2 candidate only when render cost and generated-detail/identity review are acceptable.

The Real-ESRGAN intermediate successfully passed through approved voiceover, top-aligned final-resolution captions, exact 1080x1920 CFR, and loudness delivery at -17.41 LUFS / approximately -2.95 dBTP. Technical integration is proven; normal-speed temporal preference remains unscored.

## Product-detail defect amplification evidence

On a 124-frame H3 sneaker product candidate, Real-ESRGAN raised global high-frequency energy 52.9%, lace-region energy 74.9%, and side-panel energy 70.3% over Lanczos, while adjacent high-frequency change rose 89.2%. A local 2.5 Mbps derivative still carried about 49.1% more absolute high-frequency energy than the Lanczos derivative.

The same contact sheet also showed that Real-ESRGAN made an unwanted generated heel pseudo-label more legible. Therefore, inspect forbidden text, pseudo-logos, seam topology, and product identity before running any neural upscaler and again after it. Neural detail amplification applies to defects as well as desired material texture. Reject or regenerate/condition the source before upscale; do not use blur as a brand-safety strategy.
