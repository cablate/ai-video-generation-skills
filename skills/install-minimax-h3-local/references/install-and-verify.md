# Installation and verification reference

## Contents

1. Proven baseline and portability boundary
2. Safety and target layout
3. Host inspection
4. Portable ComfyUI
5. Official model set
6. Download reliability
7. Launcher and workflow
8. Runtime verification
9. Troubleshooting

## 1. Proven baseline and portability boundary

The measured fallback is Windows 11 Pro, Ryzen 7 7800X3D, 32GB RAM, RTX 5080 16GB (compute capability 12.0), driver 610.88, ComfyUI 0.30.0, Python 3.13.14, PyTorch 2.13.0+cu130. Its 864x480, 124-frame, 24fps, 20-step native H3 proof completed without OOM: approximately 124 seconds diffusion, 156.99 seconds end-to-end, about 14.3-14.5GB during sampling and 15.8GB at video-VAE peak. Evidence is hardware/runtime-specific and not a prediction for another machine.

On a different host, repeat inspection, current-source research, archive/runtime/file verification, and one minimal decode proof. Do not copy 5080 flags, dimensions, or model variants until the actual GPU, RAM, driver, official requirements, and offload path have been reviewed. Use `scripts/new-h3-launcher.ps1 -Profile Custom`; it adds only explicit operator-supplied flags. A concrete unsupported-runtime, memory, disk, or model-fit result is a valid stop condition.

## 2. Safety and target layout

Use an independent environment so existing Stable Diffusion or ComfyUI installations remain untouched:

```text
%USERPROFILE%\AI\MiniMax-H3\
├── downloads\
└── ComfyUI_windows_portable\
```

Require at least 100GB free for the core FL2VA baseline, caches, outputs, and temporary download state. Its four official weights occupy about 39.5GB; the portable environment adds several GB. The separate official Ref2VA diffusion checkpoint adds about 19.5GiB (20,970,379,616 bytes), so keep materially more free space when R2V is required.

If 7-Zip is absent, obtain the current x64 build from `https://www.7-zip.org/` or install it with an already trusted Windows package manager. Verify `7z i` or `7z --help` succeeds before downloading the portable archive. Do not substitute an unknown repackaged binary.

Do not install system CUDA just because `nvcc` is absent. Portable PyTorch ships its required CUDA runtime. Driver compatibility and `torch.cuda.is_available()` are the actual checks.

## 3. Host inspection

