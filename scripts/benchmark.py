"""Measure local preview compute and in-process HTTP+Supabase replay latency.

These are engineering timings, not official accuracy or production SLO evidence.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from fastapi.testclient import TestClient

from backend.engine.policy import preview
from backend.main import create_app
from backend.repository import Repository
from backend.schemas import Change
from backend.settings import Settings


def summary(values: list[float]) -> dict:
    return {"runs": len(values), "p50_ms": round(statistics.median(values), 2),
            "p95_ms": round(statistics.quantiles(values, n=20, method="inclusive")[18], 2),
            "max_ms": round(max(values), 2)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--runs', type=int, default=12)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.runs < 5 or args.runs > 100:
        parser.error('runs must be 5–100')
    settings = Settings()
    repo = Repository(settings.database_url.get_secret_value())
    graph = repo.graph(UUID(settings.default_dataset_id))
    change = Change(type='unavailable', description='Latency replay check')
    engine_ms = []
    for _ in range(100):
        start = time.perf_counter()
        preview(graph, 'S036', change)
        engine_ms.append((time.perf_counter() - start) * 1000)
    request = {'dataset_id': settings.default_dataset_id, 'rule_set_id': settings.default_rule_set_id,
               'component_id': 'S036', 'mode': 'exploratory', 'change': change.model_dump(mode='json')}
    api_ms = []
    with TestClient(create_app(settings)) as client:
        assert client.post('/api/v1/simulations', json=request).status_code in (200, 201)
        for _ in range(args.runs):
            start = time.perf_counter()
            response = client.post('/api/v1/simulations', json=request)
            api_ms.append((time.perf_counter() - start) * 1000)
            assert response.status_code == 200
    repo.close()
    report = {'measured_at_utc': datetime.now(UTC).isoformat(),
              'machine': {'os': platform.system(), 'arch': platform.machine(),
                          'python': platform.python_version()},
              'scope': 'in-process FastAPI TestClient with live remote Supabase; repeated saved-run replay; no browser network or official scoring',
              'engine': summary(engine_ms), 'api_replay': summary(api_ms),
              'benchmark_accuracy': 'unverified'}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
