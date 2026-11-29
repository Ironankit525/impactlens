"""Local-first impact simulation API backed by a private Supabase snapshot."""

import csv
import logging
import re
from contextlib import asynccontextmanager
from io import StringIO
from uuid import UUID

import psycopg
from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.responses import Response as FastAPIResponse
from fastapi.staticfiles import StaticFiles

from backend.engine.analyse import ExploratoryPreview, analyse
from backend.engine.policy import preview
from backend.github_scan import GitHubScanRequest, RepositoryScan, ScanError, scan_github
from backend.repository import Repository
from backend.schemas import IllustrativeRequest, SavedRun, SimulationRequest
from backend.settings import ROOT, Settings
from scripts.validate_workbook import inspect

logger = logging.getLogger(__name__)


def enforce_graph_limits(graph, config: Settings) -> None:
    """Reject unexpectedly large snapshots before policy traversal."""
    nodes = graph.number_of_nodes()
    edges = graph.number_of_edges()
    if nodes > config.max_graph_nodes or edges > config.max_graph_edges:
        raise HTTPException(
            413,
            (f"Dataset exceeds analysis limits: {nodes}/{config.max_graph_nodes} nodes, "
             f"{edges}/{config.max_graph_edges} edges"),
        )


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    database_url = config.database_url.get_secret_value()
    repo = Repository(database_url) if database_url else None

    def require_repo() -> Repository:
        if repo is None:
            raise HTTPException(503, "Database is not configured")
        return repo

    def database_error(exc: Exception):
        logger.warning("Database operation failed (%s)", type(exc).__name__)
        raise HTTPException(503, "Database is unavailable") from None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            app.state.workbook = inspect(config.resolved_workbook_path)
            app.state.workbook_error = None
        except Exception as exc:  # noqa: BLE001 - startup audit must never leak raw paths or secrets
            # Expose no local path, connection string or raw exception through HTTP/logs.
            logger.warning("Workbook startup validation failed (%s)", type(exc).__name__)
            app.state.workbook = None
            app.state.workbook_error = "Workbook validation failed; run the local validation command."
        yield
        if repo is not None:
            repo.close()

    app = FastAPI(title="ImpactLens", version="0.1.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=config.allowed_origins,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

    @app.get("/api/v1/health/live")
    def live():
        return {"status": "alive", "service": "ImpactLens"}

    @app.post("/api/v1/github/scan", response_model=RepositoryScan)
    def github_scan(request: GitHubScanRequest):
        try:
            return scan_github(request.url)
        except ScanError as exc:
            raise HTTPException(exc.status, str(exc)) from None

    @app.get("/api/v1/health/ready")
    def ready():
        if repo is None:
            return JSONResponse(status_code=503, content={"status": "not_ready", "database": "not_configured", "benchmark_enabled": False})
        try:
            datasets = repo.datasets()
            selected = next((d for d in datasets if str(d["id"]) == config.default_dataset_id), None)
            rules = repo.rulesets(selected["id"]) if selected else []
            valid_rule = any(str(r["id"]) == config.default_rule_set_id for r in rules)
            if selected and valid_rule:
                return {"status": "ready", "database": "connected", "dataset_id": selected["id"],
                        "rule_set_id": config.default_rule_set_id, "benchmark_enabled": False}
        except (psycopg.Error, OSError, ValueError) as exc:
            logger.warning("Readiness check failed (%s)", type(exc).__name__)
        return JSONResponse(status_code=503, content={"status": "not_ready", "database": "configured_not_verified", "benchmark_enabled": False})

    @app.get("/api/v1/setup")
    def setup():
        readiness = ready()
        return {
            "stage": "simulation", "service": "ImpactLens", "persistence_ready": isinstance(readiness, dict) and readiness.get("status") == "ready",
            "benchmark_enabled": False, "workbook": app.state.workbook,
            "workbook_error": app.state.workbook_error,
            "default_dataset_id": config.default_dataset_id or None,
            "default_rule_set_id": config.default_rule_set_id or None,
        }

    @app.get("/api/v1/datasets")
    def datasets():
        try:
            return require_repo().datasets()
        except psycopg.Error as exc:
            database_error(exc)

    @app.get("/api/v1/rulesets")
    def rulesets(dataset_id: UUID):
        try:
            return require_repo().rulesets(dataset_id)
        except psycopg.Error as exc:
            database_error(exc)

    @app.get("/api/v1/graph")
    def graph(dataset_id: UUID):
        try:
            components, dependencies = require_repo().graph_data(dataset_id)
            if not components:
                raise HTTPException(404, "Dataset not found")
            return {"dataset_id": dataset_id, "direction": "provider_to_consumer",
                    "components": components, "dependencies": dependencies}
        except psycopg.Error as exc:
            database_error(exc)

    @app.get("/api/v1/practice-changes")
    def practice_changes(dataset_id: UUID):
        try:
            return require_repo().practice_changes(dataset_id)
        except psycopg.Error as exc:
            database_error(exc)

    @app.get("/api/v1/evidence-gaps")
    def gaps(dataset_id: UUID):
        try:
            return require_repo().evidence_gaps(dataset_id)
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from None
        except psycopg.Error as exc:
            database_error(exc)

    @app.post("/api/v1/illustrative-preview", response_model=ExploratoryPreview)
    def illustrative_preview(request: IllustrativeRequest):
        """Unsaved possible/known consequence preview under illustrative-v1 only."""
        try:
            graph = require_repo().graph(request.dataset_id)
            if request.component_id not in graph:
                raise HTTPException(404, "Component not found in dataset")
            enforce_graph_limits(graph, config)
            result = analyse(graph, request.component_id, request.change)
            return ExploratoryPreview(dataset_id=request.dataset_id, analysis=result)
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from None
        except psycopg.Error as exc:
            database_error(exc)

    @app.post("/api/v1/simulations", response_model=SavedRun)
    def simulate(request: SimulationRequest, response: Response,
                 idempotency_key: str | None = Header(default=None, alias="Idempotency-Key")):
        repository = require_repo()
        if idempotency_key is not None and not re.fullmatch(r"[A-Za-z0-9_.:-]{8,128}", idempotency_key):
            raise HTTPException(422, "Idempotency-Key must be 8–128 safe characters")
        try:
            repository.validate_ruleset(request)
            graph = repository.graph(request.dataset_id)
            if request.component_id not in graph:
                raise HTTPException(404, "Component not found in dataset")
            enforce_graph_limits(graph, config)
            result = preview(graph, request.component_id, request.change)
            saved, created = repository.save_run(request, result, idempotency_key)
            response.status_code = 201 if created else 200
            return saved
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from None
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from None
        except psycopg.Error as exc:
            database_error(exc)

    @app.get("/api/v1/simulations/{run_id}")
    def simulation(run_id: UUID):
        try:
            result = require_repo().run(run_id)
            if result is None:
                raise HTTPException(404, "Simulation not found")
            return result
        except psycopg.Error as exc:
            database_error(exc)

    @app.get("/api/v1/simulations/{run_id}/export.csv")
    def export_simulation(run_id: UUID):
        try:
            saved = require_repo().run(run_id)
            if saved is None:
                raise HTTPException(404, "Simulation not found")
            out = StringIO()
            writer = csv.writer(out)
            writer.writerow(("run_id", "dataset_id", "rule_set_id", "mode", "rule_status",
                             "component_id", "risk_label", "classification", "minimum_depth",
                             "uncertainty_any", "evidence_strength", "risk_edge_path", "source_ids",
                             "uncertain_edge_path", "uncertain_source_ids"))
            for impact in saved["result"]["impacts"]:
                writer.writerow((str(saved["id"]), str(saved["dataset_id"]), str(saved["rule_set_id"]),
                                 "exploratory", saved["result"]["rule_status"], impact["component_id"],
                                 impact["risk_label"], impact["classification"], impact["minimum_depth"],
                                 impact["uncertainty_any"], impact.get("evidence_strength", ""),
                                 ";".join(impact["risk_edge_path"]), ";".join(impact["source_ids"]),
                                 ";".join(impact.get("uncertain_edge_path", ())),
                                 ";".join(impact.get("uncertain_source_ids", ()))))
            return FastAPIResponse(out.getvalue(), media_type="text/csv", headers={
                "Content-Disposition": f'attachment; filename="impactlens-exploratory-{run_id}.csv"',
                "X-ImpactLens-Rule-Status": "unverified",
            })
        except psycopg.Error as exc:
            database_error(exc)

    built_frontend = ROOT / "frontend" / "dist"
    if (built_frontend / "index.html").is_file():
        app.mount("/", StaticFiles(directory=built_frontend, html=True), name="frontend")

    return app


app = create_app()
