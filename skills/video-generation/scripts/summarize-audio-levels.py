import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Summarize measured audio RMS/peak values from benchmark records.")
    parser.add_argument("dataset")
    parser.add_argument("--family", default=None, help="Optional exact model.family filter")
    parser.add_argument("--target-rms", type=float, default=-18.0)
    parser.add_argument("--peak-ceiling", type=float, default=-1.0)
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    dataset = json.loads(Path(args.dataset).read_text(encoding="utf-8-sig"))
    rows = []
    for record in dataset.get("records", []):
        if not record.get("performance", {}).get("success"):
            continue
        family = record.get("system", {}).get("model", {}).get("family")
        if args.family and family != args.family:
            continue
        output = record.get("output", {})
        rms = output.get("audio_rms_dbfs")
        peak = output.get("audio_peak_dbfs")
        if rms is None or peak is None:
            continue
        desired_gain = args.target_rms - float(rms)
        headroom_gain = args.peak_ceiling - float(peak)
        rows.append({
            "experiment_id": record["experiment_id"],
            "category": record.get("task", {}).get("category"),
            "rms_dbfs": float(rms),
            "peak_dbfs": float(peak),
            "desired_gain_db": round(desired_gain, 2),
            "peak_limited_simple_gain_db": round(min(desired_gain, headroom_gain), 2),
            "needs_dynamics_processing": desired_gain > headroom_gain + 0.01,
        })

    if not rows:
        raise SystemExit("No matching successful records with audio RMS and peak measurements.")

    groups = defaultdict(list)
    for row in rows:
        groups[row["category"]].append(row)

    summary = {
        "family_filter": args.family,
        "records": len(rows),
        "target_rms_dbfs": args.target_rms,
        "peak_ceiling_dbfs": args.peak_ceiling,
        "rms_dbfs": {
            "min": min(row["rms_dbfs"] for row in rows),
            "max": max(row["rms_dbfs"] for row in rows),
            "median": round(statistics.median(row["rms_dbfs"] for row in rows), 2),
            "span_db": round(max(row["rms_dbfs"] for row in rows) - min(row["rms_dbfs"] for row in rows), 2),
        },
        "peak_dbfs": {
            "min": min(row["peak_dbfs"] for row in rows),
            "max": max(row["peak_dbfs"] for row in rows),
        },
        "records_needing_dynamics_processing": sum(row["needs_dynamics_processing"] for row in rows),
        "by_category": {
            category: {
                "records": len(values),
                "rms_min": min(row["rms_dbfs"] for row in values),
                "rms_max": max(row["rms_dbfs"] for row in values),
                "peak_max": max(row["peak_dbfs"] for row in values),
            }
            for category, values in sorted(groups.items())
        },
        "rows": rows,
        "warning": "RMS dBFS is not LUFS. Use integrated loudness and true-peak measurement for final platform delivery.",
    }

    rendered = json.dumps(summary, ensure_ascii=False, indent=2)
    if args.json_path:
        Path(args.json_path).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
