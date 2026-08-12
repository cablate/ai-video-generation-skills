# Experiment, evaluation, and evidence system

Use this single reference to create comparable records, validate media, score outputs, classify failures, and decide whether a finding may be promoted. The machine-readable authority is `assets/benchmark-record.schema.json`; the canonical distilled evidence is `benchmark-dataset.json`.

## 1. Start with a falsifiable experiment

Write before generation:

- research question and hypothesis;
- one conceptual independent variable;
- fixed controls: model/workflow/version, prompt bytes, seed policy, mode/references, resolution, frames/FPS/duration, sampler/scheduler/steps, and measurement boundary;
- acceptance gates and known failure risks;
- evidence scope and intended promotion level.

Create a record with `scripts/new-experiment-record.py` or `assets/experiment-record-template.json`. Use `null` for unavailable values and `[]` for known-empty lists. Never infer sampler, guidance, model version, RAM peak, or timing from unrelated logs.

## 2. Record shape

The dataset is `{ "schema_version": ..., "records": [...] }`. Each record contains:

- identity: `experiment_id`, `recorded_at`, question, hypothesis;
- classification: `knowledge_scope`, `evidence_level`;
- task: mode and scenario/risk category;
- system: model, graph, runtime, hardware;
- inputs: prompt and image/video/audio/control references;
- parameters: common controls plus open `parameters.model_specific`;
- performance: success, phase/end-to-end timing, VRAM/RAM/GPU, technical error;
- output: path/hash and verified media properties;
- evaluation: applicable 1-5 scores, notes, and actual review methods;
- findings: observations, stable failure codes, conclusion, next step;
- provenance: local source labels and public URLs.

Append completed records with `scripts/append-experiment-record.py`, validate with `scripts/validate-benchmark-dataset.py`, and summarize with `scripts/summarize-benchmarks.py`. Same-seed comparisons support attribution within the controlled pair, not universal rankings. Cross-model comparisons must disclose mismatched native resolution/frame grids/steps/guidance/quantization/conditioning. Compare speed only when measurement boundaries match.

For API-driven remote or isolated ComfyUI, archive the media descriptor from history and fetch through `/view`. Do not assume the runner's project directory is the server's output root. If generation succeeds but post-copy fails, preserve the successful history entry, recover through `/view`, and mark missing telemetry as unavailable or a clearly labelled observed lower bound rather than rerunning or inventing it.

## 3. Evidence levels and scopes

Use exactly these levels: `external_claim`, `understood`, `observation`, `hypothesis`, `locally_reproduced`, `locally_benchmarked`, `cross_model_tested`, `generalized`, `recommended`.

Use one scope: universal hypothesis, model-family, model-specific, workflow-specific, hardware-specific, or external claim. A single H3 result cannot become `generalized`; a successful queue cannot become `recommended`. Promotion requires replicated critical gates and documented failure boundaries.

## 4. Evaluation sequence

1. Technical: complete decode, duration, FPS, frames, dimensions, codecs, audio channels/rate.
2. Dense frames: at least ten evenly spaced images for a five-second clip plus every critical contact/state transition.
3. Full-resolution/crop: inspect faces, hands, object topology, text-safe region, and actual delivery crop.
4. Normal-speed playback: timing, naturalness, flicker/morph, camera mechanism, shimmer, sound semantics, sync, and edit usefulness.
5. Final program: seams, CFR/exact frames, overlays, platform size, loudness and peak after final lossy encode.

Use `scripts/validate-video.py` for technical proof and contact sheets. Use `extract-video-endpoints.py` and `compare-video-endpoints.py` only for bounded endpoint pixel evidence. A contact sheet cannot validate rhythm/audio; a high endpoint SSIM cannot prove a natural middle.

Score each applicable dimension 1-5 and add evidence notes:

| Dimension | 1 | 3 | 5 |
| --- | --- | --- | --- |
| visual/detail/artifacts | unusable | workable defects | clean at delivery size |
| prompt/action adherence | misses core contract | main intent with omissions | all critical gates |
| motion/naturalness | broken or implausible | readable/synthetic | coherent and convincing |
| temporal consistency | severe drift/flicker | limited drift | stable identity/material/topology |
| character/object consistency | anatomy/count/shape fails | minor drift | stable invariants |
| camera/composition | wrong or unusable | approximate/workable | requested geometry and delivery safety |
| physics/contact | broken | readable cheat/ambiguity | credible phases and final state |
| lighting/style | discontinuous/wrong | partial | coherent target fidelity |
| commercial readiness | unusable | normal post required | ready except planned deterministic layers |

Timing and memory are measurements, not aesthetic scores.

## 5. Failure codes

Use the most specific stable code and keep coexisting defects separate.

