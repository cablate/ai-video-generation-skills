# Studio production workflow for controllable AI video

Use this route for narrative, campaign, animation, dialogue, multi-scene, or identity-sensitive work. It converts a script into approved production artifacts before expensive video generation. It does not promise that one script automatically becomes a flawless film: generation remains stochastic, and the human or designated reviewer must approve the creative gates.

## Table of contents

1. Production principle
2. Stage and gate map
3. Business brief and deliverable routing
4. Production pack
5. Script and beat design
6. Visual canon and state control
7. Blocking, coverage, and shot risk
8. Storyboards, keyframes, and animatic
9. Render routing and queue policy
10. Edit, sound, and deterministic graphics
11. The low-AI-look review
12. Repair loop
13. Evidence boundaries

## 1. Production principle

Make important decisions while they are cheap. A script revision is cheaper than a storyboard revision; a storyboard revision is cheaper than a video retry; a cut revision is cheaper than polishing footage that will be discarded.

Do not treat cinematic adjectives, a director's name, or one large prompt as the production system. The control system is the set of explicit artifacts and approval gates:

`brief -> script contract -> beats -> visual canon -> blocking and coverage -> approved keyframes -> animatic -> shot renders -> approved cut -> sound and finish -> delivery`

Every shot must do one audience-visible job. Delete or combine a shot that adds no new information, emotion, evidence, spatial understanding, or transition value.

## 2. Stage and gate map

| Stage | Required artifact | Gate before advancing |
|---|---|---|
| Brief | audience, objective, platform, duration, aspect, message, restrictions | objective and delivery contract approved |
| Script | spoken text, visible action, beats, end state | every beat has a purpose and observable change |
| Canon | character, wardrobe, prop, location, light, palette, state variants | identity and state invariants approved |
| Direction | director book, blocking, shot coverage, screen direction | geography and cut logic are understandable |
| Storyboard | one approved still or first/last pair per continuity-sensitive shot | framing, identity, count, and state pass |
| Animatic | exact-frame storyboard edit plus scratch or approved audio | rhythm, shot order, information flow, and duration pass |
| Render | versioned generated takes with records | shot acceptance gates pass individually |
| Cut | deterministic edit using only approved takes | seams, pacing, continuity, and full playback pass |
| Finish | approved audio, grade, graphics, captions, upscale if justified | technical and perceptual delivery review passes |

Do not queue continuity-sensitive final renders before the keyframe and animatic gates. Exceptions must be labelled `t2v_feasibility_probe` or `faceless_plate_or_insert`; they are experiments, not approved production footage.

## 3. Business brief and deliverable routing

Before creative breakdown, collect audience/platform, one retained message or behavior, exact duration/aspect, supplied product/character/location/voice/music/brand/legal assets, identity/product tolerance, required speech/text/price/CTA/logo, editability/variants, deadline, hardware, and approval owner. Separate generated scene/performance/motion/texture from deterministic typography, stable UI/HUD, approved audio, captions, legal copy, loudness, and encoding.

Use these defaults as planning contracts, not capability claims:

| Deliverable | Generated visual contract | Preferred control | Deterministic post and critical gates |
| --- | --- | --- | --- |
| product demo | one product, one action, one held payoff | approved I2V/reference when identity matters | logo/price/legal/CTA/audio; silhouette/material/count/pseudo-text gate |
| vertical UGC/service | clearly adult fictional/consented presenter, one action/reaction | native portrait; split hook/demo/payoff shots | exact speech/captions/CTA; face/hands/product/safe-area gates |
| property/hospitality | establish promise, human/amenity beat, detail/payoff | short continuity-led shot plan | brand/offer/booking CTA; room geometry/light/wardrobe/seams |
| fake gameplay | telegraph, player response, impact/pickup, return to control | T2V explore; endpoint conditioning for contractual landing | stable HUD/text/logo/CTA; mechanic must read as play, not cutscene |
| instruction/fitness | one complete action cycle and held finish | locked full-body/task framing; reference for identity | approved voice/composition-aware captions; anatomy/contact visibility |
| food/fashion | one hero item and one compact state/contact change | I2V/reference for real item | exact menu/label/price; topology/fluid/contact/pseudo-brand/upscale gates |
| absurd meme | setup, deliberately wrong result, reaction | independent approved shots; anchor recurring subject only as needed | exact captions/beat/sound; joke and recurrence must both read |
| brand background | simple nonliteral motion and real title-safe region | abstract generation or deterministic graphics | all text/logo; reject pseudo-text and unsafe title region |

Estimate identity load, topology/contact load, dependent temporal load, and camera/crop load per shot. If more than one is high, split the shot or add a stronger control mechanism; more sampling steps alone are not a dependable repair. Preserve clean masters, hashed anchors, continuity/state records, approved audio, vector graphics, final-resolution masters, derivatives, prompts/settings, and acceptance results so campaign variants do not require complete regeneration.

## 4. Production pack

Create a machine-readable production pack before generating narrative footage:

```powershell
python scripts/new-production-pack.py `
  --output project/production-pack.json `
  --project-id campaign-001 --title "Campaign 001" `
  --duration 15 --fps 24 --width 1080 --height 1920
