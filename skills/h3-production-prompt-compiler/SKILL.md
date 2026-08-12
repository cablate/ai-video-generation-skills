---
name: h3-production-prompt-compiler
description: Strengthen an approved MiniMax H3 T2VA, I2VA, FL2VA, L2VA, or Ref2VA prompt with production contracts, forbidden outcomes, reference anti-leak roles, causal action phases, A/B invariants, and downstream QA gates. Use after or alongside MiniMax's official h3-prompt-writing skill; this skill does not replace the official current H3 schema. Use video-generation for the surrounding production and install-minimax-h3-local for runtime operation.
---

# H3 Production Prompt Compiler

Turn an approved shot requirement into a reviewable H3 production prompt without competing with MiniMax's official schema Skill.

- `video-generation` decides what must be produced, how it will be controlled, tested, assembled, and delivered.
- MiniMax's official `h3-prompt-writing` owns the current mode-specific fields, order, labels, and examples.
- `h3-production-prompt-compiler` adds learned production constraints and validation around that official structure.
- `install-minimax-h3-local` supplies and proves the local H3 runtime that queues the prompt.

## Official upstream

Canonical source: `https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills/h3-prompt-writing`.

Before compiling an H3 prompt, inspect the available Skills. If official `h3-prompt-writing` is absent and the user has authorized Skill installation, install it from `https://github.com/MiniMax-AI/MiniMax-H3` with the available Skill installer or:

```powershell
npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing
```

If installation is not authorized, offer the command and continue only with an explicit fallback label. If installation is unavailable or offline, read `references/h3-prompt-spec.md` as the bundled distilled snapshot and disclose that it may lag upstream. Never install this Skill under the official `h3-prompt-writing` name.

## Workflow

1. Obtain the shot contract: duration, aspect, subject and scene invariants, action phases, camera mechanism, audio intent, references, and forbidden outcomes. If these are not defined, use `video-generation` first.
2. Select exactly one mode:
   - T2VA for a timeline created from text.
   - I2VA when the supplied image must be the first frame.
   - FL2VA when both endpoints matter.
   - L2VA when only the landing frame matters.
   - Ref2VA for role-based image, video, or audio references.
3. Use official `h3-prompt-writing` for the current field names, order, labels, timing notation, and base/full-reference structure. Read the bundled spec only as a validation and offline fallback layer; never use it to override newer official instructions.
4. Write one causal action with observable phases and a held payoff when the shot must be reliable. State counts, ownership, topology, camera geometry, forbidden objects, and reference non-leak boundaries as visible contracts rather than adjectives.
5. Validate duration, shot times, labels, speaker IDs, original-language dialogue/text, audio categories, unresolved references, and the downstream acceptance gates before returning the prompt.

## Output rules

- Return only the selected mode's complete prompt unless the user asks for commentary.
- Write prompt sections in English; preserve dialogue, lyrics, and visible text in their original language.
- Never promise exact timing, identity, contact physics, camera geometry, text, dialogue, or copied audio from wording alone. These are downstream QA gates.
- In Ref2VA, state both what each reference supplies and what pixels, scene objects, topology, camera, style, or audio it must not leak.
- A role label describes intent, not a deterministic keyframe lock. More references can conflict; draft a same-seed simpler-reference control when attribution matters.
- For a controlled native/cache/attention/step A/B, keep the prompt byte-identical. Prompt rewriting is a separate experimental variable.

## Completion check

Confirm: correct mode and fields, legal timestamps, complete labels, stable speaker IDs, one language tag per vocal event, sound in the correct layer, explicit end state, no invented source content, and no claim that prompt compliance has already been generated or verified.
