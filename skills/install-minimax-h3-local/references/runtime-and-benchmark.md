# H3 runtime operation and benchmarking

This is the single operator reference after installation. It covers start/stop, UI/API proof, H3 mode wiring, step routing, repeatable runs, and optional optimization boundaries. Production planning and delivery tools live in `video-generation`; current prompt syntax comes from MiniMax's official `h3-prompt-writing`, with production constraints from `h3-production-prompt-compiler`.

## 1. Current proven routes

| Route | Purpose | Boundary |
| --- | --- | --- |
| stable H3 on `127.0.0.1:8188` | final, fast review, preview, T2VA/I2VA/FL2VA/L2VA | pinned proven FL2VA checkpoint and assets; do not install experiments here first |
| official Ref2VA route | character/style/motion/camera/voice reference generation | requires the separate verified Ref2VA diffusion checkpoint; do not infer it from node availability |
| Motion Context sandbox on a separate port, locally 8193 | two-clip paired audiovisual latent continuation | isolated custom nodes/base/database; read `motion-context-chaining.md` |
| post-production in `video-generation` | deterministic audio, captions, assembly, upscale, validation | does not change the H3 baseline |

Recommended native step lanes on the measured 5080 host:

- 6-8: disposable or low-risk concept preview after semantic review.
- 12: balanced fast review and many compact one-action candidates.
- 16-20: identity/detail-sensitive refinement and final candidate QA; 20 is the comparison baseline, not a semantic guarantee.
- 28: non-default; local tests cost more without reliable dialogue, topology, or action repair.

Lower steps reduce denoising time but do not reliably reduce peak VRAM. Keep one job queued and close games/other CUDA workloads. At 864x480/approximately 5.17 seconds, common local timings were about 55.5/85.8/126-131 seconds for 6/12/20 steps, while full-job peaks remained roughly 14.6-15.6GB and could occur during VAE decode.

## 2. Start, inspect, and stop

Start the bundled launcher from the portable root, or run it hidden for automation with stdout/stderr redirected to separate logs. The measured flags are:

```text
--windows-standalone-build --fast-disk --cache-none --disable-pinned-memory --reserve-vram 1.5
```

Do not infer that these flags fit another machine. The local pinned-memory A/B was decoded-output exact but time-neutral at 0.4MP, so stable 8188 retains `--disable-pinned-memory` on the 32GB host.

Verify before queueing:

```powershell
$stats = Invoke-RestMethod http://127.0.0.1:8188/system_stats
$objects = Invoke-RestMethod http://127.0.0.1:8188/object_info
```

Require the intended GPU/PyTorch/CUDA, available VRAM, ComfyUI/frontend versions, native H3 node classes, and exact core model filenames. For R2V, additionally require `minimax_h3_ref2va_pruned_int8_convrot.safetensors` and confirm the loader selects it. Logs should show CUDA-backed operations, Dynamic VRAM, and offload. Query `/queue` before exclusive jobs. Stop by terminating the exact portable Python process or its known launcher; do not kill unrelated Python/ComfyUI processes by name alone.

## 3. First UI proof

1. Open `http://127.0.0.1:8188` and choose Workflows.
2. Load `MiniMax-H3-5080-stable.json`.
3. Confirm the graph uses the official files and 864x480, 124 frames, 24fps, 20 steps for the first measured proof.
4. Insert a valid H3 three-field prompt from MiniMax's official `h3-prompt-writing`, then apply `h3-production-prompt-compiler` constraints; keep optional image/video/audio/reference conditioning empty.
5. Queue exactly once. Watch the server log and full GPU/RAM behavior through decode.
6. Locate the result under the configured ComfyUI output folder.
7. Decode and validate duration, dimensions, frames, FPS, codecs, stereo channel layout, and sample rate. Playback/semantic review is a separate gate.

The bundled UI workflow contains frontend subgraphs. The first proof should use UI/browser control. API automation requires the actual expanded graph captured from a successfully queued workflow; a frontend workflow JSON is not necessarily a queueable API prompt.

### Current official template comparison (2026-08-11)

The official `Comfy-Org/workflow_templates` checkout at commit `757d7245c9cec341a03b6b9c051a738c63810c23` uses the same core generation chain as the local stable graph: FL2VA or Ref2VA loader, Qwen3-VL encoder, video/audio VAEs, `res_multistep`, `simple`, 20 steps, BasicGuider, advanced sampler, decode, CreateVideo, and SaveVideo. Its useful fixed-workflow improvements are operational rather than a hidden quality boost:

