"""Opt-in live check that a newer workbook snapshot cannot alter an older run.

Publishes one deterministic, disposable workbook variant to Supabase. Repeated runs
reuse that snapshot. The supplied workbook is only read, never modified.
"""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from dotenv import dotenv_values
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.publish import publish
from backend.settings import ROOT, Settings

SHEET = "xl/worksheets/sheet2.xml"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
VARIANT_NAME = "Snapshot isolation fixture component"


def make_variant(source: Path, target: Path) -> None:
    """Change only the first component name in an isolated XLSX copy."""
    with ZipFile(source) as original, ZipFile(target, "w") as variant:
        for item in original.infolist():
            payload = original.read(item.filename)
            if item.filename == SHEET:
                tree = ET.fromstring(payload)
                cell = tree.find(f".//{NS}c[@r='B2']")
                if cell is None:
                    raise AssertionError("Expected Components!B2 in workbook")
                cell.clear()
                cell.set("r", "B2")
                cell.set("t", "inlineStr")
                ET.SubElement(ET.SubElement(cell, f"{NS}is"), f"{NS}t").text = VARIANT_NAME
                payload = ET.tostring(tree)
            variant.writestr(item, payload)


def request_from_first_change(client: TestClient, dataset_id: str, rule_set_id: str) -> dict:
    response = client.get("/api/v1/practice-changes", params={"dataset_id": dataset_id})
    assert response.status_code == 200, response.status_code
    first = response.json()[0]["payload"]
    return {"dataset_id": dataset_id, "rule_set_id": rule_set_id,
            "component_id": first["component_id"], "mode": "exploratory", "change": first["change"]}


def main() -> None:
    settings = Settings()
    admin_url = dotenv_values(ROOT / ".env").get("IMPORT_DATABASE_URL")
    assert admin_url and settings.database_url.get_secret_value(), "Admin/runtime database URLs required"
    old_id = settings.default_dataset_id
    old_rules_id = settings.default_rule_set_id
    assert old_id and old_rules_id, "Default snapshot and rule-set IDs required"

    with TestClient(create_app(settings)) as client:
        old_graph_response = client.get("/api/v1/graph", params={"dataset_id": old_id})
        assert old_graph_response.status_code == 200, old_graph_response.status_code
        old_graph = old_graph_response.json()
        old_request = request_from_first_change(client, old_id, old_rules_id)
        saved_response = client.post("/api/v1/simulations", json=old_request)
        assert saved_response.status_code in (200, 201), saved_response.status_code
        old_run = saved_response.json()

        with TemporaryDirectory(prefix="impactlens-snapshot-") as temp:
            variant_path = Path(temp) / "snapshot_isolation_fixture.xlsx"
            make_variant(ROOT / "PS04_Before_It_Breaks.xlsx", variant_path)
            new_id, new_rules_id, created = publish(
                variant_path, ROOT / "config/workbook_mapping.json", admin_url
            )

        assert new_id != old_id and new_rules_id != old_rules_id
        datasets_response = client.get("/api/v1/datasets")
        assert datasets_response.status_code == 200, datasets_response.status_code
        assert {old_id, new_id} <= {str(row["id"]) for row in datasets_response.json()}

        old_graph_again = client.get("/api/v1/graph", params={"dataset_id": old_id})
        new_graph_response = client.get("/api/v1/graph", params={"dataset_id": new_id})
        assert old_graph_again.status_code == new_graph_response.status_code == 200
        new_graph = new_graph_response.json()
        assert old_graph_again.json() == old_graph
        assert len(old_graph["components"]) == len(new_graph["components"]) == 60
        assert len(old_graph["dependencies"]) == len(new_graph["dependencies"]) == 107
        old_components = {item["id"]: item for item in old_graph["components"]}
        new_components = {item["id"]: item for item in new_graph["components"]}
        changed_ids = {key for key in old_components if old_components[key]["name"] != new_components[key]["name"]}
        assert len(changed_ids) == 1
        assert new_components[next(iter(changed_ids))]["name"] == VARIANT_NAME

        old_run_again = client.get(f"/api/v1/simulations/{old_run['id']}")
        assert old_run_again.status_code == 200 and old_run_again.json() == old_run
        old_replay = client.post("/api/v1/simulations", json=old_request)
        assert old_replay.status_code == 200 and old_replay.json() == old_run

        new_request = request_from_first_change(client, new_id, new_rules_id)
        new_response = client.post("/api/v1/simulations", json=new_request)
        assert new_response.status_code in (200, 201), new_response.status_code
        new_run = new_response.json()
        assert new_run["id"] != old_run["id"]
        assert new_run["dataset_id"] == new_id and new_run["rule_set_id"] == new_rules_id
        assert old_run["dataset_id"] == old_id and old_run["rule_set_id"] == old_rules_id
        assert all(item["component_id"] in old_components for item in old_run["result"]["impacts"])
        print(f"Snapshot isolation passed: old/new snapshots and pinned runs remain distinct; variant_created={created}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - do not print credential-bearing DB errors
        raise SystemExit(f"Snapshot isolation failed: {type(exc).__name__}, "
                         f"SQLSTATE={getattr(exc, 'sqlstate', None)}") from None