```

Fill the pack from `assets/production-pack-template.json`, then run:

```powershell
python scripts/validate-production-pack.py project/production-pack.json
```

The validator checks structure, timing, references, continuity-chain handoffs, and approval gates. It cannot decide whether a face looks right or an edit feels good. Use `--strict` only when warnings must fail automation.

The pack is the design truth. Do not rely on chat history for wardrobe, object ownership, shot order, prompt versions, or approval status. Update the pack when a decision changes, and keep old rendered masters immutable.

## 5. Script and beat design

Write a script contract containing:

- the audience and intended response;
- one-sentence premise and final takeaway;
- exact approved dialogue, narration, or on-screen copy;
- observable actions rather than internal emotions;
- beat order, change introduced by each beat, and the last image or sound the audience retains;
- restrictions: claims, brands, real people, safety, licensing, platform, and language.

Convert the script into beats before shots. A beat is a change in information, intention, ownership, spatial relationship, or emotional pressure. A shot is only one visual strategy for expressing a beat.

For a short commercial, a compact structure is usually enough: hook, proof or demonstration, payoff, and deterministic CTA. For fiction, preserve cause and effect: setup, attempt, interruption, decision, consequence. Do not add coverage that has no editorial job.

## 6. Visual canon and state control

Create reusable approved assets before isolated shots:

- character: neutral face, full body, useful angle set, hair, proportions, age presentation, and distinguishing features;
- wardrobe: garment layers, colors, materials, accessories, footwear, and shot-specific state variants;
- props: count, owner, dimensions, material, condition, and allowed transformations;
- location: whole-scene anchor, geography, entrances, fixed landmarks, time, weather, and light direction;
- image language: aspect, palette, contrast, lens family, depth behavior, texture, and camera energy.

Prefer a few large, clean, role-distinct references over a dense contact sheet whose subjects are too small. Neutral, evenly lit identity references are easier to inspect. Save a successful reference as a named asset and reuse it; do not recreate identity from prose for every shot.

Track state changes explicitly. At minimum record face/hair, wardrobe, prop count and ownership, dirt/wetness/damage, injury or makeup, time, weather, practical-light state, geography, screen direction, eyeline, and camera height. A shot's `chain_in` must match the preceding approved `chain_out` unless an intentional discontinuity is documented.

## 7. Blocking, coverage, and shot risk

Block people and objects before choosing a lens. State where each subject begins, how it moves, what it contacts, and where it ends. For contact or handoff, use observable ownership phases. For dialogue, specify speaker, listener, eyeline, and reaction.

Plan only the coverage the edit needs:

- establishing or spatial shot when geography matters;
- action/master shot for the core event;
- closer proof shot for identity, contact, product behavior, or emotion;
- reaction or consequence shot when the response changes meaning;
- insert, cutaway, plate, or clean background when it protects an edit or deterministic graphic.

Record shot risk flags instead of inventing false numeric certainty. Typical flags are `multiple_identities`, `face_closeup`, `hand_object_contact`, `object_ownership_change`, `precise_mechanics`, `fast_motion`, `multiple_actions`, `complex_camera`, `long_continuity`, `dialogue_lipsync`, `generated_text`, and `crowd_or_occlusion`.

Reduce high-risk shots by splitting actions, simplifying the camera, moving exact text to post, providing an approved anchor, or using a deterministic animation/composite. One generated clip should normally have one dominant action and at most one dominant camera behavior. A locked camera counts as an explicit camera decision.

## 8. Storyboards, keyframes, and animatic

For each continuity-sensitive shot, approve the still before animation:

- correct subject and object count;
- identity, wardrobe, product, and set invariants;
- readable geography and screen direction;
- intended opening state and, for FL2V, intended final state;
- safe composition for crop, captions, CTA, and platform UI;
- no unwanted pseudo-text, logos, topology defects, or irreversible visual debt.

Generate or draw alternate stills cheaply, then approve one. If the still is wrong, fix the still rather than asking video generation to repair it while moving.

Build an animatic from approved storyboard panels at exact frame budgets:

```powershell
python scripts/build-animatic.py `
  --pack project/production-pack.json `
  --output project/animatic.mp4 `
  --audio project/scratch-audio.wav
```

The animatic answers timing, order, coverage, and audio questions without spending final-render compute. Review it at normal speed and without sound. A sequence that only works because narration explains missing visual logic needs another pass.

## 9. Render routing and queue policy

Choose the least stochastic mode that satisfies the shot:

1. deterministic graphics, typography, product UI, diagrams, or exact camera paths when generation adds no value;
2. I2V or reference-guided video for identity, product, set, and composition continuity;
3. first/last-frame video when the end state matters and the path is feasible;
4. continuation or motion transfer when motion must cross a seam;
5. T2V for exploration, establishing texture, faceless plates, inserts, or shots whose exact identity and endpoints do not matter.

Generate serially when one accepted shot provides the next anchor or changes the edit. Batch only independent variations. Keep a retry budget per shot; after repeated failure with the same interaction graph, redesign the shot instead of only increasing steps or adjectives.

