import argparse
import datetime as dt
import json
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description="Append one completed record to a benchmark dataset.")
    parser.add_argument("dataset")
    parser.add_argument("record")
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    dataset = load(dataset_path)
    record = load(args.record)
    experiment_id = record.get("experiment_id")
    if not experiment_id:
        raise SystemExit("Record has no experiment_id.")
    if any(item.get("experiment_id") == experiment_id for item in dataset.get("records", [])):
        raise SystemExit(f"Duplicate experiment_id: {experiment_id}")
    if not record.get("performance", {}).get("success") and not record.get("performance", {}).get("technical_error"):
        raise SystemExit("Incomplete record: success is false but technical_error is empty.")

    dataset.setdefault("records", []).append(record)
    dataset["generated_at"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    dataset_path.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"dataset": str(dataset_path.resolve()), "records": len(dataset["records"]), "added": experiment_id}, indent=2))


if __name__ == "__main__":
    main()