- a Resolution Selector rounded to multiples of 32;
- a duration expression that maps requested seconds to the H3 frame grid;
- a reusable subgraph exposing only beginner-facing inputs for T2V/I2V;
- embedded official model metadata so ComfyUI can identify required downloads;
- a separate R2V template whose loader explicitly selects the Ref2VA checkpoint.

Adopt these as UI/error-prevention patterns. Do not claim the official template raises generative quality by itself, and do not copy its sample prompt as a universal prompt standard. Keep the exact expanded API graph for automation and evidence.

## 4. H3 mode wiring and control rules

Reset every undeclared first/last frame, image, mask, reference image/video/audio, and reference-video-audio input before each case. Stale conditioning silently invalidates comparisons.

- T2VA: no visual anchor.
- I2VA: place a clean approved first frame in ComfyUI `input`; it establishes the opening, not the complete path.
- Local football control evidence makes that boundary concrete: at matched 12 steps, a clean one-player/one-ball/one-goal I2VA first frame prevented the spare-ball duplication seen in T2VA and produced clearer net response, but later introduced colored training cones absent from the anchor. Inspect every new object class across the whole clip. The I2VA run took 165.40s/15,661MiB and reached only 2,277.2MiB minimum free system RAM versus T2VA 94.22s/15,621MiB and 5,992.5MiB free; keep the 32GB host exclusive and do not infer a universal timing ratio from this ordered pair.
- FL2VA: first and last anchors constrain endpoints; score both endpoint similarity and the entire path.
- L2VA: last anchor constrains landing; compare natural opening/path separately from final similarity.
- Ref2VA: load the separate official Ref2VA checkpoint and use the native reference node. Dynamic autogrow API inputs are nested maps such as `ref_images.ref_image_0`, `ref_videos.ref_video_0`, `ref_video_audios.ref_video_audio_0`, and `ref_audios.ref_audio_0`; a flat key can pass validation yet fail at runtime. Official limits are 9 images, 3 videos, and 3 standalone audio inputs. Use `ref_image_size=match` first on 16GB; `max` keeps larger references for stronger identity pressure but costs time/resources.

Historical warning: local 2026-08-08/09 ReferenceToVideo-node experiments selected FL2VA weights. Preserve them as compatibility-route observations only; they do not validate official Ref2VA checkpoint quality. Re-run the important cases after the official checkpoint is verified.

Local official-route evidence (2026-08-11): `minimax_h3_ref2va_pruned_int8_convrot.safetensors` was verified at 20,970,379,616 bytes and SHA-256 `9255f52b6677845ad238f20dfaafa94727053694127ab7f255c048f0f9365779`, selected in the archived loader graph, and completed matched 6/12/20-step image-reference generations through the native node on RTX 5080 16GB. Times were 63.80/94.28/138.89 seconds. Twelve and twenty steps removed an unrequested rooftop fixture present at six while preserving the adult/outfit, new scene, broad lateral move, arm extension, and final stance. Twenty showed no obvious dense-frame advantage sufficient to justify 47.3% more time than twelve, so use 12 as this low-motion image-role review lane and 20 only for a specific unresolved detail gate. Facial identity, exact action count, and human-approved audio remain unproven; video/audio-role replication is still required.

Reference labels and prompt timing are not deterministic locks. Add one reference only for a distinct necessary invariant. A local redundant second lamp state did not improve the one-picture control. A video+audio reference transferred visual rhythm but did not copy the waveform (`r=0.364` locally); exact/contractual audio requires deterministic muxing and validation. A poor motion source can transfer clutter/topology defects, and adding an image to video conditioning can conflict and remove the desired object. Always test the simplest plausible conditioning control.

## 5. API automation

An expanded queue graph must contain all node inputs and links in API format. Archive it with the result. Before POST:

1. query `/object_info/<node-class>` and obtain current input types/options;
2. select exact DynamicCombo option values from API metadata rather than translated UI labels;
3. serialize UTF-8 JSON;
4. POST `{"prompt": graph, "client_id": "..."}` to `/prompt`;
5. reject non-empty `node_errors`;
6. poll `/history/<prompt_id>` and archive status, outputs, timing, and graph;
7. retrieve generated media through `/view?filename=...&subfolder=...&type=...` when the runner and ComfyUI server do not share an output root. Do not reconstruct a server filesystem path from a project-local assumption.

Do not hard-code a localized middle-dot/CJK display string through PowerShell; transport conversion can produce `?` and `value_not_in_list`. Prefer machine-readable values or a stable semantic prefix only when no identifier exists.

## 6. Repeatable manifest benchmark

Use `scripts/run-h3-benchmark.ps1` with a JSON manifest based on:

- `assets/h3-commercial-starter-manifest.json`
- `assets/h3-aspect-complexity-manifest.json`
- `assets/h3-i2va-product-manifest.json`

