# Hardware and ComfyUI workflow portability

Portability is a safe proof procedure, not a promise that one checkpoint, graph, launcher, timing, or memory envelope fits every machine. Transfer the requirement, conditioning contract, measurement boundary, evaluation, and failure language; re-prove numerical settings and runtime fit.

## 1. Inventory the actual host and graph

Capture GPU/VRAM/compute capability/driver/CUDA exposure, CPU/RAM/pagefile or swap, OS/build, storage/free disk, current CUDA processes, and rollback boundaries. Record Python/PyTorch/ComfyUI/frontend/custom-node/kernel versions and every model/encoder/VAE/audio/LoRA/control/upscaler artifact.

Inspect the actual graph, not its title: entry inputs, optional conditioning, latent dimensions, sampler/decode/audio/output path, seed, frames/duration, FPS, resolution, guidance, steps, sampler/scheduler, filename, and whether a UI graph expands into a different API graph. Separate load, encode, sampling, decode, post, and end-to-end measurement boundaries.

Checkpoint disk size is not peak VRAM. Text encode, denoise, video/audio VAE, upscaling, download/extraction, CPU offload, and pagefile pressure can peak at different phases. An advertised minimum is `external_claim` until the exact workflow completes and validates on the host.

## 2. New-host proof ladder

1. Translate the request into a model-independent contract: mode, invariants, action, camera, duration/aspect, audio, and acceptance gates.
2. Browse current official sources and choose an official checkpoint/native workflow with a credible OS/VRAM/license path.
3. Resolve filenames, sizes, hashes, license, download/extraction and RAM headroom before large transfer.
4. Install in a dedicated or rollback-safe environment; freeze the existing working graph.
5. Verify CUDA and model discovery before queueing.
6. Run one short documented-resolution baseline, one job at a time, and validate all media.
7. Repeat when claiming runtime stability; record full-pipeline VRAM/RAM and phase timing.
8. Increase duration/frames/resolution/reference count one dimension at a time.
9. Add optional acceleration only against the preserved native baseline.

Under pressure, prefer an official smaller/quantized checkpoint, documented offload/VRAM reserve, shorter duration, lower equal-area resolution, documented tiled/chunked VAE, then isolated experimental kernels. Do not begin with `--gpu-only`, `--highvram`, driver/system-CUDA/pagefile changes, or accelerator stacking.

Stop before download/load when no credible OS/GPU path exists, required disk/RAM headroom is unavailable, the only path destabilizes a proven environment, licensing conflicts with use, or no experiment can answer a named question. Record the rejected path.

## 3. Port a graph by contract

Declare effective mode from attached inputs, not checkpoint name:

- no anchor: T2V/T2VA;
- first only: I2V/I2VA;
- first+last: FL2V/FL2VA;
- last only: L2V/L2VA;
- labeled identity/style/motion/audio assets: reference-to-video;
- source video plus strength/mask/control: V2V/editing.

For every case rebuild from a clean graph or explicitly remove undeclared first/last frames, images, masks, videos, audio, references, injected loaders, and control signals. A reused H3 I2VA API graph once leaked a stale first frame into intended T2VA and completed technically; the result was invalid. Optional-input reset is a locally reproduced workflow-specific rule.

Map common controls into the benchmark record and unique node fields into `parameters.model_specific`. Change one conceptual variable and retain the exact versioned graph/output evidence. Endpoint similarity, graph connectivity, and successful decode each prove only their own boundary.

H3 examples of non-transferable node contracts:

- Ref2VA API autogrow inputs require nested reference dictionaries and an audio VAE; flat inputs can validate then fail execution.
- Paired reference-video audio connectivity did not copy the source waveform.
- Motion Context requires its own paired audiovisual latent save/load index, repeated-head trim, raw lossless diagnostic audio, and seam tests; do not use `newest` for rerollable work.
- FL2VA/L2VA can share a checkpoint yet control different paths because attached endpoints define effective mode.

## 4. UI wrappers and community templates

Separate inference from ergonomics:

- Native official template: baseline authority.
- Tagged/simplified UI: may expose prompt/media/seed/duration/result from an already validated graph; improves usability, not output quality.
- Accelerator-packed community graph: a research catalog. Reconstruct one active branch at a time.

Pin source commit, inspect dependencies/network/API-key storage, use a separate venv/base and localhost-only binding, tag the proven graph rather than importing aged sample settings, and verify the resulting API graph/queue/media. A local MCWW wrapper inspection supported the UI pattern; a popular MBEDIT H3 Turbo graph depended on 19 absent node types and mixed active/bypassed acceleration layers, so it was not a drop-in controlled preset.

## 5. Acceptance gate

A port passes only when dependencies and exact artifacts resolve; effective mode matches the record; required repeat runs succeed; requested/effective media facts and resource boundaries are recorded; dense/critical/full-speed/delivery-crop review is performed as applicable; unavailable data and failures are explicit; and the source stable environment remains recoverable.

RTX 5080 measurements and launcher assets are examples only. For H3 on a new host, invoke `install-minimax-h3-local`, use its Custom launcher only with reviewed explicit flags, and create a new `hardware_specific` record.
