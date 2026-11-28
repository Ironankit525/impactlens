"""Read-only workbook parsing; admin-only publication lives in publish.py."""

import hashlib
import json
from datetime import datetime
from io import BytesIO
from pathlib import Path
from zoneinfo import ZoneInfo

import openpyxl
from pydantic import ValidationError

from backend.schemas import (
    Change,
    Component,
    Dependency,
    Observation,
    PracticeChange,
    SourceRecord,
    WorkbookData,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAPPING = ROOT / "config/workbook_mapping.json"


class WorkbookError(ValueError):
    """Invalid source data, with sheet/row context and no database side effects."""


def text(value, location: str, *, optional: bool = False) -> str | None:
    if value is None or value == "":
        if optional:
            return None
        raise WorkbookError(f"{location}: required value is missing")
    if not isinstance(value, str) or value != value.strip():
        raise WorkbookError(f"{location}: expected text without surrounding whitespace")
    return value


def integer(value, location: str) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise WorkbookError(f"{location}: expected a nonnegative integer")
    return value


def timestamp(value, location: str) -> datetime | None:
    if value is None:
        return None
    try:
        result = value if isinstance(value, datetime) else datetime.fromisoformat(value)
    except (ValueError, TypeError) as exc:
        raise WorkbookError(f"{location}: invalid ISO timestamp") from exc
    if result.tzinfo is not None:
        raise WorkbookError(f"{location}: expected the workbook's local IST timestamp")
    return result.replace(tzinfo=ZoneInfo("Asia/Kolkata"))


def parse_workbook(path: Path, mapping_path: Path = DEFAULT_MAPPING) -> WorkbookData:
    mapping = json.loads(mapping_path.read_text())
    source_bytes = path.read_bytes()
    workbook = openpyxl.load_workbook(BytesIO(source_bytes), read_only=True, data_only=False)
    sources, rows, warnings = [], {}, []
    try:
        missing = set(mapping["headers"]) - set(workbook.sheetnames)
        if missing:
            raise WorkbookError(f"Missing required sheets: {', '.join(sorted(missing))}")
        for sheet in workbook:
            values = []
            for row_number, cells in enumerate(sheet.iter_rows(), start=1):
                for cell in cells:
                    if cell.data_type in ("f", "e"):
                        raise WorkbookError(f"{sheet.title}!{cell.coordinate}: formula/error rejected")
                values.append((row_number, [c.value for c in cells]))
            if sheet.title not in mapping["headers"]:
                warnings.append(f"Additional sheet retained only in source file: {sheet.title}")
                continue
            expected = mapping["headers"][sheet.title]
            if not values or values[0][1] != expected:
                raise WorkbookError(f"{sheet.title}!1: headers do not match mapping")
            rows[sheet.title] = []
            for row_number, values_row in values[1:]:
                if all(value is None for value in values_row):
                    continue
                if len(values_row) != len(expected):
                    raise WorkbookError(f"{sheet.title}!{row_number}: unexpected column count")
                payload = dict(zip(expected, values_row, strict=True))
                source_id = f"{sheet.title}!{row_number}"
                # ISO serialization retains source local time; observation gets explicit IST below.
                raw = {k: v.isoformat() if isinstance(v, datetime) else v for k, v in payload.items()}
                sources.append(SourceRecord(source_id=source_id, sheet_name=sheet.title,
                                            row_number=row_number, record_kind=sheet.title,
                                            payload=raw))
                rows[sheet.title].append((source_id, payload))
    finally:
        workbook.close()

    readme = {}
    for _, row in rows["Readme"]:
        key, value = row.values()
        readme[key] = value
    if readme.get("Time convention") != mapping["time_convention"]:
        raise WorkbookError("Readme: time convention differs from reviewed mapping")

    def records(sheet, id_column):
        seen = set()
        for location, row in rows[sheet]:
            record_id = text(row[id_column], f"{location}/{id_column}")
            if record_id in seen:
                raise WorkbookError(f"{location}: duplicate {id_column} {record_id}")
            seen.add(record_id)
            yield location, row

    def optional(row, key, loc):
        return text(row[key], f"{loc}/{key}", optional=True)

    components, dependencies, changes, observations = [], [], [], []
    location = "workbook"
    try:
        for location, row in records("Components", "component_id"):
            components.append(Component(
                id=row["component_id"], name=text(row["name"], location),
                domain=optional(row, "domain", location), kind=optional(row, "type", location),
                criticality=optional(row, "criticality", location), source_id=location,
                attrs={key: optional(row, key, location) for key in ("version", "owner")},
            ))
        component_ids = {c.id for c in components}
        for location, row in records("Dependencies", "edge_id"):
            for key in ("consumer_id", "provider_id"):
                if row[key] not in component_ids:
                    raise WorkbookError(f"{location}: dangling {key}")
            strength = row["strength"]
            if strength is None:
                strength = "Unknown"
                warnings.append(f"{location}: blank strength mapped explicitly to unknown")
            if strength not in mapping["strengths"]:
                raise WorkbookError(f"{location}: unsupported strength {strength!r}")
            dependencies.append(Dependency(
                edge_id=row["edge_id"], consumer_id=row["consumer_id"],
                provider_id=row["provider_id"], dependency_kind=mapping["strengths"][strength],
                contract_key=row["contract_type"], evidence=row["evidence"], source_ids=(location,),
            ))
            if dependencies[-1].contract_key is None or dependencies[-1].evidence is None:
                warnings.append(f"{location}: contract or evidence unknown; preview is unavailable")
        for location, row in records("Changes", "change_id"):
            if row["component_id"] not in component_ids:
                raise WorkbookError(f"{location}: dangling changed component")
            if row["change_type"] not in mapping["change_types"]:
                raise WorkbookError(f"{location}: unsupported change_type {row['change_type']!r}")
            changes.append(PracticeChange(
                change_id=row["change_id"], component_id=row["component_id"],
                change=Change(**mapping["change_types"][row["change_type"]],
                              description=optional(row, "description", location)),
                source_id=location, original_change_type=row["change_type"],
                urgency=optional(row, "urgency", location),
            ))
        for location, row in records("Telemetry", "observation_id"):
            resolved = row["consumer_id"] in component_ids and row["provider_id"] in component_ids
            latency = row["latency_ms"]
            if latency is not None and (isinstance(latency, bool)
                                        or not isinstance(latency, (int, float))):
                raise WorkbookError(f"{location}: latency_ms must be numeric or blank")
            observations.append(Observation(
                observation_id=row["observation_id"],
                observed_at=timestamp(row["timestamp"], location),
                consumer_id=optional(row, "consumer_id", location),
                provider_id=optional(row, "provider_id", location),
                calls=integer(row["calls"], location), status=row["status"], latency_ms=latency,
                source_id=location, resolved=resolved,
            ))
        rules = {row["rule"]: text(row["description"], loc)
                 for loc, row in records("Rules", "rule")}
    except ValidationError as exc:
        fields = ", ".join(".".join(map(str, error["loc"])) for error in exc.errors())
        raise WorkbookError(f"{location}: invalid canonical fields: {fields}") from exc

    counts = {sheet: len(data) for sheet, data in rows.items() if sheet != "Readme"}
    for sheet, count in counts.items():
        if readme.get(sheet) != count:
            warnings.append(f"{sheet}: measured {count}; Readme declares {readme.get(sheet)}")
    rules_match = rules == mapping["rules"]
    if not rules_match:
        warnings.append("Rules differ from reviewed mapping; public-rule preview is disabled")
    unresolved = sum(not observation.resolved for observation in observations)
    if unresolved:
        warnings.append(f"{unresolved} unresolved telemetry rows retained; no inferred topology added")
    if any(o.observed_at is None for o in observations):
        warnings.append("Some observations have unknown time; freshness cannot be inferred")
    return WorkbookData(
        source_sha256=hashlib.sha256(source_bytes).hexdigest(),
        mapping_version=mapping["mapping_version"], components=tuple(components),
        dependencies=tuple(dependencies), observations=tuple(observations), changes=tuple(changes),
        sources=tuple(sources), rules=rules, rules_match=rules_match, counts=counts,
        warnings=tuple(warnings), assumptions=tuple(mapping["assumptions"].values()),
    )
