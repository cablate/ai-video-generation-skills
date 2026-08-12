# MiniMax-H3 distilled model record

This is the decision document for the locally tested H3 family. It intentionally avoids repeating the 74 structured records in `benchmark-dataset.json`; use the dataset when exact experiment parameters or chronology are needed. Runtime/install/API details live in `install-minimax-h3-local`; current syntax comes from MiniMax's official `h3-prompt-writing`, production constraints from `h3-production-prompt-compiler`, and measured 5080 resources from `hardware-rtx5080-16gb.md`.

## Proven implementation

- `minimax_h3_fl2va_pruned_int8_convrot.safetensors`
- `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`
- FP16 video VAE and FP32 audio VAE
- Native ComfyUI H3 nodes, BasicGuider, `res_multistep` + `simple`, no CFG/LoRA in baseline
- Common proof: 0.4MP, 124 frames, 24fps, one job; model/runtime/hardware details in the hardware/install references

Evidence below is model/workflow/hardware-scoped unless explicitly marked otherwise.

## 2026-08-11 Ref2VA evidence correction

Official ComfyUI documentation assigns R2V/Ref2VA to `minimax_h3_ref2va_pruned_int8_convrot.safetensors`, a separate checkpoint from the FL2VA weights used for T2VA/I2VA/FL2VA/L2VA. The 13 earlier local records carrying a Ref2VA task/node label used `minimax_h3_fl2va_pruned_int8_convrot.safetensors` with `MiniMaxH3ReferenceToVideo`.

Keep those records unchanged as historical workflow evidence, but scope every conclusion to **FL2VA weights through the ReferenceToVideo compatibility route**. They establish API nesting failures, reference-role behavior, waveform non-copy, and output-specific observations for that exact graph; they do not establish official Ref2VA checkpoint quality.

The separate official checkpoint was downloaded, hash-verified, visibly selected in an archived graph, and minimally reproduced on 2026-08-11 (`20260811-h3-official-ref2va-checkpoint-proof`). A 6-step single-image role case retained broad athlete/outfit cues, replaced the hall/rail with a rooftop, and decoded valid video/stereo audio in 63.8 seconds. This closes the install/route gap only. It does not yet promote facial identity fidelity, exact reference roles, video/audio reference behavior, or 12/20-step production quality.

## Step routing: time/detail, not semantic or memory switch

| Tier | Use | Do not assume |
| --- | --- | --- |
| 6-8 | disposable preview after category-specific semantic gate; compact single-subject, wide/simple events, 2D, simple cloth/placement/fluid can survive | low VRAM, exact dialogue, clean topology/contact, stable pseudo-text rejection |
| 12 | balanced review/default seed search; broadly retained accepted events while saving about 32% versus 20 | universal final quality or exact camera/physics |
| 16-20 | refine an already accepted concept; identity/detail-sensitive candidate; 20 is native comparison baseline | that more steps repair an ignored camera, wrong hurdle, wrong product silhouette, dialogue, or multimodal conflict |
| 28 | exceptional controlled test only | monotonic gain; local curves cost 31-38% more without reliable repair |

Local 6/12/20 curves commonly measured about 55.5/85.8/126-131 seconds at 0.4MP. Peak VRAM remained non-monotonic. Event compactness and topology/identity/contact load predicted low-step tolerance better than raw motion speed.

Replicated boundaries:

- Fox/fur, wide city traffic counts/paths, and 2D anime remained watchable at six; twelve recovered more fur/line/background detail. Particles/native audio remained weak or inconsistent.
- Pan, physical push, tilt, and tracking could read at six; optical zoom failed at all tiers, and subtle handheld was indistinguishable from generative drift even at twenty.
- Wide two-person crossing passed at six, but close handoff developed glove-like hand/material/identity drift; begin close ownership transfer at twelve.
- One-owner rigid placement passed at six, showing that interaction-graph density, not proximity alone, caused the handoff boundary. Precision flush fit remained unproven at all tiers.
- Cloth gust/settle passed at six; multi-object collision kept causal order but six introduced seed-fragile overlays/foreground artifacts. Begin clean collision review at twelve and replicate seeds.
- A landscape at six developed structural mountain-ridge drift; twelve was the balanced topology tier.
- One static full-body squat and one compact viscous pour passed at six in single seeds, but audio/palette/detail differed. Keep them preview lanes pending replication.

