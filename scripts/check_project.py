"""Validate the canonical task register and its published progress totals."""

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    text = (ROOT / "PROJECT.md").read_text()
    register = text.split("## 5. Task register and roadmap", 1)[1].split("## 6.", 1)[0]
    rows = [line.split("|")[1:-1] for line in register.splitlines()
            if re.match(r"\| [A-Z]+-\d+ \|", line)]
    tasks = {row[0].strip(): row[2].strip() for row in rows}
    assert len(tasks) == len(rows) == 36, "Expected 36 unique registered tasks"
    assert set(tasks.values()) <= {"Completed", "In Progress", "Pending", "Blocked"}
    states = Counter(tasks.values())
    baseline = {"REV-01", "REF-01", "REF-02", "DOC-01"}
    app_completed = sum(status == "Completed" for task, status in tasks.items() if task not in baseline)
    expected = f"**{states['Completed']}/36 Completed = {states['Completed'] / 36:.1%}**"
    assert expected in text, f"Missing current total: {expected}"
    expected_app = f"**{app_completed}/32 Completed = {app_completed / 32:.1%}**"
    assert expected_app in text, f"Missing current application total: {expected_app}"
    assert f"{states['In Progress']} In Progress, {states['Pending']} Pending, {states['Blocked']} Blocked" in text
    phase_tasks = {
        "P0": ["MAP-01", "SPEC-01"], "P1": ["SET-01", "SET-02"],
        "P2": ["DB-01", "DATA-01", "DATA-02", "DATA-03"],
        "P3": ["GRAPH-01", "GRAPH-02", "DISC-01"],
        "P4": ["POL-01", "POL-02", "CONF-01"], "P5": ["API-01", "API-02", "API-03"],
        "P6": ["UI-01", "UI-02", "UI-03"], "P7": ["EXP-01", "INT-01"],
        "P8": ["TEST-01", "TEST-02", "TEST-03", "EVAL-01"],
        "P9": ["REL-01", "REL-02", "REL-03"], "P10": ["FINAL-01", "FINAL-02", "FINAL-03"],
    }
    for phase, ids in phase_tasks.items():
        count = sum(tasks[task] == "Completed" for task in ids)
        line = next(line for line in text.splitlines() if line.startswith(f"| {phase}:"))
        assert f"| {count}/{len(ids)} | {count / len(ids):.1%} |" in line, phase
    for path in ("AGENTS.md", "README.md", "config/workbook_mapping.json", "backend/main.py",
                 "backend/engine/graph.py", "frontend/package-lock.json", "requirements.lock",
                 "docs/evaluation.md", "docs/demo.md", "docs/submission.md",
                 "fixtures/public_rule_cases.json"):
        assert (ROOT / path).is_file(), path
    assert not (ROOT / "PROJECT_STATE.md").exists()
    result = {"status": "passed", "tasks": len(tasks), "counts": dict(states),
              "application_completed": app_completed}
    destination = ROOT / "work/validation/documentation_check.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
