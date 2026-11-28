"""Restricted-role reads and immutable simulation writes for one published snapshot."""

from __future__ import annotations

import hashlib
import json
from uuid import UUID, uuid5

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

from backend.engine.evidence import evidence_gaps
from backend.engine.graph import build_graph
from backend.schemas import (
    Component,
    Dependency,
    PreviewResult,
    SavedRun,
    SimulationRequest,
    StoredResult,
)

RUN_NAMESPACE = UUID("4e3519cc-092e-4b6d-99ae-85d7a44bdd41")


class Repository:
    def __init__(self, url: str):
        self.url = url
        self._graph_cache: dict[UUID, tuple[tuple[Component, ...], tuple[Dependency, ...]]] = {}
        self.pool = (ConnectionPool(conninfo=url, min_size=0, max_size=4, timeout=8,
                                    kwargs={"connect_timeout": 8, "sslmode": "require", "row_factory": dict_row})
                     if url.startswith(("postgresql://", "postgres://")) else None)

    def connect(self):
        return (self.pool.connection() if self.pool is not None else
                psycopg.connect(self.url, connect_timeout=8, sslmode="require", row_factory=dict_row))

    def close(self) -> None:
        if self.pool is not None:
            self.pool.close()

    def datasets(self) -> list[dict]:
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,source_sha256,mapping_version,imported_at,manifest FROM impactlens.dataset_versions ORDER BY imported_at DESC")
            return cur.fetchall()

    def rulesets(self, dataset_id: UUID) -> list[dict]:
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,dataset_id,name,mode,status,rules_sha256 FROM impactlens.rule_sets WHERE dataset_id=%s ORDER BY name", (dataset_id,))
            return cur.fetchall()

    def graph_data(self, dataset_id: UUID) -> tuple[tuple[Component, ...], tuple[Dependency, ...]]:
        if dataset_id in self._graph_cache:
            return self._graph_cache[dataset_id]
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,name,domain,kind,criticality,attrs FROM impactlens.components WHERE dataset_id=%s ORDER BY id", (dataset_id,))
            components = tuple(Component(id=r["id"], name=r["name"], domain=r["domain"], kind=r["kind"],
                                         criticality=r["criticality"], attrs=r["attrs"],
                                         source_id=r["attrs"]["source_id"]) for r in cur.fetchall())
            cur.execute("SELECT d.edge_id,d.provider_id,d.consumer_id,d.dependency_kind,d.origin,d.contract_key,d.attrs,"
                        " COALESCE(array_agg(e.source_id ORDER BY e.source_id) FILTER (WHERE e.source_id IS NOT NULL), ARRAY[]::text[]) AS source_ids"
                        " FROM impactlens.dependencies d LEFT JOIN impactlens.edge_evidence e"
                        " ON e.dataset_id=d.dataset_id AND e.edge_id=d.edge_id"
                        " WHERE d.dataset_id=%s GROUP BY d.dataset_id,d.edge_id ORDER BY d.edge_id", (dataset_id,))
            dependencies = tuple(Dependency(edge_id=r["edge_id"], provider_id=r["provider_id"],
                                            consumer_id=r["consumer_id"], dependency_kind=r["dependency_kind"],
                                            origin=r["origin"], contract_key=r["contract_key"],
                                            evidence=r["attrs"]["evidence"], source_ids=tuple(r["source_ids"]))
                                 for r in cur.fetchall())
            if len(self._graph_cache) >= 4:
                self._graph_cache.pop(next(iter(self._graph_cache)))
            self._graph_cache[dataset_id] = (components, dependencies)
            return components, dependencies

    def graph(self, dataset_id: UUID):
        components, dependencies = self.graph_data(dataset_id)
        if not components:
            raise LookupError("Dataset not found")
        return build_graph(components, dependencies)

    def validate_ruleset(self, request: SimulationRequest) -> None:
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT mode,status FROM impactlens.rule_sets WHERE dataset_id=%s AND id=%s",
                        (request.dataset_id, request.rule_set_id))
            row = cur.fetchone()
            if row is None:
                raise LookupError("Rule set not found for dataset")
            if request.mode != row["mode"]:
                raise ValueError("Requested mode does not match rule set")
            if request.mode == "benchmark" or row["status"] != "unverified":
                raise ValueError("Benchmark mode is disabled pending official interpretation")

    def save_run(self, request: SimulationRequest, result: PreviewResult,
                 idempotency_key: str | None = None) -> tuple[dict, bool]:
        request_json = request.model_dump(mode="json")
        encoded = json.dumps(request_json, sort_keys=True, separators=(",", ":")).encode()
        request_hash = hashlib.sha256(encoded).hexdigest()
        digest = hashlib.sha256((result.engine_version + ":" + request_hash).encode()).hexdigest()
        key = idempotency_key or digest
        run_id = uuid5(RUN_NAMESPACE, key + ":" + digest)
        stored_result = StoredResult.model_validate(result.model_dump(exclude={"mode", "persisted"}))
        result_json = stored_result.model_dump(mode="json")
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("INSERT INTO impactlens.simulation_runs"
                        " (id,dataset_id,rule_set_id,component_id,idempotency_key,request_sha256,request_json,result_json,result_schema_version,engine_version)"
                        " VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (idempotency_key) DO NOTHING",
                        (run_id, request.dataset_id, request.rule_set_id, request.component_id, key, request_hash,
                         Jsonb(request_json), Jsonb(result_json), result.schema_version, result.engine_version))
            created = cur.rowcount == 1
            cur.execute("SELECT id,dataset_id,rule_set_id,request_sha256,engine_version,request_json,result_json,created_at FROM impactlens.simulation_runs WHERE idempotency_key=%s", (key,))
            row = cur.fetchone()
            if row is None:
                raise RuntimeError("Saved run could not be read")
            if row["request_sha256"] != request_hash or row["engine_version"] != result.engine_version:
                raise ValueError("Idempotency key already belongs to a different request or engine version")
            saved = SavedRun(id=row["id"], dataset_id=row["dataset_id"], rule_set_id=row["rule_set_id"],
                             request=SimulationRequest.model_validate(row["request_json"]),
                             result=StoredResult.model_validate(row["result_json"]),
                             created_at=row["created_at"])
            return saved.model_dump(mode="json"), created

    def run(self, run_id: UUID) -> dict | None:
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,dataset_id,rule_set_id,request_json,result_json,created_at FROM impactlens.simulation_runs WHERE id=%s", (run_id,))
            row = cur.fetchone()
            if row is None:
                return None
            envelope = {"id": row["id"], "dataset_id": row["dataset_id"],
                        "rule_set_id": row["rule_set_id"], "request": row["request_json"],
                        "result": row["result_json"], "created_at": row["created_at"], "persisted": True}
            return (SavedRun.model_validate(envelope).model_dump(mode="json")
                    if row["result_json"].get("schema_version", 0) >= 3 else envelope)

    def practice_changes(self, dataset_id: UUID) -> list[dict]:
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT change_id,component_id,payload FROM impactlens.practice_changes WHERE dataset_id=%s ORDER BY change_id", (dataset_id,))
            return cur.fetchall()

    def evidence_gaps(self, dataset_id: UUID) -> dict:
        components, dependencies = self.graph_data(dataset_id)
        if not components:
            raise LookupError("Dataset not found")
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT source_id,payload->>'provider_id' AS provider_id,"
                        " payload->>'consumer_id' AS consumer_id FROM impactlens.source_records"
                        " WHERE dataset_id=%s AND sheet_name='Telemetry' ORDER BY source_id", (dataset_id,))
            return evidence_gaps({c.id for c in components}, dependencies, cur.fetchall())
