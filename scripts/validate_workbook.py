"""Usage: python -m scripts.validate_workbook [--change CH001] [--output work/report.json]."""

import argparse
import json
from collections import Counter
from pathlib import Path

from backend.engine.graph import build_graph, cycle_groups
from backend.engine.policy import preview
from backend.ingest import ROOT, WorkbookError, parse_workbook


def inspect(path: Path, change_id: str | None = None) -> dict:
    data = parse_workbook(path)
    graph = build_graph(data.components, data.dependencies)
    declared_pairs = {(e.provider_id, e.consumer_id) for e in data.dependencies}
    observed_pairs = {(o.provider_id, o.consumer_id) for o in data.observations if o.resolved}
    dates = sorted(o.observed_at for o in data.observations if o.observed_at is not None)
    result = {
        "validation": "passed", "source_sha256": data.source_sha256,
        "mapping_version": data.mapping_version, "counts": data.counts,
        "source_records": len(data.sources), "direction": "provider_to_consumer",
        "domains": dict(sorted(Counter(c.domain or "Unknown" for c in data.components).items())),
        "dependency_strengths": dict(sorted(Counter(e.dependency_kind for e in data.dependencies).items())),
        "dependency_evidence": dict(sorted(Counter(e.evidence or "Unknown" for e in data.dependencies).items())),
        "cycle_groups": cycle_groups(graph), "rules_match": data.rules_match,
        "rules": data.rules,
        "rule_status": "unverified", "benchmark_enabled": False,
        "persistence": "not_used_read_only", "warnings": data.warnings,
        "assumptions": data.assumptions,
        "telemetry": {
            "resolved_rows": sum(o.resolved for o in data.observations),
            "unresolved_rows": sum(not o.resolved for o in data.observations),
            "distinct_observed_pairs": len(observed_pairs),
            "declared_pairs_without_observation": len(declared_pairs - observed_pairs),
            "observed_pairs_without_declaration": len(observed_pairs - declared_pairs),
            "first_observed_at": dates[0].isoformat() if dates else None,
            "last_observed_at": dates[-1].isoformat() if dates else None,
            "note": "Pair coverage only; telemetry has no contract type and changes no benchmark edges.",
        },
    }
    if change_id:
        if not data.rules_match:
            raise WorkbookError("Rules differ from reviewed mapping; preview disabled")
        selected = next((change for change in data.changes if change.change_id == change_id), None)
        if selected is None:
            raise WorkbookError(f"Unknown public change ID: {change_id}")
        result["preview"] = preview(graph, selected.component_id, selected.change).model_dump(mode="json")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", nargs="?", type=Path, default=ROOT / "PS04_Before_It_Breaks.xlsx")
    parser.add_argument("--change")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.workbook, args.change)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Validation failed: {exc}\n")
    serialized = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized)
        print(f"Validated workbook; report written to {args.output}")
    else:
        print(serialized, end="")


if __name__ == "__main__":
    main()
