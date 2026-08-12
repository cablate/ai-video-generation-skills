import json
import sys
from pathlib import Path


EVIDENCE = {
    "external_claim", "understood", "observation", "hypothesis", "locally_reproduced",
    "locally_benchmarked", "cross_model_tested", "generalized", "recommended",
}
SCOPES = {
    "model_agnostic_hypothesis", "model_family", "model_specific", "workflow_specific",
    "hardware_specific", "external_claim",
}
TASKS = {
    "T2V", "I2V", "FL2V", "L2V", "V2V", "editing", "extension", "animation",
    "audio_driven", "lip_sync", "upscale", "interpolation", "delivery", "other",
}
REQUIRED = {
    "experiment_id", "recorded_at", "research_question", "hypothesis", "knowledge_scope",
    "evidence_level", "task", "system", "inputs", "parameters", "performance", "output",
    "evaluation", "findings", "provenance",
}


def validate_record(record: dict, index: int) -> list[str]:
    errors = []
    missing = REQUIRED - record.keys()
    if missing:
        errors.append(f"record[{index}] missing: {sorted(missing)}")
        return errors
    if record["evidence_level"] not in EVIDENCE:
        errors.append(f"record[{index}] invalid evidence_level")
    if record["knowledge_scope"] not in SCOPES:
        errors.append(f"record[{index}] invalid knowledge_scope")
    if record.get("task", {}).get("type") not in TASKS:
        errors.append(f"record[{index}] invalid task.type")
    model_specific = record.get("parameters", {}).get("model_specific")
    if not isinstance(model_specific, dict):
        errors.append(f"record[{index}] parameters.model_specific must be object")
    scores = record.get("evaluation", {}).get("scores", {})
    if not isinstance(scores, dict):
        errors.append(f"record[{index}] evaluation.scores must be object")
    else:
        for name, value in scores.items():
            if value is not None and (not isinstance(value, (int, float)) or not 1 <= value <= 5):
                errors.append(f"record[{index}] score {name} must be null or 1..5")
    if not isinstance(record.get("findings", {}).get("failure_codes"), list):
        errors.append(f"record[{index}] findings.failure_codes must be array")
    return errors


def main() -> int:
    path = Path(sys.argv[1])
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("records"), list):
        print("dataset must be an object with a records array", file=sys.stderr)
        return 1
    errors = []
    ids = []
    for index, record in enumerate(data["records"]):
        if not isinstance(record, dict):
            errors.append(f"record[{index}] must be object")
            continue
        errors.extend(validate_record(record, index))
        ids.append(record.get("experiment_id"))
    duplicates = sorted({value for value in ids if value is not None and ids.count(value) > 1})
    if duplicates:
        errors.append(f"duplicate experiment_id: {duplicates}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(json.dumps({"valid": True, "records": len(data["records"]), "schema_version": data.get("schema_version")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
