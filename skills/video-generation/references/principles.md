# Model-agnostic video generation principles

## Contents

1. Knowledge classification
2. Requirement decomposition
3. Prompt construction
4. Temporal and motion design
5. Camera and composition
6. Conditioning modes
7. Resolution and delivery
8. Experiment discipline

## 1. Knowledge classification

Classify before writing:

- **Model-agnostic hypothesis:** plausible across models, but state tested models.
- **Model-family:** tied to architecture, training objective, conditioning, quantization, or workflow family.
- **Model-specific:** syntax, parameter, node, bug, resolution, or recommendation tied to a named version.
- **Workflow-specific:** behavior produced by node graph, preprocessing, sampler chain, or post-process.
- **Hardware-specific:** measured on a named GPU/RAM/runtime.
- **External claim:** sourced but not locally reproduced.

## 2. Requirement decomposition

Extract: subject identity, object count, state, action, interaction, environment, camera relationship, lighting, style, sound, aspect ratio, duration, final deliverable, and post-production tolerance.

Resolve conflicts before prompting. A five-second clip cannot reliably carry many dependent physical actions, multiple camera moves, dialogue, product claims, and a stable final packshot simultaneously.

## 3. Prompt construction

Anchor invariants early: identity, clothing, geometry, materials, position, lighting, camera relationship, and object count. Then express one observable causal path: initial state → action → visible state change → held result.

Describe synchronized sound near the visible event. Separate ambience and non-diegetic music when the model supports audio prompting.

Use negative instructions to target likely failures, not to override an overloaded positive request. Add exact text, logo, UI, prices, captions, and CTA in post unless locally benchmarked otherwise.

Record both a generic semantic representation and the model-specific prompt syntax when they differ.

## 4. Temporal and motion design

- Prefer readable state changes over micro-actions.
- Reserve enough frames for contact, response, and a held payoff.
- Treat each dependent action as temporal load. If adherence matters, reduce actions, lengthen duration, or split clips.
- Distinguish object motion, character motion, environmental motion, and camera motion.
- Evaluate acceleration, contact, trajectory, sliding, morphing, duplication, and disappearance across time—not from a hero frame.

## 5. Camera and composition

State camera motion as type, meaningful amplitude, and speed. Describe what the motion reveals or tracks. Keep camera and subject motion separable during controlled tests.

Generate native delivery aspect ratios when possible. Crop-safe wording is a hypothesis until the actual delivery crop is inspected. Do not request a vertical frame inside a horizontal frame unless pillarboxing is intended.

## 6. Conditioning modes

- **T2V:** fastest ideation and generic scenes; identity and exact product geometry are inferred.
- **I2V:** anchor approved composition, identity, or product; budget extra runtime/VRAM and test motion freedom.
- **First/last-frame:** constrain endpoints; evaluate the path, not only endpoint similarity.
- **V2V/editing:** preserve source motion or structure; record strength, masks, control signals, and deviation.
- **Reference/multi-frame:** separate subject, style, motion, camera, and audio references when supported.

Do not assume the same conditioning semantics across model families.

## 7. Resolution and delivery

Resolution, frames, FPS, and duration jointly determine compute and temporal density. Record requested and effective values separately.

Upscaling changes delivery dimensions and perceived detail; it does not recover native ground truth. Compare neural enhancement against a fidelity-first resize. Inspect full-resolution crops and playback for edge shimmer. Record interpolation as a separate stage.

## 8. Experiment discipline

Write a research question and falsifiable hypothesis first. Hold model, workflow, seed, duration, resolution, steps, and references constant unless they are the tested variable. Use replicated or cross-seed tests for important claims.

Persist the record even when generation fails. Failure data is part of the benchmark.