Each case should state research question, risk domain, prompt, mode, seed, resolution, frame count/FPS, steps, sampler/scheduler, references, declared invariants, forbidden outcomes, and inspection mode. For I2VA set `first_frame_file` to an approved PNG under ComfyUI `input`. Set `inspection_mode` to `center_9x16_crop` only when screening the actual central portrait crop of a landscape master.

Then run `scripts/validate-h3-benchmark.py` to create media validation records and aspect-preserving dense contact sheets. Keep duration and steps as top-level manifest fields where the runner expects them. Preserve raw run data/media outside the skill; append distilled evidence to the `video-generation` benchmark dataset.

Controlled A/B rules:

- freeze prompt bytes, graph, seed policy, dimensions, duration, sampler, scheduler, and conditioning;
- change one conceptual variable;
- record full-job time and peak, not only sampling;
- decode all outputs, inspect full playback/dense contact phases, and separate semantic, topology, camera, audio, and delivery gates;
- use `null` for unavailable telemetry rather than estimates.

The runner blocks known heavy GPU processes by default. Extend `-HeavyGpuProcessNames` for host-specific games/renderers; use `-AllowConcurrentGpuApp` only when shared-load measurement is the experiment itself. This guard is intentionally separate from `nvidia-smi` because Windows WDDM may list many desktop processes with unavailable per-process VRAM.

## 7. Prompt and shot patterns that survived local testing

- One causal action plus a held payoff is easier to judge and often more reliable than a chain of story beats.
- A five-second game-demo shot should show one readable mechanic: stable third-person framing, threat telegraph, input-like response, impact/result, return-to-control pose. Keep it gameplay, not cinematic trailer prose.
- For 10 seconds at 24fps, the tested H3 class uses 243 frames (10.125 seconds). Confirm the actual graph/output rather than assuming exactly 10.00.
- Native portrait avoids deterministic crop loss but is not universally better; verify the real 9:16 frame. Landscape-first needs an explicit central safe zone and review of the actual crop.
- Image conditioning improved a one-hurdle topology problem more than adding T2VA steps, but no mode made contact physics guaranteed.
- Camera names are requests, not geometry. Pan/push/tilt/tracking were more observable than optical zoom or subtle handheld in local prompt-only tests. Score path, scale, parallax/revealed surfaces, and competing mechanisms.
- For exact logos, UI, subtitles, dialogue, music, CTA, and contractual audio, generate/approve the visual and add deterministic post elements through `video-generation`.

## 8. Optional optimization policy

Keep stable 8188 untouched. Pin and inspect source, dependencies, network/API-key behavior, persistence, and graph patches; run upstream tests; use an isolated base/input/output/temp/user/database/port; then compare against native with identical prompt/seed/graph parameters.

Local decisions:

- FirstBlockCache commit `725973c3`: Safe saved 29.3-36.3% at native 20 steps in two cases but changed trajectory/audio and was not a monotonic VRAM win. Optional same-seed-QA candidate, not lossless/default. Fast lost late particle density in one case.
- Official H3 VAE streaming commit `2a68ce3`: decoded/byte exact in tested 5s/15s 0.4MP controls but time and sampled peak were neutral. Compatibility proof, not a 0.4MP optimization.
- Pinned memory: decoded exact and time-neutral locally; stable disabled policy remains.
- Higher native 1152x640: one 12-step case fit but cost 123.48% more than 864x480 and did not prove sharper after common-size normalization. Pixel count alone is not useful detail.
- Prompt-helper nodes: a local Direct strict node yielded decoded-identical output to native frontend. It can improve schema/wiring ergonomics, not the model's generative quality. Keep a second independent validator; a helper once omitted a required section.
- Optimization Suite commit `de62f42` was isolated against ComfyUI `2a68ce3` on the official FL2VA pruned INT8 ConvRot route. Its `H3 NVFP4 Fused MLP` failed closed because Triton was absent; more importantly, upstream's exact-speed evidence used Python 3.12/PyTorch 2.10/Triton 3.6 and a third-party NVFP4 diffusion checkpoint, so it is not a drop-in lossless optimization for this official INT8 baseline. The compatible `H3 Fused Kernels` `auto + accurate` PyTorch fallback preserved the exact latent hash, decoded RGB frames, and decoded PCM audio, but denoise time increased 0.88%, steady per-step time increased 1.62%, whole-GPU peak increased 829MiB, and profiler peak allocation increased 161MiB. Reject that fallback for stable 8188; testing the full NVFP4/Triton path requires a separate checkpoint/runtime provenance and quality baseline.
- Spectrum v0.2.5 commit `4b9a7d1` on ComfyUI `2a68ce3`: two same-seed 864x480/124-frame/20-step cases reproduced 25.6% and 26.8% full-job savings. Both used 12 actual and 8 forecast transformer steps plus a 20-step transformer-free replay with zero fallback and a 1,894.8 MiB system-RAM archive. The high-motion vault changed peak VRAM by +603 MiB and both arms failed strict contact; the low-motion pottery case changed peak by -155 MiB and both arms passed broad one-person/one-bowl/one-wheel/two-hand/final-release dense-frame gates. Audio correlations were 0.690 and 0.547, not identical. This cross-domain replication supports an optional same-seed-QA accelerator, not lossless, low-memory, physical repair, or stable-default claims. Human playback/audio and identity/longer-clip replication remain.
- Turbo node 1.2.3 commit `55fee864` with `minimax_h3_turbo_v4_step600_ema.safetensors` (779,849,816 bytes; SHA-256 `5f3a626cd72c93a8b9318d6760c510bc5092d2ab13aaba1f932c5bab07a416d3`) completed pinned ComfyUI `2a68ce3` T2VA cases at 6 steps in 60.05 seconds for pottery and 61.89 seconds for fast football, versus native-20 at 126.03 and 130.09 seconds. Both are 52.4% full-job reductions, and the LoRA canary showed `BypassForwardHook` active on all six forwards. Football dense frames kept the main kick-to-goal event readable without an obvious Turbo-only gross trail; impact and goal-arrival audio energy aligned with visual timing. Both football arms hallucinated extra balls and did not prove net deformation. Turbo football peaked at 15,222MiB versus native 14,739MiB, audio correlation was 0.018, and temporal/saturation diagnostics were higher. Promote only as an isolated pinned T2VA 6-step preview/candidate with per-clip QA. Upstream issue #17 reports a newer-nightly compatibility break; Ref2VA+standalone-audio, identity-sensitive, long-clip and 4-step cases remain open.

