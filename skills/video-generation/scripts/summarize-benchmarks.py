import json
import statistics
import sys
from collections import Counter
from pathlib import Path


data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
records = data["records"]
times = [r["performance"]["generation_time_s"] for r in records if r["performance"]["generation_time_s"] is not None]
vram = [r["performance"]["vram_peak_mib"] for r in records if r["performance"]["vram_peak_mib"] is not None]
summary = {
    "records": len(records),
    "models": Counter(r["system"]["model"]["name"] for r in records),
    "tasks": Counter(r["task"]["type"] for r in records),
    "evidence_levels": Counter(r["evidence_level"] for r in records),
    "successes": sum(bool(r["performance"]["success"]) for r in records),
    "generation_time_s": {"mean": statistics.mean(times), "min": min(times), "max": max(times)} if times else None,
    "vram_peak_mib": {"mean": statistics.mean(vram), "min": min(vram), "max": max(vram)} if vram else None,
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
