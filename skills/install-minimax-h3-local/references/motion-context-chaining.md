# H3 Motion Context clip chaining

## Contents

1. Decision boundary
2. Safe installation
3. Graph contract
4. Prompt and clip-index procedure
5. Required validation
6. RTX 5080 local result
7. Promotion and accelerator policy

## 1. Decision boundary

Use H3 Motion Context when a project needs one H3-generated character, scene, camera relationship, visible action, and generated sound to continue across separately sampled clips. Treat it as a workflow-specific continuation candidate, not as proof of exact identity, exact audio reuse, or unlimited chain length.

Do not install it beside MiniMax H3 Motion Director or another pack that patches H3 `PackedLayout` / `MiniMaxH3.extra_conds`. Renaming a second folder does not disable it. Keep one owner of the runtime patch.

## 2. Safe installation

1. Preserve the stable ComfyUI checkout and its 8188 custom-node directory.
2. Resolve the current upstream HEAD and version from `https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context`.
3. Pin a reviewed commit. The locally tested version is `v0.2.0`, commit `c140ae99b8c38f782ebd8564c267b42aacade6a4`.
   Upstream `v0.3.0`, commit `658ba11a13f1c0636239bff1adbbee12385da690`, was released on 2026-08-12. It is not yet locally promoted. Its new `last_frame` passthrough, seam-probe node, and 24-frame audio-context default require a fresh sandbox proof; do not overwrite or relabel the v0.2.0/22-frame evidence below.
4. Run the upstream mock, node, payload, level-step, and freeze self-tests before GPU work.
5. Create a separate ComfyUI base directory with its own `custom_nodes`, input, output, temp, user, and SQLite database. Point `--models-directory` at the verified stable model directory and use another localhost port.
6. Junction or copy exactly one pinned Motion Context checkout into the sandbox `custom_nodes` directory.
7. Launch with the proven H3 arguments: Windows standalone, fast disk, cache none, pinned memory disabled, and 1.5GB reserved VRAM.
8. Confirm all four node IDs through `/object_info`: `MiniMaxH3MotionContext`, `MiniMaxH3MotionContextTrim`, `MiniMaxH3MotionContextSaveLatent`, and `MiniMaxH3MotionContextLoadLatent`.
9. Keep the stable server running. Unload its resident models through `/free` before a candidate render when VRAM is tight; do not edit or stop the stable checkout.

The public skill intentionally ships the graph contract and distilled evidence, not the original experiment workspace, raw media, or host-specific launcher. Recreate the sandbox from the steps above, save its launcher and expanded API graph under a new local project directory, and record the pinned commit, port, model directory, node IDs, prompt IDs, and output hashes before the first GPU run. Do not depend on an unavailable `workflow-lab` path or an unshipped project script.

## 3. Graph contract

Start from a proven expanded H3 API graph. Reset undeclared `first_frame`, `last_frame`, image, video, audio, mask, and reference inputs before each T2VA case.

Clip 1:

```text
MiniMaxH3ImageToVideo output 0 -> BasicGuider conditioning
MiniMaxH3ImageToVideo output 1 -> SamplerCustomAdvanced latent_image
SamplerCustomAdvanced output -> video/audio VAE decode
SamplerCustomAdvanced output -> H3 Motion Context Save Latent, clip_index 1
decoded IMAGE + AUDIO -> H3 Motion Context Trim, trim_frames 0, fps 24, match_tail true
Trim outputs -> Create Video -> Save Video
Trim audio -> Save Audio FLAC diagnostic branch
```

Clip 2 and later:

```text
H3 Motion Context Load Latent, clip_index N-1 -> Motion Context context_latent
MiniMaxH3ImageToVideo outputs -> Motion Context conditioning/latent inputs
video VAE -> Motion Context vae
Motion Context conditioning -> BasicGuider
Motion Context trim_frames -> Motion Context Trim
Sampler output -> Save Latent, clip_index N
raw decoded audio -> Save Audio FLAC untrimmed diagnostic branch
Trim outputs -> delivered video and delivered FLAC
```

Use the sampler's paired audiovisual latent. Do not use stock Save/Load Latent and do not decode the Motion Context Load Latent output directly. The tested settings are `context_length="22"`, `audio_context_length=22`, paired `context_latent`, `match_tail=true`, 24 fps, and unchanged resolution throughout the chain.

The repeated 22-frame head is about 0.9167 seconds. A 124-frame first clip plus a 124-frame second render therefore delivers 124 + 102 = 226 frames, about 9.4167 seconds at 24 fps. This is a 10-second-class chain, not exact ten seconds. Do not claim exact duration unless the later render length is separately tested and adjusted.

## 4. Prompt and clip-index procedure

Use valid H3 three-field prompts. Preserve subject age/adult status, appearance, clothing, object count, room geometry, lighting, framing, camera mode, action phase, motion direction, tempo, timbre, and ambience at the opening of every continuation prompt.

