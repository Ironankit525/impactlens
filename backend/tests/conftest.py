from pathlib import Path

import pytest

from backend.ingest import parse_workbook

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def workbook_data():
    return parse_workbook(ROOT / "PS04_Before_It_Breaks.xlsx")
