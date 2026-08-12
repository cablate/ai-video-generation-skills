---
name: h3-prompt-writing
description: Compile a request into the exact MiniMax H3 prompt structure for T2VA, I2VA, FL2VA, L2VA, or Ref2VA. Use for H3 field schemas, keyframe alignment, reference labels and retention roles, shot/camera/speaker notation, dialogue, soundscape, and prompt validation. This skill writes the model-specific prompt; use video-generation for the surrounding production, experiment, edit, and delivery workflow.
---

# H3 Prompt Writing

Turn an approved shot requirement into a syntactically valid, reviewable H3 prompt. This is the prompt compiler in the three-skill system:

- `video-generation` decides what must be produced, how it will be controlled, tested, assembled, and delivered.
- `h3-prompt-writing` expresses one approved H3 shot in the exact mode-specific language and schema.
- `install-minimax-h3-local` supplies and proves the local H3 runtime that queues the prompt.

## Workflow

1. Obtain the shot contract: duration, aspect, subject and scene invariants, action phases, camera mechanism, audio intent, references, and forbidden outcomes. If these are not defined, use `video-generation` first.
2. Select exactly one mode:
   - T2VA for a timeline created from text.
   - I2VA when the supplied image must be the first frame.
   - FL2VA when both endpoints matter.
   - L2VA when only the landing frame matters.
   - Ref2VA for role-based image, video, or audio references.
3. Read `references/h3-prompt-spec.md` completely. Follow its mode schema and shared notation; do not improvise field names or order.
4. Write one causal action with observable phases and a held payoff when the shot must be reliable. State counts, ownership, topology, and camera geometry as visible contracts rather than adjectives.
5. Validate duration, shot times, labels, speaker IDs, original-language dialogue/text, audio categories, and unresolved references before returning the prompt.

## Output rules

- Return only the selected mode's complete prompt unless the user asks for commentary.
- Write prompt sections in English; preserve dialogue, lyrics, and visible text in their original language.
- Never promise exact timing, identity, contact physics, camera geometry, text, dialogue, or copied audio from wording alone. These are downstream QA gates.
- In Ref2VA, state both what each reference supplies and what pixels, scene objects, topology, camera, style, or audio it must not leak.
- A role label describes intent, not a deterministic keyframe lock. More references can conflict; draft a same-seed simpler-reference control when attribution matters.
- For a controlled native/cache/attention/step A/B, keep the prompt byte-identical. Prompt rewriting is a separate experimental variable.

## Completion check

Confirm: correct mode and fields, legal timestamps, complete labels, stable speaker IDs, one language tag per vocal event, sound in the correct layer, explicit end state, no invented source content, and no claim that prompt compliance has already been generated or verified.
