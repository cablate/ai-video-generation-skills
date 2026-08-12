---
name: install-minimax-h3-local
description: Inspect, research, install, verify, launch, operate, and benchmark a local MiniMax-H3 ComfyUI runtime on Windows/NVIDIA, including RTX 50-series and the measured RTX 5080 16GB stack. Use for host fit, official downloads, hashes, launchers, native H3 nodes, UI/API generation, H3 modes, VRAM troubleshooting, optional acceleration isolation, or Motion Context continuation. This skill owns the runtime; use MiniMax's official h3-prompt-writing for current syntax, h3-production-prompt-compiler for production constraints, and video-generation for evaluation, post, and delivery.
---

# Install MiniMax-H3 locally

Deliver a working independent H3 runtime and prove it with decoded media. Server startup alone is not success.

## Three-skill contract

- This skill owns host inspection, installation, model integrity, launch, ComfyUI graph/API operation, runtime benchmarking, and H3-specific continuation nodes.
- MiniMax's official `h3-prompt-writing` owns current mode-specific prompt syntax; install it from `https://github.com/MiniMax-AI/MiniMax-H3` when authorized and absent.
- `h3-production-prompt-compiler` adds shot contracts, forbidden outcomes, anti-leak roles, and QA gates without overriding the official schema.
- `video-generation` owns production planning, experimental records, semantic/audio evaluation, multi-shot assembly, upscaling, captions, lip sync, and delivery.

## Respect scope

- Discussion, diagnosis, and audit are read-only. An install/build request authorizes the in-scope dedicated environment, verification, launch, and minimal proof.
- Community/Facebook sources are research unless posting or messaging is explicitly authorized.
- Preserve unrelated runtimes and stable H3 port 8188. Isolate experimental nodes, commits, and dependency sets on a separate base directory/port.
- Do not change drivers, pagefile, WSL, system CUDA, or system-wide packages without concrete need and authority.
- Researching a second model never authorizes downloading, loading, or generating with it.

## Execute in order

1. Run `scripts/inspect-host.ps1`; record GPU/VRAM/driver/compute capability, RAM, OS, disk, pagefile, current runtimes, and competing GPU processes.
2. Browse current primary sources for ComfyUI, official MiniMax-H3 files, NVIDIA/PyTorch compatibility, and any proposed custom node. Separate upstream facts, creator claims, and inference.
3. Read `references/install-and-verify.md` completely. Choose a credible checkpoint/workflow/launcher for the actual host.
4. Install into a dedicated root, verify the portable archive/runtime and every model artifact, then install the reviewed launcher/workflow.
5. Read `references/runtime-and-benchmark.md` completely. Start hidden with separate logs; verify `/system_stats`, `/object_info`, node classes, and model lists.
6. Queue one minimal baseline, monitor the full job, and decode/validate video and audio. Preserve exact versions, parameters, time, peak VRAM/RAM when available, hashes, and output path.
7. Only after native baseline success, test one optional accelerator at a time in isolation with byte-identical prompt and fixed controls.
8. Read `references/motion-context-chaining.md` completely before any multi-clip latent continuation.

## Verified RTX 5080 route

For the measured Windows 11 / RTX 5080 16GB / 32GB RAM class host, the known-good core route is official NVIDIA portable ComfyUI, official H3 INT8 ConvRot FL2VA diffusion model, Qwen3-VL 32B NVFP4-AWQ encoder, FP16 video VAE, FP32 audio VAE, Dynamic VRAM/offload, one queued job, and the bundled assets. Official R2V additionally requires the separate Ref2VA checkpoint; local matched 6/12/20-step image-role replication exists and selects 12 as the current low-motion review lane, while video/audio roles and close facial identity still need proof. Spectrum v0.2.5 and Turbo v4-600 EMA have isolated local candidate evidence; read the exact boundaries in `references/runtime-and-benchmark.md` before using either.

After `references/install-and-verify.md` passes:

- copy `assets/run_minimax_h3.bat` and `assets/MiniMax-H3-5080-stable.json` as documented;
- optionally add `assets/MiniMax-H3-GameDemo-10s.json` only after the stable proof;
- use `scripts/run-h3-benchmark.ps1` plus the supplied manifest examples for repeatable native H3 runs;
- validate runs with `scripts/validate-h3-benchmark.py`.

Do not default to BF16, `--gpu-only`, `--highvram`, multiple concurrent jobs, Turbo/Sage/Spectrum/cache stacking, or full-size references on 16GB.

## Different GPU or machine

The 5080 assets and timings are evidence, not universal presets. On another GPU/RAM/OS:

1. inspect the real host and browse current official requirements;
2. choose a credible official minimal workflow and checkpoint;
3. generate a launcher with `scripts/new-h3-launcher.ps1` using `-Profile Custom` and only reviewed flags;
4. verify all files before model load;
5. prove the smallest useful render and create new hardware-specific evidence;
6. only then expand duration, resolution, reference count, or custom nodes.

It is correct to report a specific compatibility blocker. Never guess flags from GPU name or VRAM and never present measured 5080 numbers as predictions.

## Completion evidence

Report installation/launcher paths, exact ComfyUI/Python/PyTorch/CUDA/GPU versions, model names and integrity results, workflow mode/dimensions/duration/steps/seed, diffusion and end-to-end time, observed peak resources, decoded media properties, sample path, and unresolved caveats. Include beginner operation: start, open UI, load workflow, set inputs, queue, find output, stop/restart, and troubleshoot.
