# Official MiniMax H3 Skills integration

## Authority boundary

- Canonical source: `https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills`. The compatibility observation below was reproduced from upstream HEAD `fa6891ff7cdaaa03fa4497e89ac64ff169219acf` on 2026-08-12; always resolve the current ref again before installation.
- MiniMax official `h3-prompt-writing` owns current H3 field names, ordering, timing notation, reference labels, and base/full-reference examples.
- This repository owns local runtime proof, production constraints, controlled experiments, diagnostics, post-production, and delivery. Never present its bundled H3 specification snapshot as newer or more authoritative than upstream.

## Agent procedure

1. When H3 is selected, inspect the available Skills for official `h3-prompt-writing`.
2. If absent and Skill installation is already authorized, use the environment's Skill installer with `https://github.com/MiniMax-AI/MiniMax-H3` and select only `h3-prompt-writing`.
3. If no installer is available, use:

   ```powershell
   npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing
   ```

4. If installation is not authorized, explain the benefit and offer the exact command before modifying the user's environment.
5. Validate the installed Skill with the current agent environment's Skill validator. The upstream file observed on 2026-08-12 contains an optional `compatibility` frontmatter key; Codex `quick_validate.py` may reject that key. If and only if this is the sole error, remove that one metadata line from the local installed copy and validate again. Preserve the official body unchanged and record the upstream source/ref. Stop on any other validation error.
6. Confirm the installed Skill appears under the exact name `h3-prompt-writing`; do not overwrite it with `h3-production-prompt-compiler`.
7. Use official `h3-prompt-writing` for schema, then use `h3-production-prompt-compiler` for the production contract and `video-generation` for generation and acceptance.

List current official style Skills before recommending one:

```powershell
npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --list
```

Install a style Skill only when it matches the request. The official repository currently describes product-ad, brand-promo, music-video/subtitle, game-intro, 3D animation, hand-drawn/live-action, paper-collage, and papercraft workflows. Treat that list as changeable upstream state and verify it rather than hard-coding an automatic install-all policy.

## Offline fallback

If upstream installation or network access is unavailable, use `h3-production-prompt-compiler/references/h3-prompt-spec.md` only as a bundled distilled snapshot. State the fallback and re-check upstream before a compatibility-sensitive or production deployment decision.
