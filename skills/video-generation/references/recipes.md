# Requirement-oriented recipes

Recipes describe a strategy and acceptance test. Model-specific node names belong in model references or workflow assets.

## Fast Preview

**Use when:** exploring concept, motion, composition, or prompt wording.

1. Use the target model's validated low-resolution or distilled preset; do not invent unsupported step counts.
2. Keep duration short and test one question per run.
3. Lock seed, aspect, frames, and sampler for A/B comparisons.
4. Judge composition, action readability, gross motion, and failure codes only.

**Pass:** the preview answers the research question and is reproducible.
**Do not infer:** final texture, audio polish, native high-resolution detail, or production readiness.

## High Quality

**Use when:** generating the selected concept for delivery.

1. Generate in the native delivery aspect ratio.
2. Reduce the shot to the fewest dependent actions that still communicate the idea.
3. Use I2V/reference conditioning when product, character, or approved composition matters.
4. Use the model's documented quality preset; change one performance optimization at a time.
5. Validate media, then compare native output, deterministic resize, and neural upscale as separate deliverables.

**Pass:** no critical failures, required content survives full playback, and post-processing is labeled accurately.

## Low VRAM

**Use when:** the official workflow approaches hardware limits.

1. Prefer a smaller official model or quantized checkpoint with a published support path.
2. Enable official offloading, tiled VAE decode, and an explicit VRAM reserve.
3. Queue one job, close unrelated CUDA workloads, and monitor the full pipeline peak.
4. Reduce equal-area resolution or frames before adding unverified attention kernels.
5. Record system RAM and pagefile pressure as well as VRAM.

**Pass:** two consecutive jobs complete without OOM and without material quality regression against the baseline.

## Character Consistency

**Use when:** the same fictional or consented character must remain recognizable.

1. Start from an approved character key image; prefer I2V, reference-to-video, or identity conditioning over text alone.
2. State invariant hair, wardrobe, body proportions, accessories, and count once.
3. Limit occlusion, extreme rotation, and simultaneous interactions in the proof run.
4. Segment long narratives into shots with approved transition frames.
5. Score face identity, body integrity, wardrobe continuity, and temporal drift separately.

**Pass:** identity remains recognizable throughout the delivery crop, not only in the first frame.

## Product Video

**Use when:** product geometry, materials, and brand presentation matter.

1. Use an approved clean product image with I2V when the exact asset matters.
2. Specify geometry, material, count, placement, and camera relationship as invariants.
3. Request one readable causal action plus a held payoff for a five-second demonstration.
4. Keep packaging blank unless generated text is intentionally disposable.
5. Add logo, price, legal copy, UI, and CTA in post-production.
6. Compare against a same-seed T2V control when deciding whether I2V cost is justified.

**Pass:** the product class and key silhouette do not drift, the action is visible, and no fabricated claim appears.

## Cinematic Single Shot

**Use when:** mood, camera language, and scene coherence matter more than exact UI or text.

1. Describe subject and environment, then one action, then camera type with speed/amplitude, then lighting and sound.
2. Say explicitly whether the shot is uninterrupted.
3. Avoid montage vocabulary, multiple locations, or story beats that imply cuts.
4. Use a held opening or closing state when edit handles are needed.

**Pass:** camera motion supports the subject, spatial continuity holds, and no unintended cut or close-up occurs.

## High Motion

**Use when:** combat, dance, sport, chase, fluid, debris, or fast camera movement is essential.

1. Name one primary subject motion and one camera response.
2. Prefer clear trajectories and contact events over many simultaneous actors.
3. Allocate more temporal-consistency review samples around impacts and direction changes.
4. Compare motion quality, object integrity, physics, and camera collision separately.

**Pass:** motion is readable at playback speed without duplicated limbs, teleportation, or camera discontinuity.

## Long Video

**Use when:** the deliverable exceeds the reliable single-shot horizon of the selected model.

1. Choose a long-context/next-section system such as FramePack when continuous progressive generation is the research goal.
2. Otherwise build a shot plan with explicit incoming state, action, outgoing state, edit point, and audio continuity for each clip.
3. Carry approved frames or references between shots; do not rely on prose alone for identity continuity.
4. Measure drift over time and treat length as an experimental variable.