## Select conditioning by what must be controlled

| Mode | Strongest use | Required separate gate |
| --- | --- | --- |
| T2VA | exploration, generic scenes, broad motion/style | identity/product geometry and exact endpoints are inferred |
| I2VA | approved opening, product/subject/composition anchor | motion freedom, drift, runtime/headroom |
| FL2VA | both endpoints and a plausible continuous interpolation | opening/landing similarity plus middle path/contact/duration |
| L2VA | contractual landing with flexible opening | final similarity does not prove intended approach/action |
| Official Ref2VA image | semantic identity/material/action/pose roles under new scene/state | separate Ref2VA checkpoint 6/12/20-step replication; 12 is the measured low-motion review lane, but facial identity/action count still need closer evidence |
| Official Ref2VA video | pacing/motion/temporal structure | separate Ref2VA checkpoint proof; source defects/background/audio can transfer |
| Official Ref2VA audio | generative voice/music/beat reference | separate Ref2VA checkpoint proof; exact signal/words/lyrics still require testing |

Local controls below use FL2VA weights through the ReferenceToVideo compatibility route unless a later item explicitly names the official Ref2VA checkpoint:

- I2VA improved same-seed generic product composition/silhouette but cost more. Real merchandise still requires an approved actual product image and pseudo-text/product-panel gates.
- A matched football T2VA-12/I2VA-12 control showed the practical value and limit of a clean first frame. T2VA placed multiple spare balls at the goal from frame zero; I2VA kept exactly one football, readable right-foot contact/flight, and clearer net deformation/recovery. I2VA still introduced colored training cones absent from the anchor and explicitly prohibited, so it is an opening topology constraint, not a whole-clip object lock. It took 165.40s versus 94.22s in the ordered run, peaked within 40MiB of T2VA, and left only 2,277MiB free system RAM. Prefer clean I2VA when object count is contractual, then dense-frame every unrequested object class; do not call the timing delta universal without order replication.
- FL2VA gameplay endpoints reached roughly 0.985/0.989 SSIM with a continuous path. L2VA reached about 0.988 on the same landing faster in one pair but weakened the diagonal dodge.
- L2VA product/contact finals reached about 0.999 SSIM with readable compact middle actions, showing last-only control can support a causal path; it still needs full review.
- Conditioned I2VA/FL2VA/L2VA at six improved one-hurdle topology over T2VA 20, but none guaranteed clean no-contact physics. Conditioning was a better intervention than more T2VA steps, not a complete solution.
- One Ref2VA lamp identity image preserved geometry/material across a new press/on-state. A redundant lit-state second image did not prove improvement. Add references only for distinct necessary invariants.
- Ref2VA dynamic API inputs require nested maps. Flat image keys can validate then fail execution.
- Image role labels did not become deterministic timed keyframes. A clean midpoint improved the pose but six Ref2VA cases still failed strict hurdle timing/contact; twelve was the cost-quality review tier.
- A short motion reference improved pacing over image-only roles but transferred source clutter and missing topology. A person-only semantic motion source removed literal leakage and produced one strict pass in two seeds; combining a midpoint image deleted the bar in both seeds. Always A/B simplest reference sets.
- A separately verified clean source obstacle still did not guarantee downstream shoe/bar separation. Source acceptance is necessary evidence, not output control.

## Camera and aspect decisions

- Generate native target aspect when direct delivery is known. Native 480x864 avoided bars/inset and preserved a complete gameplay mechanic; the same-seed landscape center crop preserved stronger lateral action but became 270x480 and clipped outer elements. Native portrait is not automatically more dynamic—review actual mechanism/crop.
- Camera words are approximate. A requested 35-degree arc mainly became pullback/reframing; a static control still drifted. Score trajectory, subject centroid/scale, depth parallax, revealed surfaces, and forbidden competing mechanisms.
- Broad prompt-only camera paths can be previewed at low steps. Exact optical zoom should be deterministic crop/scale or stronger conditioning. Handheld texture needs an exact static control and preferably motion/deterministic post.

## Interaction/topology decisions