- Human: `HUMAN.FACE_DEFORMATION`, `HUMAN.HAND_DEFORMATION`, `HUMAN.LIMB_ERROR`, `HUMAN.BODY_PROPORTION`, `HUMAN.IDENTITY_DRIFT`.
- Temporal: `TEMPORAL.FLICKER`, `TEMPORAL.MORPHING`, `TEMPORAL.DISAPPEARANCE`, `TEMPORAL.DUPLICATION`, `TEMPORAL.TEXTURE_DRIFT`.
- Motion: `MOTION.FROZEN`, `MOTION.EXCESSIVE`, `MOTION.ACCELERATION`, `MOTION.SLIDING`, `MOTION.TRAJECTORY`, `MOTION.DURATION_DRIFT`.
- Camera/composition: `CAMERA.UNEXPECTED_ZOOM`, `CAMERA.DRIFT`, `CAMERA.BROKEN_ORBIT`, `CAMERA.MODE_CONFUSION`, `CAMERA.PERSPECTIVE_INCONSISTENCY`, `COMPOSITION.FRAME_WITHIN_FRAME`, `COMPOSITION.DELIVERY_CROP_FAILURE`, `COMPOSITION.SUBJECT_CROP`.
- Physics/object: `PHYSICS.COLLISION`, `PHYSICS.GRAVITY`, `PHYSICS.CONTACT`, `PHYSICS.OBJECT_INTERACTION`, `OBJECT.COUNT_DRIFT`, `OBJECT.TOPOLOGY_DRIFT`.
- Reference: `REFERENCE.ROLE_TIMING`, `REFERENCE.SOURCE_LEAKAGE`, `REFERENCE.MULTIMODAL_CONFLICT`.
- Prompt/environment: `PROMPT.MISSING_SUBJECT`, `PROMPT.IGNORED_ACTION`, `PROMPT.IGNORED_CAMERA`, `PROMPT.STYLE_MISMATCH`, `PROMPT.UNREQUESTED_DETAIL`, `PROMPT.TEXT_OR_LOGO_HALLUCINATION`, `PROMPT.SEMANTIC_SUBSTITUTION`, `ENVIRONMENT.TOPOLOGY_DRIFT`.
- Audio: `AUDIO.MISSING`, `AUDIO.SYNC_ERROR`, `AUDIO.LOUDNESS_OUTLIER`, `AUDIO.REFERENCE_NOT_COPIED`, `AUDIO.LYRICS_NOT_FOLLOWED`, `AUDIO.FORCED_ALIGNMENT_PATHOLOGICAL`, `AUDIO.ARTIFACT`, `AUDIO.DIALOGUE_TEXT_MISMATCH`.
- Technical: `TECHNICAL.OOM`, `TECHNICAL.NODE_ERROR`, `TECHNICAL.CUDA_ERROR`, `TECHNICAL.MODEL_LOAD_FAILURE`, `TECHNICAL.VAE_ERROR`, `TECHNICAL.NAN`, `TECHNICAL.EXTREME_SLOWDOWN`, `TECHNICAL.STALE_CONDITIONING`, `TECHNICAL.REF_AUTOGROW_SERIALIZATION`, `TECHNICAL.CACHE_TRAJECTORY_DRIFT`.

Interpretation rules:

- `MOTION.DURATION_DRIFT`: estimate phase bounds; do not infer from vague speed impression.
- `CAMERA.MODE_CONFUSION`: requested geometric signature is absent or replaced; compare a static control for micro-motion.
- `PHYSICS.OBJECT_INTERACTION`: action is readable but exact seating/latch/fit is unproven.
- Handoff can pass ownership while also failing hand anatomy, person identity/material, and object topology; record every relevant code.
- `REFERENCE.ROLE_TIMING` requires semantic/timing review, not low similarity alone.
- `REFERENCE.SOURCE_LEAKAGE` pre-registers unwanted source semantics; negative wording does not prove selective removal.
- `REFERENCE.MULTIMODAL_CONFLICT` requires a same-seed reference-set A/B.
- `PROMPT.SEMANTIC_SUBSTITUTION` distinguishes an adjacent but wrong mechanism/material from generic blur.
- `ENVIRONMENT.TOPOLOGY_DRIFT` is structural change, not merely low detail.
- `TECHNICAL.CACHE_TRAJECTORY_DRIFT` requires an exact native/cache A/B and retains accompanying semantic codes.

For each failure record trigger, visible symptom, frame/time range, severity, likely mechanism as hypothesis, attempted correction, association/scope, and evidence level. Failed installs/OOMs remain evidence.

## 6. Audio evidence tools

- `summarize-audio-levels.py`: RMS/sample-peak screening.
- `analyze-loudness.py`: LUFS and approximate true peak.
- `compare-audio-waveforms.py`: signal-copy/reuse claim.
- `normalize-video-audio.py`: separate analysis-guided derivative after a delivery target exists.

Stream validity, semantic synchronization, loudness, and peak are four separate gates. Re-measure the final encoded result.

## 7. Public/reproducible evidence boundary

The skill ships distilled structured evidence, not raw video/audio, logs, contact sheets, browser state, caches, environments, or proprietary references. Sanitized placeholders such as `<WORKSPACE_ROOT>` are provenance labels, not recoverable paths. Preserve experiment IDs, versions, inputs/parameters, time/VRAM, media facts, methods, failure codes, conclusions, evidence levels, and public sources.

Build releases from an allowlist and independently validate the stage. Search for absolute user paths, credentials, tokens, cookies, private hosts, personal identifiers, binaries, and unclear-license assets. Local hardlinks may deduplicate immutable media only after hash/dry-run/containment/decode checks; never hardlink mutable Markdown/JSON or rely on hardlinks in Git/ZIP/cloud packages. One local cleanup safely reduced 610 media paths to 281 unique payloads while preserving historical paths, but those media were intentionally excluded from the public skill.
