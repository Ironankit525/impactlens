import hashlib
from datetime import timedelta
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

from backend.ingest import WorkbookError, parse_workbook
from scripts.validate_workbook import inspect

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "PS04_Before_It_Breaks.xlsx"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def altered_workbook(tmp_path, sheet_number, cell_ref, value, formula=False):
    """Change only a disposable XML fixture; never save the supplied workbook."""
    destination = tmp_path / "mutated.xlsx"
    sheet_path = f"xl/worksheets/sheet{sheet_number}.xml"
    with ZipFile(SOURCE) as source, ZipFile(destination, "w") as output:
        for item in source.infolist():
            content = source.read(item.filename)
            if item.filename == sheet_path:
                tree = ET.fromstring(content)
                cell = tree.find(f".//{NS}c[@r='{cell_ref}']")
                assert cell is not None
                cell.clear()
                cell.set("r", cell_ref)
                if formula:
                    ET.SubElement(cell, f"{NS}f").text = "1+1"
                    ET.SubElement(cell, f"{NS}v").text = "2"
                elif value is not None:
                    cell.set("t", "inlineStr")
                    ET.SubElement(ET.SubElement(cell, f"{NS}is"), f"{NS}t").text = value
                content = ET.tostring(tree)
            output.writestr(item, content)
    return destination


def test_public_workbook_counts_provenance_and_timestamps(workbook_data):
    assert workbook_data.counts == {"Components": 60, "Dependencies": 107, "Telemetry": 600,
                                    "Changes": 36, "Rules": 6}
    assert len(workbook_data.sources) == 819
    assert len({s.source_id for s in workbook_data.sources}) == 819
    assert workbook_data.rules_match
    assert not workbook_data.warnings
    assert all(o.observed_at.utcoffset() == timedelta(hours=5, minutes=30)
               for o in workbook_data.observations)
    assert next(c for c in workbook_data.changes if c.change_id == "CH007").change.contract_key == "Data"
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == workbook_data.source_sha256


@pytest.mark.parametrize("sheet,cell,value,error", [
    (2, "A3", "S001", "duplicate component_id"),
    (3, "A3", "L001", "duplicate edge_id"),
    (3, "B2", "missing", "dangling consumer_id"),
    (3, "C2", "missing", "dangling provider_id"),
    (3, "D2", "Unexpected", "invalid canonical"),
    (3, "E2", "Hardd", "unsupported strength"),
    (3, "F2", "Unverified", "invalid canonical"),
    (4, "F2", "Unexpected", "invalid canonical"),
    (4, "B2", "bad-date", "invalid ISO timestamp"),
    (4, "E2", "many", "nonnegative integer"),
    (5, "B2", "missing", "dangling changed component"),
    (5, "C2", "Compatible", "unsupported change_type"),
    (2, "B1", "Name", "headers do not match"),
])
def test_source_rejections_have_context(tmp_path, sheet, cell, value, error):
    with pytest.raises(WorkbookError, match=error):
        parse_workbook(altered_workbook(tmp_path, sheet, cell, value))


def test_formula_rejected_even_with_cached_result(tmp_path):
    with pytest.raises(WorkbookError, match="formula/error rejected"):
        parse_workbook(altered_workbook(tmp_path, 4, "E2", None, formula=True))


def test_unresolved_telemetry_retained_without_new_topology(tmp_path):
    data = parse_workbook(altered_workbook(tmp_path, 4, "C2", "missing"))
    assert len(data.observations) == 600 and not data.observations[0].resolved
    assert len(data.dependencies) == 107
    assert any("1 unresolved" in warning for warning in data.warnings)


def test_missing_evidence_is_not_invented(tmp_path):
    data = parse_workbook(altered_workbook(tmp_path, 3, "F2", None))
    assert data.dependencies[0].evidence is None
    assert any("evidence unknown" in warning for warning in data.warnings)


def test_rules_drift_blocks_preview(tmp_path):
    workbook = altered_workbook(tmp_path, 6, "B2", "Changed rule")
    assert not parse_workbook(workbook).rules_match
    with pytest.raises(WorkbookError, match="Rules differ"):
        inspect(workbook, "CH001")


def test_readme_counts_are_diagnostics_not_forced_data(tmp_path):
    data = parse_workbook(altered_workbook(tmp_path, 1, "B7", "999"))
    assert len(data.components) == 60
    assert any("Components: measured 60" in warning for warning in data.warnings)


def test_readme_timezone_drift_rejected(tmp_path):
    with pytest.raises(WorkbookError, match="time convention differs"):
        parse_workbook(altered_workbook(tmp_path, 1, "B4", "UTC timestamps"))


def test_unknown_optional_metadata_can_be_inspected(tmp_path):
    workbook = altered_workbook(tmp_path, 2, "C2", None)
    assert inspect(workbook)["domains"]["Unknown"] == 1
    workbook = altered_workbook(tmp_path, 3, "F2", None)
    assert inspect(workbook)["dependency_evidence"]["Unknown"] == 1