- Write exact counts, phases, and held payoff. Score semantic completion separately from anatomy/material, topology, precision mechanics, and audio.
- Shared-grip/two-identity transfer is harder than one-owner placement. A correct ownership sequence can coexist with hand deformation and material identity change.
- Higher steps do not monotonically repair topology. Twelve-step seed search followed by twenty-step refinement of a strict passer was more efficient in the hurdle line; twenty preserved the pass but did not repair hallucinated equipment or stretched duration.
- Reference motion is not selective. Curate its motion, background, topology, contact, and audio policy as if it were an output.
- Causal density alone did not select safe steps: two-, three-, and four-block chains all retained order/count, while six-step cleanliness failed on some seeds non-monotonically.
- Fluid, cloth, particles, weather, and landscape topology require different gates; do not classify all as “motion quality.”

## Commercial and multi-shot lessons

- One observable action plus a held payoff outperformed overloaded short action chains.
- A game-demo shot reads as gameplay when it shows telegraph -> input-like player response -> impact/result -> return to control in stable third-person composition. A verified 243-frame case delivered about 10.125 seconds; it is not exactly 10.00.
- For a 15-second service/event ad, separately accepted arrival/demo/applause visuals plus approved exact narration were stronger than one dense generation. Native clip audio was rejected for inconsistent loudness/headroom.
- Generic sneaker T2VA retained gross concept but failed requested panel topology and invented logo-like detail at both six/twelve. Neural upscale sharpened the defect. Product identity must pass before upscale.
- Abstract brand motion produced a usable clean visual source but violated near-silent audio and only partially protected title-safe space. Deliver visual-only with deterministic graphics after safe-area validation.

## Audio and speech boundary

- Valid H3 audio varied widely in loudness; visual success and audio acceptance are independent.
- Native Mandarin dialogue/lyrics failed exact ASR across tested steps and reference routes. A valid vocal stream or visible mouth does not prove requested words.
- Reference-video paired audio and explicit `fully_copy` prompts produced different waveforms. Exact/approved audio requires deterministic mux and waveform validation.
- Forced alignment can be pathological on singing; screen token durations and use supplied/manual timing when required.
- The locally proven exact-copy production route is approved external audio, ASR text QA, optional MuseTalk, final-resolution titles/captions, one deterministic assembly, and re-measurement. See `audio-speech-music.md`.

## Upscale and resolution boundary

- Lanczos is the fidelity-first control. RealESRGAN x2 increased edge/high-frequency detail but also temporal high-frequency change and could sharpen pseudo-text or product errors.
- SeedVR2 3B FP8 produced the strongest face/fabric detail in one performer case but reconstructed more content and required a long isolated pass; normal-speed shimmer/face-pulsation review remains required.
- Upscaled 1080p is not native 1080p. A 1152x640 native pilot cost 123.48% more than 864x480 and did not prove greater normalized useful detail. Separate VAE reconstruction, native resolution, codec, deterministic/neural upscale, and platform recompression tests.

## Acceleration and continuation

- FirstBlockCache Safe saved 29.3-36.3% in two native 20-step cases while changing visual/audio trajectory; optional same-seed-QA candidate, not lossless or low-VRAM. Fast lost particle density in one case.
- Official H3 VAE streaming and enabled pinned memory were pixel/decoded exact but time/peak neutral in the tested 0.4MP envelope; do not update stable runtime solely from those results.
- A strict prompt-helper node yielded decoded-identical output to native frontend. It reduced schema/wiring risk, not generative quality; keep independent validation and protect external-provider keys.
- Optimization Suite `de62f42` did not produce a usable direct acceleration for the official INT8 ConvRot baseline. The upstream NVFP4 Fused MLP path depends on Triton and a third-party NVFP4 diffusion checkpoint, unlike the local official model. Its generic Fused Kernels `auto + accurate` PyTorch fallback was locally exact at latent, decoded-video, and decoded-audio level, but denoise was 0.88% slower and whole-GPU peak was 829MiB higher. Keep it out of stable production; any NVFP4/Triton study is a separate model/runtime experiment, not a node-only A/B.
- Motion Context v0.2.0 produced strong visual overlap and coherent two-clip continuity across two seeds, but lossless audio correlation remained only about 0.745/0.751. Treat it as visual continuation, preserve raw diagnostics, use fixed accepted indices, and design exact sound separately.

