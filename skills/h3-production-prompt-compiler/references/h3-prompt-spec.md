# MiniMax H3 prompt specification

This is the single authoritative prompt-format reference for H3 base modes and full-reference mode. Write all structural prose in English. Preserve the original language only inside dialogue/lyrics tags and visible scene text.

## 1. Choose the mode

| Mode | Use when | Required path |
| --- | --- | --- |
| T2VA | no visual endpoint is supplied | construct the complete audiovisual timeline from text |
| I2VA | one image is the first frame | first-frame anchor -> action onset -> continuous development -> payoff |
| FL2VA | first and last images are supplied | opening state -> observable intermediate changes -> progressive convergence -> last frame |
| L2VA | one image is the last frame | plausible preceding state -> explicit transition -> gradual convergence -> landing |
| Ref2VA | images, videos, or audio have reusable roles rather than only endpoint roles | define labels, task relationships, retention, and a detailed target timeline |

Prefer one continuous shot for FL2VA unless cuts are explicitly required. L2VA must infer an opening rather than treating the last image as Shot 1. Ref2VA role or timing instructions are intentions that require output review, not deterministic locks.

Runtime precondition: official Ref2VA/R2V uses its own Ref2VA diffusion checkpoint, not the FL2VA checkpoint used by the base routes. Prompt correctness cannot compensate for the wrong model selection. The official native route accepts up to 9 reference images, 3 reference videos, and 3 standalone audio clips; treat these as ceilings, not targets, and start with the minimum role-distinct set. On constrained hardware begin with `ref_image_size=match`; use `max` only for a measured identity-fidelity need and re-check resources.

Acceleration does not change this prompt grammar. Native, Spectrum, and Turbo comparisons must reuse the exact same prompt bytes when prompt quality is not the independent variable. A locally working Turbo-6 or Spectrum-20 path can change the audiovisual trajectory and cannot be used to infer that extra exclusions, denser prose, or more steps repaired semantics. Keep the prompt contract, action gates, and playback review identical across arms.

## 2. Base-mode schemas

T2VA begins directly with the three fields below. Other base modes place the exact alignment instruction first, followed by one blank line.

I2VA instruction:

```text
For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.
```

FL2VA instruction:

```text
How the reference pictures align with the target video: Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.
```

L2VA instruction:

```text
How the reference pictures align with the target video: <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.
```

`N` is the actual last shot. `S.SS` is the effective duration to exactly two decimals.

Every base prompt then uses this exact order:

```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

- `integrated_multimodal_description` is the playback timeline: style, composition, subjects, environment, actions, state changes, camera, cuts, speakers, dialogue/singing, and synchronized diegetic sound.
- `overall_soundscape` is a one- or two-sentence paragraph for ambience, physical action sound, and non-verbal human sound. Do not repeat dialogue, singing, or diegetic music. Use `N/A` only for explicitly complete silence.
- `non_diegetic_music` is one or two sentences describing audience-only music by instrumentation, tempo/rhythm, and dynamics. Use `N/A` when absent. Music audible to characters belongs in the timeline instead.

### Base example: FL2VA

```text
How the reference pictures align with the target video: Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot 1) aligns with the 5.17-second mark of the target video.

integrated_multimodal_description: [Shot 1] Live-action, cinematic, a rain-soaked cyclist begins in the position and framing established by Picture 1, holding a closed black umbrella beside a silver bicycle. The camera pulls out with small amplitude at slow speed as she releases the bicycle handle, raises the umbrella, and presses the runner upward until the canopy opens. Water rolls from the expanding fabric while she steps beneath it, rotates the handle into the final angle, and settles into the pose, spacing, and composition established by Picture 2 at the end of the shot.

overall_soundscape: Rain falls steadily on the pavement, followed by the metallic click of the umbrella runner and the soft snap of the canopy opening. Water drips from the bicycle frame as distant traffic passes.

