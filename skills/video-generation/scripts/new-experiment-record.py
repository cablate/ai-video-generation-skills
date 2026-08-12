import argparse
import json
from copy import deepcopy
from datetime import datetime
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a cross-model video benchmark record.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--id", required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--workflow", required=True)
    parser.add_argument("--task", default="T2V")
    parser.add_argument("--category", default="unspecified")
    args = parser.parse_args()

    template_path = Path(__file__).resolve().parents[1] / "assets" / "experiment-record-template.json"
    record = deepcopy(json.loads(template_path.read_text(encoding="utf-8")))
    record["experiment_id"] = args.id
    record["recorded_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    record["research_question"] = args.question
    record["system"]["model"]["name"] = args.model
    record["system"]["workflow"]["name"] = args.workflow
    record["task"] = {"type": args.task, "category": args.category}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
