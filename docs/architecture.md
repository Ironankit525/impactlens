# ImpactLens implementation architecture

Current build: local, loopback-only, three-person / 22-hour PS-04 MVP. The reviewed guide in `outputs/` is a design reference; `PROJECT.md` records live progress.

```mermaid
flowchart LR
  W[Public PS-04 workbook] --> I[Admin-only parser and publisher]
  I --> P[(Supabase Postgres private impactlens schema)]
  B[Browser React/Vite] --> A[FastAPI on loopback]
  A --> R[Restricted impactlens_api role]
  R --> P
  A --> G[Frozen directed MultiDiGraph]
  G --> E[Bounded rule-state traversal]
  E --> P
  E --> B
```

The workbook has explicit `provider_id` and `consumer_id`; edges run **provider → consumer** for impact. `MultiDiGraph` keeps parallel edges distinct by `edge_id`. A change filters the first hop by contract for incompatible changes, then traverses downstream edges without enumerating every simple path. A finite `(component, risk tier)` state set terminates cycles. Root is included as High; downstream counts exclude root. Risk uses the public R1–R6 preview with two **unverified** interpretations: High > Degraded > Uncertain and Schema incompatible → Data. Official benchmark mode returns 409 until organizer clarification.

The engine outputs one risk witness and a shortest path separately. It keeps `risk_label`, `known_risk`, `uncertainty_any` and ordinal `evidence_strength` separate; none is a failure probability. The selected witness lists edge IDs, source rows, rule IDs and a deterministic check. Telemetry is compared with declared pairs only in the evidence-gap view; it does not create benchmark edges or strengthen R4 evidence.

Database snapshots are keyed by source SHA-256 and mapping version. The publisher parses and validates before an atomic transaction and refuses mapping content changes without a version bump. Old runs pin dataset and rule IDs plus engine and result schema versions. Runtime reads topology and inserts immutable runs; it cannot change components. `anon` and `authenticated` have no schema usage. The backend uses a four-connection psycopg pool through the Supabase Session pooler. Credentials stay in ignored `.env`; the browser receives only API responses.

FastAPI serves `/api/v1` and, when `frontend/dist` exists, the built UI on the same loopback origin. For local development, Vite proxies `/api` to FastAPI. The deployed access model is not yet implemented; do not expose the current loopback app publicly. Local commands and exact routes are in `README.md`.

## Build and reuse disclosure

This project uses Supabase Postgres, FastAPI/Pydantic/psycopg, NetworkX, openpyxl, React/Vite/TypeScript and Cytoscape.js. Codex assisted with review, implementation, tests and documentation under the participant's direction. The public synthetic PS-04 workbook is the only benchmark dataset used; no held-out answer workbook or organizer score was available. The reference guide and illustrative fixtures are included in the repository and kept separate from official result claims. Confirm final event disclosure and licensing requirements with the organizers before submission.

## Known limits

- Public benchmark answers and held-out changes are unavailable. A1/A2 rule interpretation remains unverified.
- The current simulation intake is component/change/contract plus optional description. It does not execute pasted code or predict real outages.
- Telemetry has no contract type and no declared as-of date; no freshness percentage or inferred hard coupling is claimed.
- The current UI is a single dataset workspace. Multi-version isolation, hosted authentication, comprehensive accessibility and failure rehearsal remain tracked in `PROJECT.md`.