non_diegetic_music: N/A
```

## 3. Shared timeline notation

### Shots and cuts

Begin with `[Shot 1]` and no timestamp. Later shots use sequential numbers and strictly increasing cut times inside the duration:

```text
[Shot 2] At 00:03.500, the camera cuts to...
```

Use a cut only when it adds new subject, space, state, viewpoint, or time information. For a small distance or angle change, prefer camera movement. State dissolve, fade, or wipe only when requested.

### Camera mechanism

Write camera motion as natural English with mechanism, meaningful amplitude, and meaningful speed. The mechanism matters:

| Mechanism | Observable change |
| --- | --- |
| Zoom In / Out | focal length changes; camera body stays still |
| Push In / Pull Out | camera translates forward/backward; perspective changes |
| Pan Left / Right | stationary camera pivots horizontally |
| Truck Left / Right | camera translates laterally; depth parallax appears |
| Tilt Up / Down | stationary camera pivots vertically |
| Pedestal Up / Down | complete camera translates vertically |
| Arc Shot | camera moves around subject, revealing new surfaces |
| Tracking Shot | camera follows a moving subject |
| Static Shot | position and lens remain still |
| Shake Slightly / Strongly | visible shake with stated magnitude |
| POV | subject's point of view |
| Roll Clockwise / Counterclockwise | horizon rotates about the lens axis |

Use `with small/large amplitude` and `at slow/fast speed` only when needed; medium/normal are usually omitted. Also specify the expected geometric evidence: anchors entering/exiting, centroid/scale bounds, parallax, revealed surfaces, and forbidden competing mechanisms. A named camera move is not proof it occurred. For subtle handheld, create an exact-scene locked-tripod control.

### Speakers, dialogue, lyrics, and voiceover

- Assign stable `(S1)`, `(S2)` IDs in order of actual vocal events. Silent characters receive no ID. Group speech may use `(S1,S2)`.
- At first vocal appearance, identify the source by visible identity plus useful age/type, pitch, timbre, rate, accent, or off-screen status.
- Put delivery instructions outside `<d>`. For dialogue or lyrics directly supplied by the user in a base-mode request, preserve every word and punctuation mark verbatim: `<d>[English] Wait for us!</d>`.
- Voiceover must say `says in an off-screen voiceover` and immediately state that the corresponding visible character's lips remain completely closed.
- For audio crossing a cut, use `<scenetrans>` at both connecting segments and explicitly state continuity. Use `<cutoff>` when the video ending truncates speech.
- Do not invent or guess unclear reference speech; write `[unclear]`.

### Visible text

Put visible signs, banners, subtitles, labels, or neon text in English double quotation marks, preserving original language and punctuation. Prompted text remains a review contract; exact typography, price, logo, CTA, and UI should normally be added deterministically in post.

### Reliability contracts

Write actions as observable phases and finish on a held state. Examples:

- Handoff: exact person/object counts and `A only -> shared grip -> A releases -> B only -> held payoff`; identify both people by persistent color/wardrobe, side, lane, depth, direction, occlusion order, and recovery.
- Placement: approach -> alignment -> contact/insertion -> release -> hand withdrawal -> held payoff; name shallow seating, flush fit, latch, or full insertion.
- Cloth: exact connected-piece and attachment count, force direction, propagation, decay, and final stillness.
- Collision: persistent colors/positions, exact contact order, intact-object invariants, clean frame, and held rest.
- Count every background prop that could be mistaken for the tracked object, not only the hero object. Wording such as `exactly one ball` plus `no extra ball` creates a strict review contract but is not a guarantee: local football T2VA cases placed spare balls at the goal. A clean I2VA first frame then kept exactly one football and improved net-response readability, but introduced forbidden colored training cones later. When object count is contractual, prefer a clean I2VA/FL2VA scene anchor and still inspect every new object class across dense frames; conditioning constrains the opening, not the whole timeline.
- Landscape/weather: topology invariants (ridge, horizon, shoreline, tree/building connectivity) are separate from moving fog, water, grass, cloud, rain, or snow; give weather a direction and end state.
- Game demo: show one input-readable mechanic, telegraph, player response, impact/result, and return to control. Avoid trailer prose or overloaded story beats.

## 4. Ref2VA schema

Use exactly six sections in this order:

```text
subject_definitions:
...

summary:
...

retention_analysis:
...

detailed_description:
...

overall_soundscape:
...

