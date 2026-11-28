from pathlib import Path

import networkx as nx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import SecretStr, ValidationError

from backend.main import create_app, enforce_graph_limits
from backend.settings import Settings

ROOT = Path(__file__).resolve().parents[2]


def settings(**kwargs):
    return Settings(_env_file=None, workbook_path=ROOT / "PS04_Before_It_Breaks.xlsx", **kwargs)


def test_local_startup_and_honest_readiness():
    with TestClient(create_app(settings(database_url=SecretStr("")))) as client:
        assert client.get("/api/v1/health/live").status_code == 200
        ready = client.get("/api/v1/health/ready")
        assert ready.status_code == 503
        assert ready.json()["database"] == "not_configured"
        setup = client.get("/api/v1/setup").json()
        assert setup["workbook"]["counts"]["Components"] == 60
        assert setup["benchmark_enabled"] is False
        assert setup["persistence_ready"] is False
        assert client.post("/api/v1/simulations", json={}).status_code == 422
        assert client.post("/api/v1/illustrative-preview", json={}).status_code == 422
        assert client.post("/api/v1/illustrative-preview", json={
            "dataset_id": "00000000-0000-0000-0000-000000000001",
            "component_id": "S001", "change": {"type": "unavailable"},
        }).status_code == 503


def test_configured_secret_is_neither_exposed_nor_treated_as_verified():
    secret = "test-only-secret-marker"
    with TestClient(create_app(settings(database_url=SecretStr(secret)))) as client:
        ready = client.get("/api/v1/health/ready")
        assert ready.status_code == 503
        assert ready.json()["database"] == "configured_not_verified"
        for path in ("/api/v1/health/live", "/api/v1/health/ready", "/api/v1/setup", "/openapi.json"):
            assert secret not in client.get(path).text
        failed = client.post("/api/v1/simulations", json={
            "dataset_id": "00000000-0000-0000-0000-000000000001",
            "rule_set_id": "00000000-0000-0000-0000-000000000002",
            "component_id": "S001", "mode": "exploratory",
            "change": {"type": "unavailable", "contract_key": None},
        })
        assert failed.status_code == 503
        assert secret not in failed.text


def test_missing_workbook_does_not_crash_liveness_or_expose_path(tmp_path):
    config = Settings(_env_file=None, workbook_path=tmp_path / "private-path.xlsx")
    with TestClient(create_app(config)) as client:
        assert client.get("/api/v1/health/live").status_code == 200
        response = client.get("/api/v1/setup")
        assert response.json()["workbook"] is None
        assert response.json()["workbook_error"]
        assert "private-path" not in response.text


def test_local_cors_allowlist():
    with TestClient(create_app(settings())) as client:
        allowed = client.get("/api/v1/setup", headers={"Origin": "http://127.0.0.1:5173"})
        assert allowed.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
        denied = client.get("/api/v1/setup", headers={"Origin": "https://unrelated.invalid"})
        assert "access-control-allow-origin" not in denied.headers


def test_graph_limits_fail_before_analysis():
    graph = nx.MultiDiGraph()
    graph.add_nodes_from(("A", "B"))
    graph.add_edge("A", "B", key="L1")
    enforce_graph_limits(graph, settings(max_graph_nodes=2, max_graph_edges=1))
    with pytest.raises(HTTPException) as error:
        enforce_graph_limits(graph, settings(max_graph_nodes=1, max_graph_edges=1))
    assert error.value.status_code == 413 and "2/1 nodes" in error.value.detail
    graph.add_edge("B", "A", key="L2")
    with pytest.raises(HTTPException) as error:
        enforce_graph_limits(graph, settings(max_graph_nodes=2, max_graph_edges=1))
    assert error.value.status_code == 413 and "2/1 edges" in error.value.detail
    with pytest.raises(ValidationError):
        settings(max_graph_nodes=0)