**Pass:** later segments retain the required subject and scene state; the result does not merely remain plausible while drifting from the brief.

## Multi-Shot Short Ad, Demo, or Meme

**Use when:** a 10-20 second deliverable needs a setup/hook, demonstration or escalation, and payoff/reaction/CTA.

1. Write a continuity bible and one acceptance contract per shot.
2. Generate each shot as a single-purpose clip and approve it before assembly.
3. Use a motivated hard cut by default; use I2V/endpoint/continuation only when the next shot truly needs inherited state.
4. Normalize dimensions, FPS, time base, frame count, pixel format, and audio policy before concatenation.
5. Add exact text, captions, CTA, and approved narration/music after final crop/upscale.
6. Validate every seam and the full delivery, including loudness and true peak after the final encode.

**Pass:** every beat reads independently, recurring invariants survive the edit, no rejected native audio leaks into the program, and exact duration/text/audio are deterministic. Read `studio-production-workflow.md` for the production pack, assembly command, and three-level QA procedure.

## Image Animation

**Use when:** a supplied image is the creative anchor.

1. Treat the image as the source of appearance and composition; prompt mainly for motion, camera, and sound.
2. List the few elements that must remain fixed.
3. Avoid redescribing the image with conflicting details.
4. Compare first-frame similarity and temporal identity against a text-only control when practical.

**Pass:** the first frame respects the reference and later frames preserve the business-relevant anchor.

## Native Vertical Social Ad

**Use when:** the final placement is 9:16.

1. Generate native 9:16 at an equal-area resolution supported by the model.
2. Compose face, hands, product, and payoff inside actual safe zones.
3. Create a separate 16:9 master when both orientations matter.
4. Add captions and platform UI after generation.

**Pass:** the real 9:16 output contains the full action with no generated pillars or frame-within-frame.

## Fake Gameplay Demo Ad

**Use when:** the output must feel like active gameplay rather than a cinematic story.

1. Start inside play and name a standard gameplay camera.
2. Describe player input implication, telegraph, response, hit feedback, payoff, and return of control.
3. Require small controller-like camera corrections and slightly mechanical game animation.
4. Forbid cutscene, montage, cinematic close-up, slow motion, hero pose, and story acting.
5. Add stable HUD, readable text, logo, price, and CTA in post.

**Pass:** a viewer can infer the mechanic and player agency within seconds; the clip does not read as a trailer shot.

## Endpoint-Constrained Gameplay Shot

**Use when:** exact opening and closing states matter more than unrestricted T2V exploration.

1. Supply clean first and last anchors at the exact generation aspect and resolution.
2. Describe the causal path between anchors, not two disconnected still descriptions.
3. Keep the middle to one readable mechanic and explicitly reject cuts, montage, and teleportation.
4. Measure similarity at both endpoints and inspect dense intermediate frames separately.

**Pass:** both endpoints adhere and the middle remains spatially continuous; endpoint similarity alone is insufficient.

### Topology-sensitive action routing

When a rigid action object changes count or topology in T2V:

1. Do not first increase sampling steps beyond the quality baseline.
2. Create or select a clean keyframe that contains the exact object count and topology.
3. Use I2V when the opening composition is approved and natural inferred motion matters most.
4. Use FL2V when both endpoints are contractual, while treating the middle as a separate interpolation-risk review.
5. Use L2V when the final state and rigid-object persistence matter most and the opening may be inferred.
6. Test six steps for a fast conditioned review and twelve for the safer candidate.
7. Inspect dense frames at contact. Score endpoint adherence, topology, trajectory, and physics separately.

**Local H3 boundary:** low-step conditioning improved one-hurdle persistence over T2VA 20, but no route strictly proved a natural no-touch clearance. Conditioning changes the failure surface; it does not remove QA.

### Clean semantic motion-source isolation

Use when a useful reference clip has good body timing but unacceptable scene objects, topology, color, or audio.

