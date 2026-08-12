# External evidence register

Snapshot: 2026-08-12. This register keeps public provenance and the claim boundary. It is not a chronological work log; local measurements are authoritative only in `benchmark-dataset.json` and the distilled model/hardware decision references. Browse current primary sources again before installation, model selection, licensing, or compatibility decisions.

## Evidence hierarchy

1. Official source plus local controlled reproduction.
2. Official source understood but not locally run.
3. Pinned upstream/community source inspected and locally tested in isolation.
4. Creator/community report understood but not reproduced.
5. Inference/hypothesis requiring a named experiment.

Do not convert popularity, a creator's screenshot, a queue success, or a workflow title into a quality/fit claim. Research permission does not authorize installing or generating with another model family.

## MiniMax-H3 and ComfyUI

| Source | Useful claim | Local status / decision |
| --- | --- | --- |
| [Official MiniMax H3 overview](https://minimaxi.com/blog/minimax-h3) | native multimodal/reference capabilities and intended prompt organization | official context; exact local behavior is separately benchmarked |
| [Official ComfyUI MiniMax H3 workflows](https://docs.comfy.org/tutorials/video/minimax/minimax-h3) | native T2V/I2V/R2V wiring, 1MP canvas guidance, 17k+5 duration grid, reference limits, and separate Ref2VA checkpoint | current primary source; corrected local model-route boundary on 2026-08-11 |
| [Official Comfy-Org MiniMax-H3 weights](https://huggingface.co/Comfy-Org/MiniMax-H3) | exact artifacts and prompt guides; 2026-08-09 README says NVFP4 is not Blackwell-only, prefers INT8 ConvRot with PyTorch/CUDA 13.0, and uses FP8 scaled as fallback | Ref2VA checkpoint is locally verified; model-choice note is upstream guidance, not a cross-GPU benchmark |
| [Official ComfyUI workflow templates](https://github.com/Comfy-Org/workflow_templates) | current native node topology, subgraph UX, model metadata, resolution and duration helpers | commit `757d7245` inspected locally; core sampler path matches baseline, so improvements are workflow safety/ergonomics rather than proven quality gain |
| [ComfyUI NVIDIA optimization post](https://blog.comfy.org/p/new-comfyui-optimizations-for-nvidia) | pinned-memory/async-offload rationale | isolated local 0.4MP A/B was decoded exact but time-neutral; stable 32GB host keeps pinned disabled |
| [松音 / DSLab H3 fast mode](https://dslab.tw/h3-fastmode) and [follow-up](https://dslab.tw/h3-fastmode-2) | creator-tested acceleration/workflow ideas | valuable discovery source, not automatic install authority; each layer is isolated and A/B tested |
| [H3 FirstBlockCache](https://github.com/duckyshell/ComfyUI-MiniMaxH3-FirstBlockCache) | block-cache acceleration | pinned commit locally tested; Safe is quality-adjusted candidate, not lossless/VRAM mode |
| [H3 Turbo](https://github.com/Larryvrh/ComfyUI-MiniMax-H3-Turbo) | distilled/Turbo path | node 1.2.3 commit `55fee864` and v4-600 EMA locally tested on pinned ComfyUI `2a68ce3`; Turbo-6 saved 52.4% versus native-20 in both low-motion pottery and fast football/contact-audio T2VA cases; event readability survived, but it was not lossless or low-VRAM and strict football object/physics gates failed in both arms; pinned isolated candidate only |
| [Spectrum H3](https://github.com/xmarre/ComfyUI-Spectrum-MiniMax-H3) | approximate feature-forecast acceleration with corrected offline audio path | v0.2.5 commit `4b9a7d1` is locally tested; upstream v0.2.6 `1a8930d6` adds native ER-SDE and guarded replay, but remains external until pinned local A/B |
| [MAINodes Motion Lab](https://github.com/matlowai/ComfyUI-MAINodes) | partial-denoise V2V test-time de-roping for fast-motion smear | source inspected; corrective second pass, not a default generation accelerator; locally unrun |
| [H3 Promptor](https://github.com/1038lab/Comfyui-Minimax-H3-Promptor) | prompt assembly helper | helper output requires independent required-section validation; ergonomics is not image-quality proof |

Relevant community discussions are useful for hypotheses only: [blur/upscale discussion](https://www.reddit.com/r/comfyui/comments/1vg96hg/minimax_h3_output_looks_much_blurrier_than_the/), [Sage report](https://www.reddit.com/r/comfyui/comments/1vhvyue/minimax_h3_sage_attention_38_faster_on_my_rtx/), [acceleration stacking overview](https://www.reddit.com/r/comfyui/comments/1vi87dz/overview_of_all_accelerations_that_work_together/), [Spectrum discussion](https://www.reddit.com/r/StableDiffusion/comments/1vf1ze3/spectrum_acceleration_for_minimax_h3_in_comfyui/), and [Turbo LoRA testing](https://www.reddit.com/r/StableDiffusion/comments/1vgv1dx/testing_minimax_h3_turbo_lora/). Local policy remains native baseline first, one variable, same-seed semantic/audio/resource gates, no initial stacking.

Evidence correction: 13 earlier local records described by task/node as Ref2VA used FL2VA weights through `MiniMaxH3ReferenceToVideo`. They remain valid for that compatibility route only. `20260811-h3-official-ref2va-checkpoint-proof` proves the separate route, and `20260811-h3-official-ref2va-image-role-step-replication` adds matched 6/12/20-step image-role evidence. Neither replaces official-checkpoint video/audio-role or close facial-identity validation.

## Other model families (read-only unless separately authorized)

| Source | Why it remains in the landscape | Current status |
| --- | --- | --- |
| [ComfyUI Wan2.2](https://docs.comfy.org/tutorials/video/wan/wan2_2) | official native workflow and lower-memory candidate | understood/external claim; no local model execution authorization |
| [FramePack](https://github.com/lllyasviel/FramePack) | long progressive generation and published low-VRAM Windows/RTX50 support | external candidate; drift curve untested locally |
| [HunyuanVideo 1.5](https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5) | strong open model family and documented offload path | official Linux/fit boundary unresolved for this Windows 16GB host |
| [LTX open-source quick start](https://docs.ltx.io/open-source-model/getting-started/quick-start) and [ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo) | synchronized/fast workflow family | desktop/ComfyUI memory requirements need reconciliation before large download |
| [CogVideo](https://github.com/zai-org/CogVideo) | open video family reference | landscape only, untested |
| [Mochi](https://github.com/genmoai/mochi) | open video family reference | published memory close to host limit; low priority without a specific recipe |

Model files that happen to exist on disk are not evidence that a workflow was loaded or run. Transferable H3 lessons remain hypotheses until another model family reproduces them.

## Studio and controllable-production sources

The studio workflow distills ideas from public tools and established animation/post practice, but local process claims remain unproven until controlled production tests.

- [Hao0321 AI media generator](https://github.com/Hao0321/ai-media-generator): modular media workflow and reusable skill pattern.
- [DirectorSKILL](https://github.com/wuwangzhang1216/DirectorSKILL): shot/directing artifact pattern.
- [HyperFrames general-video skill](https://github.com/heygen-com/hyperframes/blob/main/skills/general-video/SKILL.md): structured video-production routing.
- [ElementSix skills](https://github.com/elementsix/elementsix-skills) and [Claude Remotion skill](https://github.com/haidrrrry/claude-remotion-skill): deterministic graphics/editing and reusable workflow conventions.
- [Google Flow](https://blog.google/innovation-and-ai/products/google-flow-veo-ai-filmmaking-tool/), [Adobe Firefly Boards](https://helpx.adobe.com/firefly/web/create-mood-boards/firefly-boards/about-firefly-boards.html), [Runway references](https://help.runwayml.com/hc/en-us/articles/40042718905875-Creating-with-Gen-4-Image-References), and [LTX Studio Flows](https://ltx.studio/blog/ltx-studio-flows): current product patterns for references, boards, shots, and flows.
- [Toon Boom storyboard pipeline](https://learn.toonboom.com/modules/the-animation-pipeline/topic/the-storyboard-pipeline), [Pixar USD pipeline](https://renderman.pixar.com/stories/pixars-usd-pipeline), and [Autodesk Flow Studio](https://www.autodesk.com/products/flow-studio/overview): established separation of script, boards, assets/state, shots, edit, and delivery.

Distilled reusable conclusion: an approved production pack, canon/state ledger, keyframes, exact-frame animatic, shot contracts, deterministic graphics/audio, and repair loop create control surfaces that one giant prompt lacks. This is a workflow design; it does not claim a model will automatically produce an excellent film.

## Local evidence authority

- `benchmark-dataset.json`: 74 structured records with exact scope/evidence fields.
- `model-minimax-h3.md`: distilled H3 decisions and failure boundaries.
- `hardware-rtx5080-16gb.md`: measured host/resource envelope.
- `recipes.md`: requirement-oriented application patterns.
- `coverage-and-backlog.md`: what is covered and what remains worth testing.

When an external source changes, update the register date and claim status. Do not overwrite the local evidence boundary merely because upstream publishes a newer result.