Run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\inspect-host.ps1
```

For RTX 50-series, confirm compute capability `(12, 0)` through embedded PyTorch after extraction. A modern driver may display a newer "CUDA Version" in `nvidia-smi` than PyTorch's compiled CUDA runtime; that is normal.

For 32GB RAM, keep downloads sequential. Windows automatic pagefile can prove the baseline, but 64-96GB is a sensible later recommendation for high-resolution/long-duration or experimental models. Changing it requires administrator authority and a restart.

## 4. Portable ComfyUI

Check the current official ComfyUI release and its NVIDIA portable assets. For the proven 2026-08 baseline:

```text
Release: v0.30.0
Asset: ComfyUI_windows_portable_nvidia.7z
Published size: 2,110,797,220 bytes
Python: 3.13.14
PyTorch: 2.13.0+cu130
```

Known URL:

```text
https://github.com/Comfy-Org/ComfyUI/releases/download/v0.30.0/ComfyUI_windows_portable_nvidia.7z
```

Prefer a newer official release only after confirming native H3 nodes and Blackwell/CUDA support. Verify the archive's exact size and run:

```powershell
$targetRoot = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'AI\MiniMax-H3'
7z t C:\path\to\ComfyUI_windows_portable_nvidia.7z
7z x C:\path\to\ComfyUI_windows_portable_nvidia.7z "-o$targetRoot" -y
```

Require `Everything is Ok` before extraction/use. If the release publishes a SHA-256 checksum, verify it too. If it does not, explicitly record that provenance was checked through the official GitHub release, published byte size, HTTPS, and the archive integrity test; do not claim cryptographic source authentication.

Test the embedded runtime:

```powershell
.\python_embeded\python.exe -s -c "import sys,torch; print(sys.version); print(torch.__version__,torch.version.cuda); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0)); print(torch.cuda.get_device_capability(0)); print(torch.cuda.get_device_properties(0).total_memory/1024**3)"
```

## 5. Official model sets

Repository: `Comfy-Org/MiniMax-H3`. Choose by route; the presence of `MiniMaxH3ReferenceToVideo` does not make the FL2VA checkpoint the official Ref2VA model.

Core T2VA/I2VA/FL2VA/L2VA route:

```text
diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors
text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors
vae/minimax_h3_video_vae_fp16.safetensors
vae/minimax_h3_audio_vae_fp32.safetensors
```

Known-good metadata:

| File | Bytes | SHA-256 |
|---|---:|---|
| FL2VA pruned INT8 | 20,970,379,616 | `e889202c41dafb67b10d67b97f0d8541508036a6090af23425a5c2615d03c47a` |
| Qwen3-VL 32B NVFP4 | 15,687,142,551 | `35a88d51044231fe332301d7a62aa81e3f2cba62febeb446e2c1e3e0ef76f2c6` |
| Video VAE FP16 | 5,207,808,496 | `7c1f131492e7eddacaac9069a61b81bdd39de5cc96561e677c5eab1cdce5e522` |
| Audio VAE FP32 | 605,254,808 | `8e505d95dd1561d47abd43d4238fd40d9bb1ae9e147ed0a4cba778d76ae4db48` |

Add for the official R2V/Ref2VA route:

| File | Bytes | SHA-256 |
|---|---:|---|
| Ref2VA pruned INT8 | 20,970,379,616 | `9255f52b6677845ad238f20dfaafa94727053694127ab7f255c048f0f9365779` |

The official ComfyUI workflow documentation explicitly assigns `minimax_h3_ref2va_pruned_int8_convrot.safetensors` to R2V and says it is a different weight set from FL2VA. Do not report a ReferenceToVideo-node run using FL2VA weights as official Ref2VA performance.

Confirm the embedded Python can import `huggingface_hub`:

```powershell
.\python_embeded\python.exe -s -c "import huggingface_hub; print(huggingface_hub.__version__)"
```

If it is missing, install it only into the portable embedded Python:

```powershell
.\python_embeded\python.exe -s -m pip install huggingface_hub
```

Then use the embedded Python sequential downloader:

```powershell
$userProfile = [Environment]::GetFolderPath('UserProfile')
$skillRoot = Join-Path $userProfile '.codex\skills\install-minimax-h3-local'
$portableRoot = Join-Path $userProfile 'AI\MiniMax-H3\ComfyUI_windows_portable'
.\python_embeded\python.exe (Join-Path $skillRoot 'scripts\download-models.py') --portable-root $portableRoot
```

For official Ref2VA as well:

```powershell
.\python_embeded\python.exe (Join-Path $skillRoot 'scripts\download-models.py') --portable-root $portableRoot --include-ref2va
```

Then run:

```powershell
powershell -ExecutionPolicy Bypass -File (Join-Path $skillRoot 'scripts\verify-models.ps1') -PortableRoot $portableRoot
```

Add `-IncludeRef2VA` when that route is installed and required.

## 6. Download reliability

- Use resume-capable tools and verify hashes after every large transfer.
- Hugging Face Xet may stage chunks before the final `.safetensors` appears; absence of a growing destination file is not proof of a stall.
- Download one model at a time on 32GB hosts. Four parallel Xet downloads can push RAM dangerously low.
- A segmented aria2 file can show its full logical size before all blocks arrive. Completion requires the `.aria2` state file to disappear and the process to exit successfully.
- Signed Hugging Face range URLs may return 403 after expiry. Restart against the original `resolve/main` URL to obtain fresh signatures and resume.
- Windows aria2 can hit Schannel `80090301` with many parallel TLS ranges. Preserve the control file and resume with `-x 1 -s 1`; one connection may be faster and more stable.
- Ensure an old `curl` or aria2 process is not still writing the same destination before testing or hashing.

## 7. Launcher and workflow

Copy assets:

```powershell
$userProfile = [Environment]::GetFolderPath('UserProfile')
$skillRoot = Join-Path $userProfile '.codex\skills\install-minimax-h3-local'
$portableRoot = Join-Path $userProfile 'AI\MiniMax-H3\ComfyUI_windows_portable'
$workflowRoot = Join-Path $portableRoot 'ComfyUI\user\default\workflows'
Copy-Item (Join-Path $skillRoot 'assets\run_minimax_h3.bat') (Join-Path $portableRoot 'run_minimax_h3.bat')
New-Item -ItemType Directory -Force $workflowRoot
Copy-Item (Join-Path $skillRoot 'assets\MiniMax-H3-5080-stable.json') (Join-Path $workflowRoot 'MiniMax-H3-5080-stable.json')
```

The launcher deliberately uses:

```text
--fast-disk --cache-none --disable-pinned-memory --reserve-vram 1.5
```

Do not add `--gpu-only`, `--highvram`, or `--disable-dynamic-vram` on a 16GB baseline.

## 8. Runtime verification

Start hidden for automation and redirect stdout/stderr to separate logs. Query:

```powershell
Invoke-RestMethod http://127.0.0.1:8188/system_stats
Invoke-RestMethod http://127.0.0.1:8188/object_info
```

Require native nodes such as:

```text
EmptyMiniMaxH3LatentAV
MiniMaxH3ImageToVideo
MiniMaxH3ReferenceToVideo
MiniMaxH3SigmaShift
```

Confirm the four core filenames occur in `/object_info`; when testing R2V, also require the exact Ref2VA checkpoint filename. Logs should report CUDA, DynamicVRAM support, async weight offloading, and native quantized operations.

## 9. Troubleshooting

- **Windows CP950/emoji import crash:** before launching an isolated source checkout or validation tool from embedded Python, set `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`. A custom node or UTF-8 skill file can otherwise fail during import/read even though its code and dependencies are valid. Treat this as a launcher encoding boundary, not a reason to rewrite source files into a legacy code page.
- **CUDA unavailable or wrong GPU:** stop. Do not download 40GB until the portable runtime recognizes the target GPU.
- **Archive locked:** identify the exact downloader process. Stop only that verified process, then retest.
- **OOM during diffusion:** close GPU-heavy apps, restart ComfyUI, retain 864x480/5s, and verify launcher flags.
- **VAE peak near 16GB:** a brief peak can occur even with `--reserve-vram`; treat a successful decode as valid, but avoid concurrent GPU apps.
- **System RAM low:** stop parallel downloads/generation, use sequential model download, and consider a larger pagefile only with user authority.
- **No templates shown:** load the copied workflow from the left Workflows panel; do not depend on the online template browser.
- **Testing FirstBlockCache or another custom accelerator:** use an isolated server, storage tree, database, and port; pin and inspect the source, run its tests, and leave the stable 8188 custom-node set untouched until a same-seed quality-adjusted A/B passes.
- **Different-GPU uncertainty:** do not lower steps as a substitute for memory-fit evidence. Reduce duration/resolution/reference load only as a named diagnostic, record the exact error/peak, and rebuild a hardware-specific baseline.
