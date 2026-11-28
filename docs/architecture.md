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
  G --> E[Public R1-R6 preview]
  G --> X[Separate illustrative state engine]
  E --> P
  E --> B
  X --> A
```

The workbook has explicit `provider_id` and `consumer_id`; edges run **provider → consumer** for impact. `MultiDiGraph` keeps parallel edges distinct by `edge_id`. A change filters the first hop by contract for incompatible changes, then traverses downstream edges without enumerating every simple path. A finite `(component, risk tier)` state set terminates cycles. Root is included as High; downstream counts exclude root. Risk uses the public R1–R6 preview with two user-final ideal interpretations: High > Degraded > Uncertain with uncertainty reported separately, and Schema incompatible → Data on the first hop. These are project decisions, not organizer rulings. Official benchmark mode returns 409 until official expected-output validation is available.

The public preview outputs a strongest risk witness, shortest admitted path and separate uncertain alternative. It keeps `risk_label`, `known_risk`, `uncertainty_any` and ordinal `evidence_strength` separate; none is a failure probability. The witnesses list edge IDs and source rows. Telemetry is compared with declared pairs only in the evidence-gap view; it does not create benchmark edges or strengthen R4 evidence.

An explicitly named, **unsaved illustrative preview** uses a separate policy (`backend/engine/analyse.py`, `illustrative-v1`) over the same frozen graph. It explores bounded `(component, consequence, semantic uncertainty, evidence tier)` states. Hard retains consequence, soft caps it at MEDIUM, and unknown coupling retains possible consequence while marking uncertainty. An incompatible change excludes known different first-hop contracts; missing first-hop scope admits a possible uncertain path. Later hops admit every contract. It returns possible and known consequence, admitted depth, deterministic witnesses and source-backed ordinal evidence. Missing source rows reduce support to UNKNOWN; telemetry-only evidence is capped at MEDIUM. Freshness and conflicts are explicitly unknown/not assessed because the workbook lacks an authoritative as-of date and independent conflict source. `POST /api/v1/illustrative-preview` reads a pinned dataset and returns this engineering aid without writing a run. It is not the public R1–R6 interpretation and cannot enable benchmark mode.

Database snapshots are keyed by source SHA-256 and mapping version. The publisher parses and validates before an atomic transaction and refuses mapping content changes without a version bump. Old runs pin dataset and rule IDs plus engine and result schema versions. The UI resolves a saved run before fetching its pinned graph, so historical names and later submissions stay on the same snapshot. Runtime reads topology and inserts immutable runs; it cannot change components. `anon` and `authenticated` have no schema usage. The backend uses a four-connection psycopg pool through the Supabase Session pooler. Credentials stay in ignored `.env`; the browser receives only API responses.

FastAPI serves `/api/v1` and, when `frontend/dist` exists, the built UI on the same loopback origin. For local development, Vite proxies `/api` to FastAPI. The deployed access model is not yet implemented; do not expose the current loopback app publicly. Local commands and exact routes are in `README.md`.

Both analysis routes enforce the configured 5,000-node/20,000-edge ceiling before traversal. Typed intake caps the optional description at 2,000 characters. These are local demo guardrails, not production capacity claims.

## Build and reuse disclosure

This project uses Supabase Postgres, FastAPI/Pydantic/psycopg, NetworkX, openpyxl, React/Vite/TypeScript and Cytoscape.js. Codex assisted with review, implementation, tests and documentation under the participant's direction. The public synthetic PS-04 workbook is the only benchmark dataset used; no held-out answer workbook or organizer score was available. The reference guide and illustrative fixtures are included in the repository and kept separate from official result claims. Confirm final event disclosure and licensing requirements with the organizers before submission.

## Known limits

- Public benchmark answers and held-out changes are unavailable. A1/A2 are finalized for this project but are not organizer-validated.
- The current simulation intake is component/change/contract plus optional description. It does not execute pasted code or predict real outages.
- Telemetry has no contract type and no declared as-of date; no freshness percentage or inferred hard coupling is claimed.
- The current UI is a single dataset workspace. Controlled two-snapshot isolation, keyboard result selection, retryable saved-run errors and a credential-free startup fallback passed. Hosted authentication is not implemented, so the release stays loopback-only.
