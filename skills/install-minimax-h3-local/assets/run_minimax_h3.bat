@echo off
setlocal
cd /d "%~dp0"

rem RTX 5080 16 GB / 32 GB RAM: favor NVMe-backed dynamic offload.
set "PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True"

echo Starting ComfyUI for MiniMax-H3...
echo Close this window or press Ctrl+C to stop the server.
python_embeded\python.exe -s ComfyUI\main.py --windows-standalone-build --fast-disk --cache-none --disable-pinned-memory --reserve-vram 1.5

echo.
echo ComfyUI has stopped.
pause
endlocal
