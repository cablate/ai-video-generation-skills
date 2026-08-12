# Video model landscape

Snapshot date: 2026-08-08. Treat compatibility and memory figures as time-sensitive. `external_claim` means the source says it; it is not a local result.

**Execution boundary:** this table is a read-only capability map. In the current user scope, MiniMax-H3 is the only authorized generation model. A candidate rank is not permission to download, install, load, or render with that model.

## RTX 5080 16GB decision table

| Family | Useful modes | Integration | Published fit evidence | Current role | Evidence |
|---|---|---|---|---|---|
| MiniMax-H3, pruned INT8 FL2VA | T2VA, I2VA, native audio | Native ComfyUI | Locally peaks around 14.7-15.7 GiB for tested five-second 0.4MP clips | Proven local baseline | `locally_benchmarked` |
| Wan2.2 TI2V-5B | T2V and I2V in one checkpoint | Native ComfyUI template | ComfyUI says the 5B model fits well on 8GB VRAM with native offloading | Read-only comparison candidate; execution requires explicit authorization | `external_claim` |
| HunyuanVideo-1.5 8.3B | T2V, I2V, model-specific SR | Official code, Diffusers, and ComfyUI support | Upstream says minimum 14GB with offloading; upstream standalone requirements name Linux | Second quality candidate; Windows path must be proved | `external_claim` |
| FramePack F1/P1 | Long I2V-style generation with progressive feedback | Official standalone Windows/Linux GUI | Official repo says RTX 30/40/50 and at least 6GB VRAM; 30GB+ download | Long-duration research lane, not a direct five-second ComfyUI control | `external_claim` |
| LTX-2.3 | T2V, I2V, synchronized audio, control adapters | ComfyUI core plus official custom nodes; official desktop | Official desktop says at least 16GB VRAM and 32GB RAM recommended, while official ComfyUI-LTXVideo prerequisites say 32GB+ VRAM | Capability candidate, but the 16GB path is presently ambiguous | `external_claim` |
| CogVideoX / CogVideoX1.5 | T2V, I2V, continuation | Official Diffusers/SAT; community ComfyUI wrapper | Official repo says 5B can run on an RTX 3060 and provides quantized inference | Older low-threshold comparison if a stable wrapper is needed | `external_claim` |
| Mochi 1 | T2V, photorealistic 480p | Native/community ComfyUI support | Upstream implementation needs about 60GB; upstream says ComfyUI can optimize below 20GB | Low priority on 16GB due marginal headroom and age | `external_claim` |

## Prioritization rationale

### Research P0 only: Wan2.2 TI2V-5B

- It is the cleanest apples-to-apples cross-model candidate: T2V and I2V, native ComfyUI nodes, official workflow, and official 8GB offload guidance.
- It leaves more memory headroom than the H3 baseline and does not require custom nodes for the first proof.
- Use it to test whether H3 observations about native aspect ratio, one-action clips, and I2V anchoring generalize.
- This is a future experimental design, not current execution authorization.

### P1: HunyuanVideo-1.5

- It adds an 8.3B architecture, both T2V/I2V, distilled I2V options, and model-specific 480-to-720 and 720-to-1080 super-resolution.
- The 14GB number is for upstream offloaded inference on Linux. Do not convert that into a claim that the Windows ComfyUI path is proven on this host.
- Test only after confirming the exact Windows/native-ComfyUI model files, system-RAM demand, and rollback boundary.

### P1: FramePack

- It answers a different requirement: long videos under bounded VRAM with progressive section output.
- Do not compare a one-minute FramePack run directly against a five-second diffusion model without normalizing task, dimensions, frames, and acceptance criteria.
- Verify the license of the bundled checkpoint separately from the framework license before commercial use.

### P2: LTX-2.3

- Audio-video generation and control adapters are strategically useful, but published local requirements conflict by product path.
- A 16GB experiment requires an explicit official low-memory workflow or quantized checkpoint; do not assume the desktop requirement applies to the full ComfyUI workflow.

### P2/P3: CogVideoX and Mochi

- Useful for historical or architecture-diverse comparisons.
- Prefer them only when they answer a specific question not already covered by Wan2.2, HunyuanVideo-1.5, or FramePack.

## Primary sources

- Wan2.2 official ComfyUI guide: https://docs.comfy.org/tutorials/video/wan/wan2_2
- Wan2.2 upstream: https://github.com/Wan-Video/Wan2.2
- HunyuanVideo-1.5 upstream: https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5
- LTX official quick start: https://docs.ltx.io/open-source-model/getting-started/quick-start
- LTX official ComfyUI nodes: https://github.com/Lightricks/ComfyUI-LTXVideo
- FramePack official repository: https://github.com/lllyasviel/FramePack
- CogVideo official repository: https://github.com/zai-org/CogVideo
- Mochi official repository: https://github.com/genmoai/mochi

## Selection rule

Choose by requirement, not leaderboard position:

1. Match mode: T2V, I2V, reference, continuation, long video, audio, or control.
2. Require an official or locally verified 16GB execution path.
3. Prefer native ComfyUI support for controlled comparisons; isolate custom-node stacks.
4. Check checkpoint license and commercial-use conditions independently.
5. Run the smallest acceptance test before downloading optional variants or accelerators.