non_diegetic_music:
...
```

`detailed_description` follows all shared timeline rules, but establishes overall style in one or two sentences before `[Shot 1]`. A generation description is normally 350-500 English words, adjusted for actual information and dialogue load rather than padded mechanically.

### Reference labels

| Label | Meaning and use |
| --- | --- |
| `<Subject N>` | reusable visible content: person, animal, object, environment, costume, prop, interface, effect, style, pose, or action |
| `<Picture N>` | the image itself is a concrete first/key/last/edited frame, composition anchor, or storyboard plan |
| `<Video N>` | a whole-video editing source, continuation source, or provider of camera/cut/rhythm/temporal structure |
| `<Audio N>` | a standalone or explicitly enabled synchronized signal that is copied or referenced |

A source image used only to define a subject is cited inside `<Subject N>` and does not need a standalone picture entry. Visible content taken from a video is still a subject; `<Video N>` identifies the whole asset/structure. Video and audio indices are independent. A video file containing sound does not automatically create `<Audio N>`.

Define every independently tracked item on its own natural-language line and keep each label's meaning identical across all six sections. When one subject comes from multiple assets, state exactly what each supplies. For each reference, also record forbidden transfer: literal source pixels, unwanted setting, topology, camera, style, objects, or audio.

### Summary task types

Start the short summary paragraph with one deduplicated square-bracket prefix, joining applicable types with ` + `:

- `keyframe completion`: image is a concrete target frame.
- `reference generation`: asset guides identity, scene, style, action, camera, or storyboard without being the edited/continued source.
- `video editing`: source video is directly modified.
- `video continuation`: new content continues the source video.
- `audio reuse`: all or part of the same audio signal is copied.
- `audio reference`: only timbre, rhythm, style, dialogue/lyric content, effects, beat, or continuity is referenced.

Asset presence alone does not create a task type. A video used only for movement or rhythm is normally `reference generation`. Editing while keeping original audio adds `audio reuse`. For editing, begin the summary body with `The target video is an edited version of <Video 1>.`

### Retention analysis

Use one line per label, state where it appears, select exactly one role-appropriate marker, and explain the observable preservation boundary.

Visual markers:

- `fully_preserved`: the defined visual role is fully preserved.
- `partially_preserved`: the item remains but defined characteristics change or are incomplete.
- `attribute_transfer`: characteristics transfer to a different identifiable target.
- `weak_reference`: only broad style/category/composition/atmosphere remains.

Audio markers:

- `fully_copy`: complete source signal is the complete final audio.
- `partially_copy`: only part/layers are copied or other sound is changed.
- `reference`: signal is not copied; defined timbre/rhythm/style/content/texture guides the result.
- `weak_reference`: only broad category or atmosphere remains.

Do not count newly requested actions or backgrounds as reference-fidelity losses. A prompt marker such as `fully_copy` expresses intent only; exact audio reuse must be proven by waveform comparison or deterministic muxing.

### Ref2VA speaker/audio rules

When a referenced subject speaks, use both labels: `<Subject 2> (S1) says...`. An audio definition tied to the speaker reuses the same global ID, for example `<Audio 1> is the voice-timbre reference for <Subject 2> (S1)`. It never assigns a second ID and `(Sx)` never appears in retention analysis.

If a phrase exists only within a directly reused soundtrack, cite `<Audio N>` and do not invent a speaker. If a concrete character/narrator produces it, use a speaker ID. Cite copied/reference audio in the shot or semantic phase where it acts. Put ambience/effects relationships in `overall_soundscape` and audience-only score relationships in `non_diegetic_music`; never repeat complete dialogue there.

For words transcribed from Ref2VA reference audio or explicitly requested for reperformance, preserve the exact intelligible words and original language, write `[unclear]` instead of guessing, but normalize punctuation to ordinary `, . ? !`. Remove emoji, bullets, repeated tildes, and repeated/decorative punctuation, and end a complete utterance with the appropriate terminal mark before `</d>`. This is narrower than the verbatim rule for user-supplied base-mode dialogue.

### Compact Ref2VA example

```text
subject_definitions:
<Subject 1> is the black desk lamp in <Picture 1>; the picture supplies its circular control, stem, shade, matte material, and proportions, but not its original room, camera, or lighting state.
<Picture 2> is the last-frame composition anchor for [Shot 1], showing the same lamp illuminated after the hand has left.

summary:
[reference generation + keyframe completion] The target video preserves <Subject 1> while a hand presses its control, the lamp activates, the hand exits, and [Shot 1] lands on <Picture 2>.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - the defining silhouette, circular control, stem, shade, matte black material, and proportions remain stable while the room and lighting state change.
<Picture 2> ([Shot 1] last frame): fully_preserved - the final object state, hand absence, spacing, and composition are used as the landing frame.

detailed_description:
The target video uses realistic product-demo photography with a quiet walnut desktop and a cool neutral wall.
[Shot 1] A medium-close static shot frames <Subject 1>, preserving the black lamp's circular control, narrow stem, shallow shade, matte finish, and proportions. One adult hand enters from the right, approaches the single control, makes one clear press, releases, and withdraws completely. The lamp changes once from off to a warm illuminated state without changing geometry. The final second holds the clean lit product, no hand, no text, and the spacing and composition of <Picture 2>.

overall_soundscape:
Quiet room tone continues under one soft fingertip press and a subtle switch click.

non_diegetic_music:
N/A
```

## 5. Preflight checklist

Before queueing, reject the prompt if any answer is no:

1. Is the selected H3 mode correct for the actual assets and control goal?
2. Are exact field names, section order, blank lines, and alignment instruction correct?
3. Are timestamps increasing, within duration, and matched to the real final shot/time?
4. Is every reference label defined once, used consistently, and assigned an allowed role/marker?
5. Does each reference state both supplied invariants and forbidden leakage?
6. Are speakers stable and all original words/languages preserved inside `<d>`?
7. Are diegetic actions, global soundscape, and non-diegetic music separated correctly?
8. Are counts, topology, action phases, camera evidence, and held payoff observable?
9. Are exact text/audio/physics/camera claims treated as downstream tests rather than guarantees?
10. For an A/B, is the prompt frozen byte-for-byte unless prompt design is the named variable?