Open the next prompt with an airlock: hold the exact closing setup while continuing small natural motion. Do not introduce a contradictory cast, location, shot size, or action at time zero. Budget the repeated head into prompt timecodes. A two-second prompt hold leaves about 1.08 delivered seconds after a 22-frame trim.

Use fixed indexed slots. To generate clip 2 from clip 1, Load index 1 and Save index 2. A retry reloads slot 1 and overwrites slot 2. Do not use index 0/newest for work that may be rerolled, because a rejected attempt can become its own next context.

## 5. Required validation

Validate more than queue completion:

- media duration, dimensions, frames, FPS, codecs, channels, and 32 kHz sample rate;
- the 22-frame decoded overlap between clip A's tail and untrimmed clip B's head;
- the delivered frame pair at the join and nearby adjacent-frame controls;
- full playback or dense frame review for identity, object count, hand/anatomy, camera, motion direction, and scene topology;
- freeze detection on the untrimmed pinned head and final chain;
- audio phase/correlation with the upstream seam probe;
- broadband and room-tone level step with the upstream level-step tool;
- LUFS, sample peak, and approximate true peak before delivery.

Save the raw decoded audio as FLAC. The upstream `seam_probe.py` and `level_step.py` currently call Python `wave.open`, despite README examples naming FLAC. Convert FLAC losslessly to 16- or 32-bit PCM WAV before running those tools. Do not use an MP4/AAC round trip for phase timing: it locally added an apparent approximately 17ms offset that disappeared with lossless audio.

Treat overlap SSIM as pixel evidence only. It does not prove natural motion, exact identity, or acceptable audio.

## 6. RTX 5080 local result

Local stack: stable ComfyUI `b1693ec`, H3 INT8 convrot diffusion model, NVFP4/AWQ text encoder, video FP16 VAE, audio FP32 VAE, RTX 5080 16GB, 864x480, 124 frames, 24 fps, native 20 steps, `res_multistep` plus `simple`, BasicGuider, no LoRA, no Spectrum, no Sage, no cache.

Scenario: one clearly adult fictional woman percussionist, one conga, locked medium-wide brick-studio shot, continuous hand-drum pattern. Evidence level: `locally_benchmarked`, workflow- and hardware-specific.

- Cold/full clip 1: 198.56s, 15,182 MiB observed whole-GPU peak.
- First context clip 2: 172.34s, 15,180 MiB.
- Warm FLAC-instrumented rerun: clip 1 125.11s / 15,424 MiB; context clip 2 163.92s / 15,472 MiB.
- Final chain: 226 frames, 9.4167s, 864x480, H.264, AAC stereo, 32 kHz.
- Overlap replication across two clip-2 seeds: mean global-luma SSIM 0.991947 and 0.992036; minimum 0.989749-0.989876.
- Delivered seam global-luma SSIM: 0.960058 and 0.963801. Seam MAE was about 1.86-1.93 times the nearby adjacent-pair median, but dense visual review retained the same person, clothes, one drum, room, lights, framing, and continuous hand motion.
- Freeze detector: no freeze in either untrimmed pinned head; head motion was 1.08-1.13 times each clip median.
- Lossless seed-1 audio: lag near 0ms after AAC was removed, mean correlation 0.745, lag residual RMS 4.75ms. The upstream tool classified it as partial resemblance, not phase-locked continuation.
- Delivered lossless seed-1 level step passed: broadband 0.176 and floor 0.107.
- Second seed also produced only partial audio resemblance: mean correlation 0.751; broadband passed at 0.045 but room-tone floor was marginal at 0.350.
- Native/sample delivery audio can exceed safe headroom. The first chain screening measured about +0.54 dBTP after AAC assembly. Normalize or attenuate a separate delivery derivative and re-measure it.
- A locally verified derivative rebuilt audio from the delivered FLAC branches, applied a fixed -3 dB gain before a single AAC encode, and measured -20.72 LUFS with approximately -2.75 dBTP. Keep the unchanged native assembly as evidence and label the attenuated file as delivery.

Conclusion: promote the visual latent chain as a strong local continuation candidate. Do not claim exact or reliably seamless audio. Use a deterministic approved audio bed, a short masked/crossfaded seam treatment, or a fresh-chain cut at a natural transition when exact sound matters.

## 7. Promotion and accelerator policy

Keep the node isolated while its exact-audio claim remains unproven on this host. Do not add it to stable 8188 by default.

Do not stack FirstBlockCache, Spectrum, Turbo, or an attention replacement into the first Motion Context proof. FirstBlockCache Safe already changes H3 visual trajectory and audio in same-seed local tests. Because the native Motion Context audio gate failed across two seeds, a stacked cache comparison was intentionally not run; it would confound the failure and could compound audio degradation.

If the project accepts generated ambience rather than exact audio, a future visual-speed experiment may compare native versus FirstBlockCache Safe in a separate sandbox. Hold prompts, seeds, steps, clip indices, context settings, resolution, and measurement boundaries constant, and repeat the full visual/audio gate. Never promote it from speed alone.
