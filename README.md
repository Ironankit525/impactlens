# ImpactLens

ImpactLens is a local-first PS-04 pre-change impact simulator. It imports the public workbook into a private Supabase Postgres schema, traces provider-to-consumer dependencies, saves deterministic exploratory runs, and shows paths, source evidence, uncertainty, and recommended checks. It also compares declared relationships with sampled telemetry without changing benchmark topology. It does **not** claim official benchmark accuracy or predict production outages.

Read [PROJECT.md](PROJECT.md) for the current task register and handover. The team plan is three members and 22 build hours.
Current architecture, timed walkthrough and release checklist are in [docs/architecture.md](docs/architecture.md), [docs/demo.md](docs/demo.md) and [docs/submission.md](docs/submission.md).

For a screen-by-screen walkthrough and annotated cases, open the [illustrated project guide](guide.md). A single presenter can use the [five-minute demo script](docs/solo-demo.md).

## Start the project

Verified with Python 3.12.12/3.12.14 and Node 26. Dependencies are locked in `requirements.lock` and `frontend/package-lock.json`.

```sh
uv venv --python 3.12 .venv
uv pip sync --python .venv/bin/python --cache-dir work/cache/uv requirements.lock
npm --prefix frontend ci --cache work/cache/npm
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```sh
npm --prefix frontend run dev
```

Open http://127.0.0.1:5173/ for the landing page, then choose **Open workspace** or go to `/workspace.html`. The workspace loads the published dataset, offers manual or workbook practice changes, runs a saved exploratory simulation, and highlights witness paths. Saved links use `/workspace.html#run=<run UUID>`; older root `/#run=...` links redirect with their run ID preserved. Each run loads its pinned snapshot and rule set, including historical component names.

`landing_page.html` at project root is the landing source. Vite reads it through its HTML transform and builds both `dist/index.html` and `dist/workspace.html`; update that source and rebuild rather than editing generated output. The workspace styles live in frontend/src/App.css and frontend/src/index.css. Both pages use the orange and charcoal theme with local font fallbacks.

For a one-process local demo, run `npm --prefix frontend run build`, start only the backend, then open http://127.0.0.1:8000/. FastAPI serves the built UI and API on the same loopback origin.

The ignored `.env` in this checkout contains the admin import URL, a generated restricted runtime URL, and selected dataset/rule-set IDs. **Never commit or expose `.env`.** If setting up a new project, copy `.env.example`, add the Supabase Session pooler admin URI (URL-encode special password characters), then run:

```sh
.venv/bin/python -m scripts.bootstrap_supabase
.venv/bin/python -m backend.publish
```

Set `DEFAULT_DATASET_ID` and `DEFAULT_RULE_SET_ID` in `.env` to the IDs printed by the publisher. Bootstrap applies `supabase/migrations/001_initial.sql` only if the schema is absent, creates a restricted `impactlens_api` role, and saves its generated password to ignored `.env`. Keep the admin URL out of the app runtime and browser. The schema is private and `anon`/`authenticated` have no usage grants. Restrict the backend to loopback until hosted access controls are designed.

This repository is packaged and accepted as a **local hackathon demo**. It has no hosted authentication layer. Do not bind it to a public interface or deploy it externally without adding an access gate, rate/body limits at the edge, managed secrets and a rotated Supabase admin password. The API rejects analysis snapshots above 5,000 nodes or 20,000 edges; these defaults are configurable through `.env`.

## GitHub dependency analysis

Open **Workspace → GitHub** and paste a public repository URL such as `https://github.com/Ironankit525/impactlens`. Select **Scan repository**, choose a file and click **Trace file impact**. Follow the arrows from the imported file to its importers, or use the results table to open the exact import line at the scanned commit.

After pushing a change to the repository's default branch, select **Refresh and compare** in the same tab. ImpactLens compares the two commit snapshots and traces files downstream of added, modified or removed source files. Use **View commit → Previous commit** to inspect consumers of a removed file.