1. Segment the intended moving subject across every frame and reject the source if mask continuity fails.
2. Render a semantic silhouette on a neutral background rather than retaining haloed source pixels. Remove source audio.
3. Validate the cleaned source at full speed and through dense contacts. Record explicitly what it supplies and what it cannot supply.
4. Run motion-only and motion-plus-geometry as separate same-seed cases. Do not assume the extra image is an upgrade.
5. Score silhouette/style leakage, action duration, object topology, contact observability, and model-prior hallucinations separately.

**Local H3 evidence:** a twelve-step person-only silhouette produced the first strict complete-hurdle/no-contact pass in the local hurdle line. Adding a clean midpoint image shortened timing but deleted the top bar during contact. Clean inputs also hallucinated track boxes/cones, proving that unrequested detail is not always source leakage.

After a second-seed replication, clean-motion-only strict contact was 1/2 and clean-motion-plus-midpoint 0/2. Use this route as a twelve-step seed-search lane with dense contact review. Spend twenty steps only on a seed that already passes topology/contact at twelve.

The known passing seed remained a strict pass at twenty steps and converged strongly with twelve (mean aligned luma SSIM 0.836), but cost 52.6% more wall time and kept the same scene hallucinations. This supports promotion-before-refinement, not twenty-step default generation.

Adding one independently rendered rigid hurdle to the same semantic motion source improved single-object topology and removed model-prior track clutter, yet converted the known twelve-step passing seed into a contact failure at frames 54-56. The accepted source itself had zero overlap and an 18-pixel gap. Therefore source acceptance and output acceptance are separate gates: a semantic object can improve count/topology while worsening body-object contact. Treat motion-only and motion-plus-object as competing controls, not an upgrade ladder.

## Last-Frame Product Payoff

**Use when:** an approved final product composition matters and the model may infer the opening/action.

1. Supply the exact final frame and use L2V/L2VA, not I2V terminology.
2. Describe one causal earlier state, one readable action, removal of temporary hands/tools, and a held convergence period.
3. Name exact final invariants: product silhouette, state, scale, position, camera, background, and lighting.
4. Measure final-frame similarity and inspect the entire contact/action path independently.

**Pass:** the action is readable, temporary actors exit, and the final delivery frame adheres without a late jump. H3 local controls reached SSIM 0.9988 for a lamp payoff and 0.9980 for a mug/saucer contact final.

## Stationary Product with Stochastic Particle Burst

**Use when:** one clean product remains stationary while powder, mist, droplets, confetti, or similar stochastic particles provide a short commercial reveal.

1. Keep exactly one product and one causal burst; separate the still lead-in, expansion, peak, and settle phases.
2. Lock camera and focal length when the experiment is about particle/step behavior rather than camera motion.
3. Name product invariants independently from particle invariants: silhouette, cap, material, liquid level, count, and pedestal versus particle color, size, trajectory, extent, and decay.
4. Reject semantic substitution explicitly, but still score it: powder replacing droplets, smoke replacing grains, or large glowing blobs replacing fine particles.
5. Compare onset, peak, and final decay as well as full playback. A colored-pixel extent metric is only a screening proxy, not proof of particle identity or quality.
6. Treat native audio as a separate master and measure LUFS plus headroom before adding brand music or platform encoding.

**Local H3 evidence:** six steps kept one bottle and a readable burst while saving 57.6%, but changed composition/timing and introduced large light blobs. Twelve saved 34.6% and converged strongly with twenty (aligned luma SSIM 0.904456). Twenty increased colored-particle extent but did not recover distinct clear droplets. Use six for internal preview, twelve for the balanced candidate, and twenty only for demonstrated refinement value.

## Prompt-Controlled Camera Study

**Use when:** deciding whether camera wording is reliable enough for a shot.

1. Make a same-seed static control and one named-path variant.
2. Hold subject, action, resolution, duration, and prompt content fixed except camera language.
3. Measure subject centroid, scale/area, first-last difference, and revealed viewing surfaces.
4. Reject an orbit that merely zooms or reframes; use stronger conditioning when geometric precision matters.

**Pass:** the requested path is visible independently of subject motion and does not cause composition loss.

## First-Block Cache Quality-Adjusted Refinement

**Use when:** an accepted native H3 candidate merits a 20-step refinement but wall time is costly.