Use preview settings to answer composition and mechanism questions. Promote only accepted concepts to balanced or refinement tiers. Model-specific step counts, acceleration, and memory findings must come from the relevant model/hardware references and local evidence.

## 10. Edit, sound, and deterministic graphics

Editing is part of the design, not cleanup. Record shot order, frame budgets, cut motivation, handles, transition policy, and fallback coverage in the pack. Prefer motivated hard cuts. Dissolves can expose morphing and identity mismatch rather than hide them.

Use `scripts/assemble-multishot.py` for accepted video shots. Do not inherit clip audio accidentally. Build a deliberate sound plan with:

- dialogue or narration;
- continuous room tone or ambience across a scene;
- synchronized foley;
- designed effects;
- music and intentional silence.

A continuous approved ambience bed can conceal generative clip seams better than unrelated per-shot ambience. Listen through every cut for clicks, changing rooms, pumping, and inconsistent perspective.

Add exact typography, subtitles, prices, logos, UI, legal copy, and CTA deterministically at final delivery resolution. Use a deterministic motion-graphics layer when exact timing, easing, layout, and brand tokens matter. Never ask a diffusion video model to prove spelling accuracy that the editor can guarantee.

Normalize every approved shot to the same width/height, pixel format, FPS/time base, codec policy, audio rate/layout, and declared frame count. Stream-copy only genuinely compatible streams that need no crop, overlay, or audio work. Otherwise decode, normalize, concatenate, and encode one master while preserving generated originals. Derive cuts and exact duration from decoded frame counts, not rounded timestamps; the assembler trims but never invents missing frames.

Example exact 15-second vertical hard-cut master at 24fps:

```powershell
python scripts/assemble-multishot.py `
  --input shot01.mp4 --shot-frames 120 `
  --input shot02.mp4 --shot-frames 120 `
  --input shot03.mp4 --shot-frames 120 `
  --output delivery-15s.mp4 `
  --width 1080 --height 1920 --fps 24 --frames 360 `
  --audio approved-master.wav
```

Validate per shot (decode, acceptance gates, normal-speed use), per seam (identity/state/ownership/direction/camera/brightness/freeze/audio clicks), and whole delivery (exact CFR frames/duration, crop/safe area/graphics/codecs, complete playback, loudness/peak after final encode). Metrics such as SSIM or waveform correlation are bounded evidence, not editorial approval.

## 11. The low-AI-look review

“No AI look” is not one measurable property. Review these independent causes:

- **purpose:** each shot advances the audience's understanding; no purposeless beauty montage;
- **performance:** weight shifts, gaze, pauses, anticipation, reaction, and hand use match the action;
- **physics:** object count, ownership, contact, material behavior, shadows, reflections, and final rest remain credible;
- **continuity:** identity, wardrobe, set geography, screen direction, eyelines, light, and damage state persist;
- **camera:** motivated framing and one clear behavior; reject constant floating drift, impossible orbit, and unmotivated push-ins;
- **editing:** varied but motivated shot sizes, usable handles, reaction and insert coverage, readable rhythm, and no morph-as-transition shortcut;
- **surface:** reject plastic skin, over-smoothed texture, pseudo-detail, unstable hair/fingers, changing seams, and over-sharpened upscaling;
- **style restraint:** avoid using shallow depth, teal-orange grade, bloom, slow motion, film grain, or lens flare as automatic “cinema” tokens;
- **sound:** consistent space, perspective, dynamics, sync, and intentional silence;
- **graphics:** exact, stable, aligned, and rendered in post.

Run full-speed playback, frame-dense review around interactions and cuts, and a final platform-sized review. A contact sheet cannot evaluate rhythm; a pleasing full-speed impression can hide one-frame anatomy or state failures.

## 12. Repair loop

Classify the visible symptom before changing the pipeline:

1. record the failure code and affected frames;
2. decide whether the defect belongs to script, canon, blocking, keyframe, motion, edit, sound, or delivery;
3. make the cheapest upstream correction;
4. change one conceptual variable where attribution matters;
5. rerender only the affected shot or deterministic layer;
6. revalidate the shot, seam, and final program.

Examples:

- identity drift: strengthen and simplify approved references; do not add camera complexity;
- hand/contact failure: split phases, reduce identities, add a closer approved anchor, or use a cutaway;
- boring sequence: revise beat function, blocking, coverage, and sound before adding motion adjectives;
- camera drift: lock the camera or route the move to a controllable deterministic/3D representation;
- pseudo-text: remove it from generation and add it in post;
- sequence feels like unrelated AI clips: repair whole-scene anchor, state ledger, screen direction, shared grade, continuous ambience, and motivated cuts.

## 13. Evidence boundaries

This workflow synthesizes established animation pre-production practice, current AI-video platform guidance, public skill patterns, and the bundled local H3 evidence. The structure is model-agnostic; model capability, speed, VRAM, exact consistency, and “best” settings are not.

Community claims such as a particular reference-sheet layout, panoramic scene construction, or a creator's preferred prompt format remain `external_claim` until tested locally. Keep source provenance in `references/evidence-register.md`, and use the production pack and experiment records to promote only reproduced findings.
