"""Admin-only, idempotent workbook publication into one immutable Supabase snapshot."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from uuid import UUID, uuid5

import psycopg
from dotenv import dotenv_values
from psycopg.types.json import Jsonb

from backend.ingest import DEFAULT_MAPPING, ROOT, parse_workbook

NAMESPACE = UUID("8f32667d-4071-4c76-91ee-54d3f40598f1")


def publish(path: Path, mapping_path: Path, admin_url: str) -> tuple[str, str, bool]:
    data = parse_workbook(path, mapping_path)
    mapping = json.loads(mapping_path.read_text())
    rules_bytes = json.dumps(data.rules, sort_keys=True, separators=(",", ":")).encode()
    rules_hash = hashlib.sha256(rules_bytes).hexdigest()
    dataset_id = str(uuid5(NAMESPACE, f"{data.source_sha256}:{data.mapping_version}"))
    rules_id = str(uuid5(NAMESPACE, f"{dataset_id}:{rules_hash}:public-rule-preview"))
    source_times = {ob.source_id: ob.observed_at for ob in data.observations}
    manifest = {
        "source_filename": path.name,
        "source_sha256": data.source_sha256,
        "mapping_version": data.mapping_version,
        "counts": data.counts,
        "source_record_count": len(data.sources),
        "warnings": data.warnings,
        "assumptions": data.assumptions,
        "rules_match": data.rules_match,
    }
    with psycopg.connect(admin_url, connect_timeout=10, sslmode="require") as conn:
        if not conn.pgconn.ssl_in_use:
            raise RuntimeError("Import TLS was not negotiated")
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM impactlens.dataset_versions WHERE source_sha256=%s AND mapping_version=%s", (data.source_sha256, data.mapping_version))
            existing = cur.fetchone()
            if existing:
                cur.execute("SELECT id,definition FROM impactlens.rule_sets WHERE dataset_id=%s AND id=%s", (existing[0], rules_id))
                existing_rules = cur.fetchone()
                if not existing_rules:
                    raise RuntimeError("Existing snapshot lacks expected rule set")
                if existing_rules[1].get("mapping") != mapping:
                    raise RuntimeError("Mapping contents changed without a mapping_version bump")
                return str(existing[0]), rules_id, False
            cur.execute("INSERT INTO impactlens.dataset_versions (id,source_sha256,mapping_version,manifest) VALUES (%s,%s,%s,%s)", (dataset_id, data.source_sha256, data.mapping_version, Jsonb(manifest)))
            cur.executemany("INSERT INTO impactlens.components (dataset_id,id,name,domain,kind,criticality,attrs) VALUES (%s,%s,%s,%s,%s,%s,%s)", [
                (dataset_id, c.id, c.name, c.domain, c.kind, c.criticality, Jsonb({**c.attrs, "source_id": c.source_id}))
                for c in data.components
            ])
            cur.executemany("INSERT INTO impactlens.source_records (dataset_id,source_id,record_kind,sheet_name,row_number,observed_at,payload) VALUES (%s,%s,%s,%s,%s,%s,%s)", [
                (dataset_id, s.source_id, s.record_kind, s.sheet_name, s.row_number, source_times.get(s.source_id), Jsonb(s.payload))
                for s in data.sources
            ])
            cur.executemany("INSERT INTO impactlens.dependencies (dataset_id,edge_id,provider_id,consumer_id,dependency_kind,origin,contract_key,attrs) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", [
                (dataset_id, e.edge_id, e.provider_id, e.consumer_id, e.dependency_kind, e.origin, e.contract_key, Jsonb({"evidence": e.evidence}))
                for e in data.dependencies
            ])
            cur.executemany("INSERT INTO impactlens.edge_evidence (dataset_id,edge_id,source_id) VALUES (%s,%s,%s)", [
                (dataset_id, e.edge_id, sid) for e in data.dependencies for sid in e.source_ids
            ])
            cur.execute("INSERT INTO impactlens.rule_sets (dataset_id,id,name,mode,status,rules_sha256,definition) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (dataset_id, rules_id, "public-rule-preview", "exploratory", "unverified", rules_hash,
                         Jsonb({"rules": data.rules, "mapping": mapping, "assumptions": data.assumptions})))
            cur.executemany("INSERT INTO impactlens.practice_changes (dataset_id,change_id,component_id,source_id,payload) VALUES (%s,%s,%s,%s,%s)", [
                (dataset_id, c.change_id, c.component_id, c.source_id, Jsonb(c.model_dump(mode="json")))
                for c in data.changes
            ])
    return dataset_id, rules_id, True


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish the validated public workbook via admin-only connection")
    parser.add_argument("--file", type=Path, default=ROOT / "PS04_Before_It_Breaks.xlsx")
    parser.add_argument("--mapping", type=Path, default=DEFAULT_MAPPING)
    args = parser.parse_args()
    url = dotenv_values(ROOT / ".env").get("IMPORT_DATABASE_URL")
    if not url:
        parser.exit(2, "IMPORT_DATABASE_URL is missing from ignored .env\n")
    try:
        dataset_id, rules_id, created = publish(args.file, args.mapping, url)
    except Exception as exc:  # noqa: BLE001 - CLI must not print a credential-bearing exception
        parser.exit(1, f"Import failed: {type(exc).__name__}, SQLSTATE={getattr(exc, 'sqlstate', None)}\n")
    print(json.dumps({"dataset_id": dataset_id, "rule_set_id": rules_id, "created": created,
                      "rule_status": "unverified", "benchmark_enabled": False}))


if __name__ == "__main__":
    main()