1. Install and inspect the cache node in a rollback-safe sandbox before touching the stable environment; pin the tested commit.
2. Keep prompt, seed, model, graph, steps, sampler, scheduler, resolution, duration, and attention implementation identical. Change only cache application.
3. Start with `H3 Safe` (threshold 0.08, maximum two consecutive hits). Keep a native exact same-seed control during adoption.
4. Record wall time, whole-job peak VRAM, actual cache-hit steps, complete playback, full-sequence convergence, local semantic/detail review, and audio loudness.
5. Reject lossless language. A cache win requires the same accepted event and delivery contract, not identical pixels.
6. Treat `H3 Fast` as preview unless the specific category passes its own detail/timing gate. Do not stack Turbo, Sage, Spectrum, or another cache in the first test.

**Local H3 boundary:** Safe saved 36.3% on a stationary particle product and 29.3% on a fox jump at 20 steps. It preserved both gross events but changed pixels, particle timing/detail, background/fur detail, and audio. Fox peak VRAM increased 288 MiB, so caching is a time optimization rather than a memory recipe.

## Camera Mechanism Routing: Tilt, Tracking, and Handheld

1. Define a geometric signature, not only a camera label.
   - Tilt: lower anchors move vertically out while upper scene content enters; no lateral reveal or focal-length scaling.
   - Tracking: subject centroid/scale stay bounded while foreground and background move oppositely at depth-dependent rates.
   - Handheld: irregular low-amplitude yaw/pitch/roll/translation remains visible without net directional drift.
2. For subtle motion, generate an exact-scene locked-tripod control with the same seed and steps. Compare common anchor movement and full playback; ordinary generative micro-drift is not a handheld pass.
3. Score camera mechanism, subject/object topology, occlusion recovery, and audio separately. A stationary camera can still contain an object that morphs.
4. Use six steps for broad Tilt/Tracking path previews. Use twelve for fast camera review and twenty only after path, count, topology, and occlusion gates pass.
5. If handheld texture remains ambiguous, use accepted reference motion, V2V/editing, or deterministic post camera shake instead of increasing steps.

**Local H3 evidence:** Tilt and lateral bicycle Tracking passed at 6/12/20. Six-step Tracking recovered after pillar occlusion but had unstable subject-area screening. Handheld micro-motion was not convincingly distinguishable from drift at any tier.

## Close Multi-Person Occlusion and Single-Object Handoff

**Use when:** deciding whether a people-crossing or handoff shot can use a lower step tier.

1. Give each participant a persistent, high-contrast appearance identifier and a distinct start position/direction. Specify exact person and object counts.
2. Write the event as observable ownership phases: `left-only hold -> shared grip -> left release -> right-only hold`. Require the final ownership state to persist long enough to inspect.
3. Hold prompt and seed fixed across 6/12/20. Review wide-path occlusion and close contact separately; their low-step tolerance differs.
4. For crossing, inspect count, trajectory direction, overlap order, identity/color recovery, and post-occlusion continuation.
5. For handoff, inspect dense contact frames for hand count, finger/hand shape, skin and material continuity, one-object topology, shared contact, visible release, and final ownership.
6. Treat color tracking and component counts as screening only. They cannot establish identity, anatomy, grip, or physical contact.

**Local H3 boundary:** exact two-person color-separated crossing passed at 6/12/20, while a single-case handoff at six completed the ownership transfer but turned natural hands into saturated glove-like forms. Twelve and twenty passed, with twelve strongly converging to twenty (sequence SSIM 0.871370). Route six to wide occlusion previews and use twelve as the current minimum balanced tier for close exchange.

**Isolation follow-up:** one bare hand placing one rigid module into one marked dock passed the core action at 6/12/20, including natural skin, release, withdrawal, and stable payoff. This supports interaction-graph complexity as the routing variable: six can preview simple single-owner placement, but not precision fit. All tiers seated the module shallowly, so route exact latch/flush-fit demonstrations to stronger conditioning or deterministic animation.

## Attached Cloth Gust and Ordered Multi-Rigid Collision

**Use when:** screening a soft-body event or a short causal collision chain at reduced native steps.