The scanner parses Python imports and relative JavaScript/TypeScript imports, including re-exports and literal `import()` and `require()` calls. It resolves common file and index paths plus Python packages at the root and under `src`. Coverage is limited to supported source files and resolvable imports. Custom aliases, runtime calls, dependency manifests, private repositories and unpushed edits are outside this version. Scans use the public GitHub API and can hit its rate limits. The scanner rejects archives above 12 MiB, individual source files above 256 KiB or repositories above 240 supported files and reports files it could not parse. Comparison history lives in the browser tab. No Supabase configuration is needed for this workspace.

## API

- `GET /api/v1/health/live` and `/health/ready`: process and actual database/dataset readiness.
- `POST /api/v1/github/scan` accepts `{"url":"https://github.com/OWNER/REPOSITORY"}` and returns the scanned commit, file fingerprints and import locations.
- `GET /api/v1/setup`, `/datasets`, `/rulesets?dataset_id=…`, `/graph?dataset_id=…`, `/practice-changes?dataset_id=…`, `/evidence-gaps?dataset_id=…`: input data, source audit, and telemetry review candidates.
- `POST /api/v1/simulations`: `{dataset_id, rule_set_id, component_id, mode: "exploratory", change: {type, contract_key, description}}`. First save returns 201; replay returns 200. Optional `Idempotency-Key` rejects reuse with different input (409).
- `POST /api/v1/illustrative-preview`: `{dataset_id, component_id, change}`. Returns a separate **unsaved** `illustrative-v1` analysis with possible and known consequence, uncertainty and witness paths. It is an engineering preview, not the public R1–R6 result or a benchmark submission.
- `GET /api/v1/simulations/{id}`: retrieve an immutable saved result.
- `GET /api/v1/simulations/{id}/export.csv`: export pinned exploratory pairs with `rule_status=unverified` in every row; this is not an official benchmark submission.

Use the interactive FastAPI docs at http://127.0.0.1:8000/docs for exact field schemas. Repeated identical requests under the same engine version return the same run. Benchmark mode responds 409 until official expected outputs are available for validation. Exploratory simulations already use the final project decisions for R2 and R5.

## Verify

```sh
.venv/bin/python -m pytest -q
npm --prefix frontend test
.venv/bin/python -m scripts.smoke_supabase
.venv/bin/python -m scripts.validate_workbook --output work/validation/workbook_audit.json
npm --prefix frontend run build
.venv/bin/python scripts/check_project.py
```

The live smoke checks readiness, counts (60 components, 107 dependencies, 36 practice changes), saved/retrieved idempotent runs, evidence fields, and the benchmark guard. It requires a working `.env` and network. Unit tests run without Supabase. `python -m scripts.validate_workbook` audits the untouched workbook and can generate local rule previews.

For an opt-in live dataset-version isolation check, run `.venv/bin/python -m scripts.check_snapshot_isolation`. It publishes a deterministic workbook variant as a second immutable Supabase snapshot on first use, verifies that the original graph and saved run remain unchanged, and reuses that variant on later runs. It never edits the supplied workbook or prints credentials.

Use `.venv/bin/python -m scripts.benchmark --runs 10 --output work/validation/latency.json` to measure pure graph computation and saved-run API replay against the live database. On this machine, a 4-connection pool measured 0.49 s p50 / 0.71 s p95 for the live API replay; this is local engineering evidence, not an official score.

Known limits: the user finalized the ideal R5 order and first-hop Schema-incompatible-to-Data mapping as the project's deterministic interpretations. The public preview records an uncertain alternative witness separately from its displayed consequence. The separate illustrative endpoint reports possible and known consequence plus ordinal source evidence; freshness remains unknown because the workbook has no authoritative as-of date. These choices are not organizer rulings, both policies remain officially unverified, and no held-out answer file was used. Official benchmark export and hosted authentication are intentionally unavailable.

## Team and disclosure

The 22-hour plan assigns Member A to data/API, Member B to graph/rules/evidence and Member C to frontend/integration, with final verification shared. Replace these labels with actual names in `docs/submission.md` before submission. The solution uses the organizer workbook, the libraries listed in the lock files, Supabase Postgres, and AI-assisted development/review. The deterministic engine, mappings, tests and documentation are stored in this repository and remain inspectable; no AI model decides impact labels at runtime.