Current external candidates, not yet promoted locally:

- ComfyUI v0.32.0 includes three H3-relevant upstream changes after the local pinned baseline: chunked H3 VAE I/O (`2a68ce3`) with reported long-video memory reduction and identical decoded pixels, a NestedTensor fix for `VAEDecodeTiled` (`6233790c`), and a transformer attention peak-memory fix (`62b3c94b`). Only the first was locally compatibility-tested, where the 0.4MP envelope was time/peak neutral. Treat v0.32.0 as a sandbox upgrade candidate; compare native 15-second and near-native-canvas cases before changing stable 8188.
- Spectrum v0.2.6 (`1a8930d6`, released 2026-08-12) adds exact native `er_sde` recognition to ordinary forecasting and default offline smoothing replay. Upstream reports a real H3 run, 116 CPU tests with three CUDA skips, and a four-ComfyUI-version matrix. Custom `noise_sampler` or `noise_scaler` disables replay to one native pass. This extends sampler compatibility, not proven quality or speed on this host; keep local promotion at v0.2.5 until an isolated Euler-vs-ER-SDE and native-vs-Spectrum A/B passes.
- Motion Context v0.3.0 (`658ba11a`, released 2026-08-12) preserves final-frame anchors through continuation chains, adds an in-graph seam probe, changes the default audio context from 22 to 24 frames, and repairs Windows test paths. The local evidence remains v0.2.0 with 22 frames, so do not silently reinterpret those measurements. Test v0.3.0 in a new sandbox with one exact last-frame target, 22-vs-24 audio context, two seeds, the built-in probe, and the existing lossless external diagnostics.

- Turbo v4-600 EMA now has two pinned local T2VA domains. Node 1.2.3/Turbo-6 cut low-motion pottery from native-20 126.03s to 60.05s and fast football contact from 130.09s to 61.89s: both are 52.4% full-job reductions with verified active-LoRA canaries. The football case preserved a readable approach, right-foot contact, main-ball flight, goal entry and event-aligned impact/goal audio peaks without an obvious Turbo-only gross trail or limb failure. Both football arms nevertheless hallucinated extra training balls and did not prove net bow/rebound; Turbo used 15,222MiB versus native 14,739MiB, had higher temporal/saturation diagnostics, and audio correlation was only 0.018. Promote only as a pinned isolated T2VA 6-step preview/candidate lane with per-clip dense-frame, playback and audio QA. It is not lossless, low-memory or a production default; newer-nightly compatibility, Ref2VA, identity-sensitive work, long clips and 4-step remain open. Do not stack it in the first comparison.
- Spectrum v0.2.5 now reproduced 25.6% and 26.8% full-job savings across a high-motion vault and a low-motion pottery case by using 12 actual plus 8 forecast transformer evaluations and a 20-step transformer-free replay. The pottery candidate independently passed broad one-person/one-bowl/one-wheel/two-hand/final-release dense-frame gates, whereas both vault arms failed strict contact. Peak delta changed from +603MiB to -155MiB, and audio correlations were 0.690/0.547. Optional same-seed-QA accelerator only; not lossless, not low-VRAM, not a physics repair, and not stable default pending human playback/audio plus identity/longer-clip replication.
- MAINodes Motion Lab is a targeted second-pass repair for burst-motion smear. It retimes/holds fast regions, partially re-denoises from the source latent, then recovers the original FPS. Use only after a keeper clip exhibits this exact defect; it is an expensive corrective V2V pass and can alter choreography/background timing. Upstream additions from 2026-08-09 onward include alpha manual/editor targeting, segment crop/splice with video/audio crossfades, split-LoRA pass 1, and combined upscale/de-rope paths. The author labels these interfaces alpha and reports only narrow measured examples; treat the reported 0.4-to-1.5MP detail/time result and segment speedups as experiment hypotheses, not local quality facts.

## Promotion boundary

Transfer candidates—not generalized facts—include native aspect preference, one-action/held-payoff design, I2V product anchoring, deliberate audio mastering, and temporal review of neural upscale. W4A8/Turbo/Sage/Sol-Attn/Spectrum and cross-model conclusions remain unpromoted until controlled local proof. A request for transferable research does not authorize installing a second model.