ComfyUI source-checkout isolation note: a newer source tree can start against an older portable site-packages directory yet fail only when a quantized model loads. The local `2a68ce3` checkout required `comfy-kitchen 0.2.28` and `comfy-aimdo 0.4.13`; portable 0.30.0 supplied 0.2.26/0.4.11. Install required packages into a sandbox-only target directory and prepend it in the source-checkout bootstrap. Do not update the stable embedded environment merely to satisfy an experimental server.

Do not stack cache, Turbo/W4A8, Sage/Sol-Attn/Spectrum, prompt rewriting, and a new ComfyUI commit in one comparison. Promote only a quality-adjusted win with version and applicability boundaries.

### 2026-08-12 upstream refresh

- ComfyUI v0.32.0 now contains H3 VAE chunked I/O (`2a68ce3`), `VAEDecodeTiled` NestedTensor handling (`6233790c`), and a transformer attention peak-memory fix (`62b3c94b`). The VAE path was already locally decode-compatible but neutral at 0.4MP; the other two are upstream-only. Validate them in an isolated v0.32.0 checkout on a 15-second or near-native-canvas case before changing stable 8188.
- Spectrum v0.2.6 (`1a8930d6`) adds native ER-SDE support to ordinary forecasting and default offline replay. Upstream reports a real H3 run and a four-version ComfyUI matrix; replay fails closed when custom stateful noise callables are present. Keep v0.2.5 as the local evidence pin until matched ER-SDE A/B testing measures full-job time, peak, dense-frame quality, playback, and audio.
- Motion Context v0.3.0 (`658ba11a`) preserves final-frame anchors, adds an in-graph seam probe, and defaults `audio_context_length` to 24. Test it as a new workflow version; never mix its 24-frame trim math with the local v0.2.0/22-frame chain records.
- The Comfy-Org weight README updated on 2026-08-09: the NVFP4 text encoder is not restricted to Blackwell, INT8 ConvRot is preferred when PyTorch with CUDA 13.0 is available, and FP8 scaled is a fallback. This is official selection guidance, not proof that another GPU has enough VRAM or reproduces 5080 performance.

## 9. Post-generation handoff

Use the canonical `video-generation` tools rather than duplicated runtime copies:

- `extract-video-endpoints.py` for first/last anchors;
- `resize-video-lanczos.py` for deterministic fidelity-first resizing;
- `run-realesrgan-video-upscale.ps1` for the canonical RealESRGAN route;
- `validate-video.py`, audio analyzers, assembly, approved speech/captions, MuseTalk, and platform delivery as routed by that skill.

Upscale only after the native master passes semantic/temporal review. Preserve the native master, audio, frame count/FPS/aspect, validate the derivative, and inspect normal-speed playback plus full-resolution crops for shimmer and hallucinated detail.
