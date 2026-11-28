# Submission and presentation checklist

This is the final local-release checklist for the three-member, 22-hour ImpactLens build. Replace Member A/B/C with actual names before submitting.

## Team ownership

| Member | Primary area | What to explain to judges |
|---|---|---|
| Member A | Supabase, import and API | Immutable snapshots, restricted runtime role, idempotent saved runs and benchmark guard |
| Member B | Graph, rules and evidence | Provider-to-consumer direction, bounded multigraph traversal, uncertainty and source-backed explanations |
| Member C | Frontend and integration | Change intake, graph/table workflow, historical replay, accessibility and evidence-gap view |

All three members should be able to state the boundary: ImpactLens simulates technical component exposure before a change; it does not predict production outages.

## Required submission contents

- [x] Runnable source, Python lock and npm lock
- [x] Public workbook retained unchanged and mapped in `config/workbook_mapping.json`
- [x] Supabase migration and admin-only bootstrap/publish commands
- [x] README startup, verification and local-only security boundary
- [x] Architecture, evaluation evidence and eight-minute demo script
- [x] Revised validated development-guide PDF and reference appendices under `outputs/`
- [x] AI/reuse disclosure and team-role template
- [x] Local Git checkpoints; ignored credentials, virtualenv, build output and caches
- [ ] Replace Member A/B/C with actual team names
- [ ] Rotate the Supabase admin password that was exposed in chat and update ignored `.env`
- [x] Finalize the project's ideal R2/R5 interpretations; keep benchmark disabled without official expected-output validation
- [ ] Add the event-provided repository/video/form links when the organizers supply them

## Release verification

Run from the repository root:

```sh
.venv/bin/python -m pytest -q
.venv/bin/ruff check backend scripts
npm --prefix frontend run build
.venv/bin/python -m scripts.validate_workbook --output work/validation/workbook_audit.json
.venv/bin/python -m scripts.smoke_supabase
.venv/bin/python scripts/check_project.py
git diff --check
git status --short
```

Expected local demo facts: readiness 200 with the configured runtime role; 60 components, 107 dependencies and 36 practice changes; CH001 returns billing-queue High plus billing-worker Degraded; CH003 admits the Event first hop; benchmark requests return 409.

## Claims allowed in the presentation

- Deterministic, explainable pre-change impact simulation on the supplied public dataset
- Direct and indirect exposure with cycle termination, parallel-edge preservation and pinned historical replay
- Separate consequence, uncertainty and ordinal evidence with source rows and recommended validation actions
- Live Supabase persistence through a restricted backend role
- Local engineering latency and public practice-case invariants documented in `docs/evaluation.md`

Do not claim an official accuracy score, held-out performance, outage probability, production readiness or organizer approval of the project-final R2/R5 interpretations.

## Go/no-go before presenting

Use the local one-process build on `127.0.0.1:8000`. Keep one known saved-run URL ready. If Supabase is unavailable, show the loaded interface and explain that readiness is fail-closed; do not present fabricated live results. Do not deploy this build publicly because it has no hosted authentication layer.