1. Isolate one mechanism per clip. For cloth, state exact sheet/clamp counts, attachment invariants, gust direction, deformation propagation, oscillation decay, and final stillness. For collisions, assign persistent colors, initial gaps, exact contact order, intact-object invariants, and a held rest state.
2. Keep camera locked and forbid competing actors/objects so a foreground hallucination cannot be mistaken for the force source.
3. Review dense action frames and complete playback. Color-component geometry can estimate order or settling, but it cannot prove contact causality, material topology, or real physics.
4. Score semantic event, scene cleanliness, topology/count, final rest, and audio separately. Correct red-to-yellow-to-blue order is still a delivery failure when an extra obstruction appears.
5. Use six steps only for an accepted category-specific preview. Begin balanced collision review at twelve; promote to twenty only after the twelve-step candidate passes all mechanism and delivery gates.

**Local H3 boundary:** one attached cloth event remained watchable at six, while twelve strongly converged to twenty (SSIM 0.983146) and saved 34.64%. A three-block causal collision kept the correct order at six but generated a large black foreground artifact and approximately +0.62 dBTP audio; twelve was clean, converged to twenty at SSIM 0.993656, and saved 32.05%.

**Density-ladder follow-up:** a second three-block seed plus independent two- and four-block seeds all preserved perceptual order at six, but the two-block case generated a changing numeric label and the three-block case a faint pseudo-watermark; the four-block case was clean. Do not route steps from object count alone. To productize a six-step collision preset, require at least two seeds per prompt family and separate gates for ordered contact/count, forbidden overlay or foreground detail, final rest, and audio. Twelve was clean across all three densities, converged with twenty at SSIM 0.957547-0.968786, and saved 32.03% mean time.

## Stable Natural Landscape and Weather

1. Lock ridge, horizon, shoreline, tree groups, and any built structures as explicit invariants. Specify one weather motion with direction and start/end state.
2. Keep camera fixed for the first comparison. Score terrain topology, weather direction, useful detail, temporal shimmer, composition, and audio independently.
3. Use twelve steps as the current balanced starting tier. A single alpine-lake six-step case turned the mountain into persistent dripping/icicle geometry, so low motion does not guarantee low-step safety.
4. Treat higher native resolution as a separate trajectory-changing variable. Repeat across seeds before calling it sharper; compare at native size and after deterministic common-size normalization.
5. Diagnose platform softness in stages: source/VAE reconstruction, native generation, codec, upscale, then platform recompression.

**Local H3 boundary:** at 864x480, twelve stayed coherent, saved about 32% versus twenty, and reached sequence SSIM 0.884908. A 1152x640 twelve-step case fit 16GB but took 123.48% longer and appeared smoother rather than clearly sharper after normalization. Fog direction was approximate at both accepted tiers.

## One Dessert with One Viscous Pour

**Use when:** creating a short restaurant-food concept in which one thick sauce visibly contacts one stable plated food object and ends on a clean hold.

1. Keep exactly one hero food, one plate, and one continuous stream. Separate clean opening, first contact, controlled spread, flow stop, separation, and held payoff.
2. Declare food topology independently from fluid topology: stable silhouette/surface/plate versus stream count, contact point, pool, curtain, spill boundary, and stop time.
3. Lock the camera for the first proof. Forbid hands, tools, garnish, duplicate plates, text/logo, powder, smoke, and splash effects unless one is the tested variable.
4. Inspect at least twenty frames across five seconds, including the stop and final second. Verify the fluid does not simply persist to the last frame.
5. Treat palette/material quality and gross semantic completion separately. Compare native audio headroom independently and replace it when approved sound design matters.

**Local H3 boundary:** one panna-cotta/caramel seed passed the compact contract at six and twelve steps. Six saved 38.85% but used 102 MiB more peak VRAM, had a stronger green reflection/rougher edge, and reached only 0.784026 sequence SSIM versus twelve. Use six for disposable concept preview pending a second seed and twelve for balanced review. Do not transfer this result to multiple ingredients, visible hand/tool interaction, splashes, thin liquids, or exact branded food identity.

## Evidence boundary

The native-aspect, one-action, I2V product-anchor, audio-normalization, and temporal-upscale cautions are locally benchmarked on MiniMax-H3 and remain cross-model hypotheses until reproduced elsewhere.
