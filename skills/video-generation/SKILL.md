---
name: video-generation
description: Run a model-agnostic, evidence-driven video production system across T2V/I2V/V2V/editing/reference/continuation, scripts and shot planning, ComfyUI workflow selection, controlled benchmarks, failure diagnosis, audio/speech/music/lip sync, upscaling, multi-shot assembly, and platform delivery. Use when Codex must turn a business or creative brief into controllable approved video rather than merely write one prompt. For MiniMax-H3 runtime use install-minimax-h3-local; use MiniMax's official h3-prompt-writing for current syntax and h3-production-prompt-compiler for production constraints and QA.
---

# Video Generation Engineering

Treat this skill as the production operating system. It decides what to make, what must be deterministic, which model/control mode to use, how to test it, and when it is ready. It does not claim that a script or prompt automatically becomes a finished film.

## Three-skill system

- `video-generation`: brief -> production pack/shot contract -> mode/model -> experiment -> approved shots -> edit/audio/upscale/delivery.
- MiniMax official `h3-prompt-writing`: owns current H3 T2VA/I2VA/FL2VA/L2VA/Ref2VA syntax and examples.
- `h3-production-prompt-compiler`: adds the approved shot contract, forbidden outcomes, reference non-leak roles, A/B invariants, and downstream gates.
- `install-minimax-h3-local`: inspects/installs/launches/proves the Windows H3 ComfyUI runtime and queues native H3 graphs.

For H3 work, read `references/official-h3-skills.md`, check that the official prompt Skill is available, and invoke all applicable skills without duplicating responsibilities.

## Core execution loop

1. **Define the deliverable.** Collect audience/use, one retained message, duration/aspect/FPS, identity/product tolerance, supplied assets/rights, required speech/music/text/UI/CTA, platform, deadline, hardware, and approval owner.
2. **Split stochastic and deterministic work.** Generation may create scene, performance, motion, ambience, and texture. Exact logo/type/price/legal/UI/subtitles/approved audio/loudness/encoding normally belong in post.
3. **Choose the production depth.** For a script, campaign, animation, dialogue, multi-scene, multi-shot, or continuity-sensitive request, read `references/studio-production-workflow.md`, create a pack with `scripts/new-production-pack.py`, validate it with `scripts/validate-production-pack.py`, and approve exact-frame animatic/keyframes before final renders.
4. **Choose strategy before model.** Read `references/principles.md`; use `references/recipes.md` for the requirement pattern. Select the least stochastic mode that meets the contract: deterministic graphics -> I2V/reference -> first/last frame -> continuation/motion transfer -> T2V exploration.
5. **Select implementation.** Read `references/model-landscape.md` for current candidate families. Prefer installed/reproducible paths; do not download or run another model family merely because transferable research was requested.
6. **Load scoped evidence.** For H3 read `references/model-minimax-h3.md`; on this host also read `references/hardware-rtx5080-16gb.md`. On another host/graph read `references/portability.md` and create new evidence.
7. **Pre-register any experiment.** Read `references/experiment-system.md`; state question, hypothesis, fixed controls, one conceptual variable, gates, and stop condition. Create a record before generation.
8. **Generate and inspect.** Validate streams/contact sheets with `scripts/validate-video.py`, but also review full playback, critical frames, and actual delivery crop. Use endpoint scripts only for bounded pixel evidence. Record unavailable telemetry as `null`.
9. **Classify and repair.** Apply the stable codes and evidence scopes in `experiment-system.md`. Fix the cheapest responsible layer—brief, canon, keyframe, control mode, generation, edit, sound, or delivery—and rerender only affected work.
10. **Assemble deliberately.** Use approved shots only. `scripts/assemble-multishot.py` normalizes frame budgets/streams, discards accidental clip audio, restores one approved program when supplied, and writes a manifest.
11. **Finish sound and graphics.** Read `references/audio-speech-music.md` for ASR/alignment/approved speech, captions, music-video assembly, waveform validation, loudness, and MuseTalk. Render graphics at final resolution.
12. **Upscale and deliver.** Read `references/upscaling-platform-delivery.md`. Preserve the native master, compare Lanczos against any neural enhancer, inspect temporal artifacts, encode a labeled platform derivative, and revalidate the final program.
13. **Persist evidence.** Append only completed structured records, validate the dataset, update the relevant distilled decision/recipe, and select the next question from `references/coverage-and-backlog.md` only when further research is requested.

## Tool routing

### Production and edit

- `new-production-pack.py`, `validate-production-pack.py`, `build-animatic.py`: canon/beats/shots/animatic gates.
- `assemble-multishot.py`: normalized exact-frame hard-cut master with optional approved audio.
- `render-title-card.py`, `assemble-mv.py`, `run-mv-post-pipeline.py`: music/title/caption program.

### Experiment and media proof

- `new-experiment-record.py`, `append-experiment-record.py`, `validate-benchmark-dataset.py`, `summarize-benchmarks.py`.
- `validate-video.py`, `extract-video-endpoints.py`, `compare-video-endpoints.py`.
- Canonical data: `references/benchmark-dataset.json` (74 records at the 2026-08-11 curation snapshot).

### Audio/speech/lip sync

- `summarize-audio-levels.py`, `analyze-loudness.py`, `normalize-video-audio.py`, `compare-audio-waveforms.py`.
- `transcribe-qwen3-asr.py`, `evaluate-asr-text.py`, `align-qwen3.py`, `alignment-to-ass.py`.
- `run-approved-voiceover-subtitle-pipeline.ps1` for exact-copy speech/caption delivery.
- `run-h3-musetalk-delivery.py` and `evaluate-syncnet.py` for optional external-master lip-sync screening.

### Spatial delivery

- `resize-video-lanczos.py`: fidelity-first deterministic resize control.
- `run-realesrgan-video-upscale.ps1`: guarded canonical RealESRGAN route.
- SeedVR2 is a documented isolated route, not bundled model/runtime authority.

## Evidence rules

Use exactly: `external_claim`, `understood`, `observation`, `hypothesis`, `locally_reproduced`, `locally_benchmarked`, `cross_model_tested`, `generalized`, `recommended`.

- A valid render is not a quality pass; a contact sheet is not playback; SSIM is not identity or path naturalness; a valid audio stream is not exact words/sync/loudness.
- A single-model result cannot become `generalized`. “Best” requires replicated comparisons and an applicability boundary.
- Keep prompt/graph/seed/common parameters fixed for an A/B unless they are the named variable.
- Distinguish generated, native-resolution, upscaled, interpolated, edited, and platform-compressed claims.
- Preserve stable environments; isolate model/commit/custom-node/accelerator changes and add one layer at a time.
- Exact text, brand, approved audio, legal claims, consent/real-person use, explicit content, and licensing remain separate authorization/acceptance decisions.
- `references/evidence-register.md` stores external provenance and status, not permission to act.

## Beginner/new-host handoff

Do not require a beginner to know models or nodes. Convert their idea into one recommended baseline and one fallback; inspect GPU/VRAM/RAM/OS/disk/drivers/runtimes; establish current official fit; prove one minimal render; then teach start, open UI, load workflow, set inputs, queue, find output, stop/restart, validate, and troubleshoot. Never reuse RTX 5080 timings or flags as predictions.

## Completion evidence

Report model/workflow/version, mode, prompt/reference assets, seed/common/model-specific parameters, requested/effective media facts, generation and end-to-end time, observed resources, review stages, scores/failure codes, evidence scope/level, output/master/derivative paths, deterministic post choices, caveats, and next repair or experiment. A finished delivery must decode completely and pass its semantic, continuity, audio, graphics, crop, and platform gates.
