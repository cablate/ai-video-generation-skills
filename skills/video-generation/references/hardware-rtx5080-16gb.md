# RTX 5080 16GB measured operating envelope

Snapshot evidence: 2026-08-09 to 2026-08-10. This file contains host/resource facts only. H3 behavior belongs in `model-minimax-h3.md`; full record detail belongs in `benchmark-dataset.json`.

## Host and stable runtime

- Windows 11 Pro; Ryzen 7 7800X3D; 31.2GiB visible RAM.
- NVIDIA GeForce RTX 5080 16GB, compute capability 12.0; driver 610.88.
- Stable H3: ComfyUI 0.30.0, Python 3.13.14, PyTorch 2.13.0+cu130.
- Verified launch policy: `--windows-standalone-build --fast-disk --cache-none --disable-pinned-memory --reserve-vram 1.5`, Dynamic VRAM/offload, exclusive GPU, one queued job.
- Official H3 model/encoder/VAEs occupy about 39.6GB on disk.

Evidence is `locally_observed` for inventory and `locally_benchmarked` for exact runs. Do not transplant these numbers or flags to another GPU/RAM/driver/runtime.

## Native H3 0.4MP envelope

The proven five-second class is 864x480 or 480x864, 124 frames, 24fps. Across many native T2VA and conditioned runs:

| Native steps | Typical measured generation time | Operational role |
| ---: | ---: | --- |
| 6 | about 55.5s | category-specific disposable preview |
| 8 | about 65.7s in the measured curve | simple concept preview |
| 12 | about 85.8-90.9s; FL2VA about 101s | balanced fast review |
| 16 | about 15-19% faster than 20 in the six-point curve | intermediate refinement |
| 20 | about 126-136s warm; earlier cold/end-to-end proofs longer | native comparison/final candidate baseline |
| 28 | about 31-38% slower than 20 | non-default; no reliable repair gain |

Observed full-job peaks were generally about 14.6-15.6GB and were not monotonic with steps. Lower steps save denoising time, not resident model/decode memory. The video VAE can be the peak stage. Keep games, a second CUDA workload, and concurrent H3 jobs closed.

Conditioned fit on the exact host:

- I2VA/L2VA add roughly five seconds over T2VA at common step tiers; FL2VA can add more.
- One matched football control was a much heavier I2VA outlier: T2VA-12 completed in 94.22s/15,621MiB with 5,992.5MiB minimum free RAM, while I2VA-12 completed in 165.40s/15,661MiB with only 2,277.2MiB minimum free RAM. It repaired the single-ball topology and improved net response but introduced cones. Do not turn this ordered single run into a universal 75.5% I2VA timing penalty; do treat it as proof that visual conditioning can consume system-RAM/offload headroom even when peak VRAM is nearly unchanged.
- One to three match-size Ref2VA images fit sequentially, peaking about 14.6-15.5GB; reference count did not materially change 6/12-step time and added about five seconds in one 20-step pair.
- Reference video alone versus video+one image at 12 steps both took about 90.9s and 14.66GB in one controlled pair. This is not a universal headroom guarantee.
- Close multi-person, one-hand placement, cloth, and collision matrices fit without OOM at 6/12/20. Visual/contact quality, not host fit, selected the tier.
- A 243-frame, 24fps, about 10.125s H3 generation fits, but duration remains an explicit resource variable.
- The separate official Ref2VA checkpoint matched image-role case completed at 12/20 steps in 94.28/138.89s; observed peak was at least 15,257MiB at 12 and 15,284MiB at 20. `ref_image_size=match`, one job, and exclusive GPU remain the measured 16GB lane.

## Resolution and continuation

- A single native 1152x640, 124-frame, 12-step case completed in 191.75s at an observed 13,727MiB, versus 85.80s for 864x480. It cost 123.48% more for 77.78% more pixels and did not prove greater common-size useful detail. Lower sampled peak likely reflects offload behavior, not a new low-memory mode.
- H3 Motion Context v0.2.0 at native 20 steps fit sequentially: warm clip A 125.11s/15,424MiB and context clip B 163.92s/15,472MiB. It creates no headroom; keep it isolated and exclusive.

## Optional layers measured here

### FirstBlockCache

At native 20 steps, Safe saved 36.3% on a particle product and 29.3% on a fox jump. Peak changed non-monotonically (down in one, up in the other) and output trajectory/audio/detail changed. Safe is a same-seed-QA acceleration candidate, not lossless or low-VRAM. Fast saved 45.5% on one product but lost late particle density.

### Official H3 VAE streaming commit

ComfyUI commit `2a68ce33b4c9ea6ee4283e618a74560cefb32694` was isolated from stable `b1693ecba9f5b65f8c80ab36b195ab963ec92413`. Five- and fifteen-second 0.4MP controls were byte/decoded exact and essentially time/peak neutral; the 15s pair was 252.43/252.38s and 13,347/13,348MiB. It proves compatibility/pixel preservation, not a 0.4MP performance win. Reopen only for a VAE-residency hypothesis at higher resolution, batch, or input-video encode/decode.

### Pinned memory

Disabled warm baseline was 85.86s/14,642MiB; enabled cold/warm were 85.87/85.81s and 14,478/14,779MiB with decoded-exact output. Peak RAM telemetry failed, so post-run free RAM is not a substitute. Stable remains disabled on 32GB.

### Spectrum and Turbo candidates

- Spectrum v0.2.5 saved 25.6% and 26.8% full-job time in high-motion and low-motion same-seed 20-step cases. Peak delta changed sign (+603MiB, then -155MiB), so it is not a measured VRAM-saving mode. Its offline archive used 1,894.8MiB system RAM.
- Turbo v4-600 EMA at 6 steps completed matched low-motion and fast-motion T2VA cases in 60.05s and 61.89s versus native-20 at 126.03s and 130.09s; both saved 52.4%. The football candidate peaked at 15,222MiB versus native 14,739MiB, proving again that Turbo is not a low-VRAM mode; `low_vram=off` was used. Fast event readability and impact/goal audio timing survived the second case, while exact object count and net physics failed in both arms. This proves fit only for the pinned T2VA graph; newer-nightly, Ref2VA, identity-sensitive work and long clips remain separate gates.

### MuseTalk and SeedVR2

- MuseTalk 1.5 isolated Python 3.10/PyTorch cu130: 243-frame warm run 48.26s/8,603MiB; fresh one-command replay 56.807s/9,201MiB. Run sequentially after H3.
- SeedVR2 3B FP8 isolated Python 3.12/PyTorch cu130: full 243-frame 480x864 -> 1080x1944 restoration completed in 827.93s; complete crop/assembly/validation 853.88s. Highest sampled whole-GPU reading 12,452MiB; VAE decode dominated time. A 48-frame pilot with other GPU residency measured 14,098MiB and must not be treated as isolated allocation.

## Memory interpretation and safety

- Record the maximum across text encode, denoise, video/audio decode, and post—not sampler allocation alone.
- System RAM/offload/pagefile, driver, CUDA, ComfyUI commit, kernels, resolution, frames, reference dimensions, and competing processes are part of the result.
- Use sequential model downloads and jobs. Preserve RAM for offload and temporary model/download state.
- AC sleep/hibernate were disabled at the snapshot; this does not protect against power loss, forced update, process termination, or network failure.
- A successful fit does not waive semantic, temporal, audio, or delivery QA.

## Other model families

Wan2.2, FramePack, HunyuanVideo, LTX, Mochi, and other fit notes are external research in `model-landscape.md`. Their presence is not authorization to install or run them. Use `portability.md` and create a new host-specific proof when authorized.
