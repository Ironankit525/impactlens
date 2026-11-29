# ImpactLens - Project State and Agent Handover

> **Canonical project record. Read before changing files.** This document owns current context, decisions, progress and handover. Source code, migrations and test evidence establish implementation truth; investigate discrepancies and update this record. The revised PDF is a design baseline, not a live progress tracker.

Last updated: **29 November 2026, local technical release accepted**. Project root is `/Users/ankit/Desktop/24`.

### GitHub scan form — Completed

Centered the GitHub form, widened the URL field and aligned the 58px controls. Narrow screens stack the scan button below the field. Safari desktop showed the centered layout and successfully scanned pallets/itsdangerous with 15 files and 32 imports. Build, lint, frontend tests and project checks passed.

### GitHub dependency tracking — Completed

Scoped follow-up on `codex/github-dependency-tracking`, based on main at `4273e59`. Build public repository scans, source-backed in-repo import edges, an interactive file impact view and comparison between scans. Verify API errors, change traversal, the existing application suites and a public-repo smoke test. The established 36-task release register applies to the workbook release.

Scan endpoint and GitHub workspace implemented. Local API smoke scanned Ironankit525/impactlens at 4273e59 and returned 30 files, 50 imports and no parser failures. Safari traced ImpactGraph.tsx to App.tsx (direct) and main.tsx (indirect) and showed source lines. Refreshing the same commit reported no changes. Tests cover added, modified and removed files and prior-commit traversal. The 75 backend tests, three frontend tests, 18 reference checks, lint, build, live Supabase smoke and snapshot isolation passed. The branch is available locally for review. The GitHub workspace uses public default-branch snapshots and has no database dependency.

### Vercel configuration — Completed

Replaced vercel.md with root vercel.json, registered `backend.main:app` in pyproject.toml, and added .vercelignore to limit uploads to app inputs. The configured build command succeeded in a clean temporary copy using the upload scope. FastAPI served the landing page, workspace, compiled JavaScript and health API. The bundled workbook passed startup validation. Hosted Vercel and Supabase readiness checks remain pending. The local changes were left unstaged. Release register totals are 34/36 accepted.

### Solo demo script — Completed

Created `docs/solo-demo.md` under REL-03 and linked it from README. It gives one presenter exact controls, expected output and spoken lines for a 4:45 run using CH001, CH003 and CH009. Includes preparation, saved-run fallbacks, timing recovery and an unseen-input answer. The 403 spoken words leave time for clicks and scrolling. All three example counts, labels, witnesses and source rows matched the current workbook engine. Local links, project consistency and diff checks passed. The team rehearsal in FINAL-02 remains open; accepted task totals stay 34/36.

### Graph click behavior — Completed

UI-02 follow-up: graph node clicks no longer clear a saved run. Exposed nodes select the existing explanation; a full-graph node without an impact keeps the result. Before a run, node clicks update the proposed component. Root class changes are applied to the existing Cytoscape instance without recreating its layout or zoom. The Changed component form remains the action that starts a new proposal. Updated the graph hint and guide.md. Production build, lint, project check and diff check passed. In Safari, a scripted Cytoscape root click changed the Why heading to billing-queue while the saved URL and result table stayed present. The Safari canvas capture was blank in this window, so native coordinate click and pixel-level viewport preservation were not established in this pass. Current release totals remain 34/36 accepted.

### PS-04 organizer criteria audit — Completed

Audited FINAL-01 against the two supplied organizer PDFs. All five page-14 functional minimums have demo evidence. All 300 public root/change configurations agreed with a separate workbook-row calculation. A manual S004/Auth proposal outside the practice list exported 25 matching pairs through the live API. Regression, build, workbook, live Supabase smoke and snapshot isolation passed. See docs/evaluation.md for rubric coverage and evidence. The local demo is ready; the current demonstrated revision includes uncommitted and untracked files. Before submitting, verify event-window history, capture the release in Git, verify a clean checkout, record named contributors and conduct the rehearsal. Benchmark scoring remains with the jury. Counts remain 34/36 accepted, with FINAL-02 and FINAL-03 open.

### Presenter guide — Completed

The guide.md follow-up under REL-03 is accepted. README links to the illustrated operator and presenter guide. Seven figures in docs/guide-images cover the architecture, workspace counters, billing path, results, evidence, telemetry gaps and the competing CH009 paths. The guide includes the full control reference, one manual comparison, live example links, an eight-minute script, a 90-second alternative and recovery steps.

Confirmed the counts of CH001, CH003, CH007 and CH009 with their saved v2 API results, the CH009 witnesses for S011, and the manual S002 Unavailable comparison with the workbook engine. Reviewed all seven figures and checked local Markdown links, anchors, assets and project consistency. The release register still has 34 of 36 tasks complete. The team can now rehearse FINAL-02 using guide.md.

### Current release

UI-01 is Completed. Chrome passed visible graph and lower-results checks at 1200, 400 and 320 CSS pixels with live CH001. Both focused and full views painted at every width. Filtering to Degraded kept billing-worker and its Dependencies!61 evidence. The page fit every viewport. Safari reported a hidden document during intermittent blank captures. Foreground Safari rendering remains unverified.

The compact workspace status now says **Dataset ready · Simulation mode**. Open **About these results** for R2/R5, official scoring status and snapshot IDs. Mapping version `ps04-public-v2` publishes the project-final assumptions without altering earlier snapshots. The release uses dataset `faab3600-cb57-5158-b248-61cffd51f133` and rule set `1148c6b7-d304-553a-8808-83ecb3afb49b`. Repeat publication and the snapshot-isolation check passed. The smoke test scopes its idempotency key to the saved run so it also works after a default-snapshot change.

The live API matched workbook-engine impact rows and counts on all 36 practice changes. Historic saved runs still load. Local checks passed for 63 application tests, 18 reference checks, workbook validation, Ruff, frontend lint/build, Supabase simulation/replay/export and the benchmark guard. The current loopback demo uses port 8014. Port 8000 was already occupied by an older process.

The register has 34 accepted tasks. The remaining two cover the three-person rehearsal and event submission. No organizer clarification about R2/R5 is required for the project simulation.

### Earlier UI history

### Dependency graph refresh — Completed

UI-02 Completed, Codex single-agent owner. Extracted ImpactGraph.tsx with readable component/ID/risk cards, focused directional layout, 100% cap on automatic fit, explicit zoom/Fit, larger/compact and full/focused controls, responsive legend and ResizeObserver refit/cleanup. Stable callback ref prevents unrelated form renders resetting viewport. Removed leftover App.css conflict markers while retaining the pre-redesign CSS side. No landing/backend/policy changes. Build/lint/diff checks pass. Chrome Guest saved CH001, zoom 100→125→Fit 100, full 60/107 overview, return to focused 2/1, larger/compact and 400px/320px device screenshots passed. Full-site mobile acceptance is outside this graph check. Owned Guest window closed (native tool then reported noWindowsAvailable); existing backend server reused. Totals restored to 34/36 (94.4%), application 30/32 (93.8%), 1 In Progress, 1 Pending. See docs/evaluation.md. Older checkpoints below are historical.

Graph implementation checkpoint: extracted frontend/src/ImpactGraph.tsx, added bounded fit (100% automatic zoom cap), stable callback ref, ResizeObserver/refit/cleanup, focus layout, readable component/risk labels, zoom/Fit/large/full controls and responsive legend. Removed leftover stylesheet conflict markers while retaining the pre-redesign CSS side; no landing change. Initial build failed because Cytoscape breadthfirst roots requires an ID array; corrected it and build/lint passed. Browser verification next.

### Previous revert checkpoint

User requested reverting the latest Swiss/technical visual changes. Codex owns restoring the immediately preceding orange/charcoal/pale-blue landing/workspace; earlier uncommitted landing integration, R2/R5 policy and backend work must remain. UI-01 restoration In Progress until production build/lint pass. Do not reset the entire worktree to HEAD: HEAD predates the first landing/workspace integration.

### Superseded technical design revision

UI-01 **Completed**, Codex single-agent owner. User's site-wide Swiss/technical revision is implemented: one integrated 01–04 workflow with request/rule/test snippets and a structural diagram; Inter sentence-case headings; JetBrains Mono metadata; white/#FAFAFA surfaces, #E4E4E7 borders, #09090B ink and #FF5500 restricted to primary CTAs/tiny active dots. Generic icon cards, duplicated workflow, pastel panels, rainbow diagrams, display font, decorative artwork/animation scripts and generic SaaS copy removed. Shared tokens live in frontend/public/design-system.css; workspace layout remains frontend/src/App.css. Build/lint, exact-palette/single-workflow checks and desktop browser workflow/saved-result selection passed. Landing mobile rendering checked. Workspace mobile verification remains limited: Safari phone preview reports a wider effective layout despite the selected 390–393px preset. No complete mobile-workspace pass is claimed; inspect on a real phone or reliable emulator before presenting on mobile. Current totals restored to 34/36 (94.4%), application 30/32 (93.8%), 1 In Progress, 1 Pending. Existing port-8000 server retained; Web Inspector and responsive mode closed; desktop landing preview open. No engine/database changes.

Verification/debt: production landing HTML ~20 KB (previous ~394 KB), workspace CSS ~9 KB. Conventional max-width breakpoints are emitted using cssTarget safari15. Directly serving unminified workspace CSS did not resolve the Safari preview anomaly, so that experiment was reverted; canonical App.css bundling is preserved. Native scrolling/capture errors and active-window changes interrupted some mobile checks. Existing server already occupied port 8000; reused it after the attempted second server exited without changes. Desktop saved CH001 still shows S036 High, S033 Degraded, L060/Dependencies!61/Strong evidence and updates the Why panel on row selection. Build/lint/diff and project consistency pass; previous backend test evidence remains unchanged.

### Previous accepted UI refresh

User authorized a visual update after the release freeze. UI-01 is **Completed**, owned by Codex (single agent): supplied `landing_page.html` is the home page and the live React workspace is `/workspace.html`, sharing charcoal/orange/pale-blue styling, condensed headings, logo and graph colors. Vite builds both HTML entries; a pre-transform reads the root landing source without duplicating it. Existing `/#run=...` links redirect to the workspace, including same-document hash changes. Fixed forced zoom and invisible hero/navigation animation, clarified illustrative content and removed unsupported feature claims. TypeScript/Vite build, lint, 63 tests, HTTP readiness, desktop landing/workspace, live CH001, saved reload, legacy redirect and 390×844 header/hero/metrics inspection passed. Lower mobile sections were accessible in the AX tree but scrolling screenshots could not be fully verified. Google Fonts have local fallbacks. No backend policy/schema/database import changes. Current totals restored to 34/36 (94.4%), application 30/32 (93.8%), 1 In Progress and 1 Pending. Loopback preview is running on port 8000 for user review (owned exec session 50605); Safari is back in desktop mode on the landing page. See docs/evaluation.md for verification limits.

### Final local-release checkpoint - 2026-11-28 17:15 IST

**Time-box handoff: read this section, the task register, `AGENTS.md`, and `README.md` before editing.** The user finalized these as the project's ideal deterministic interpretations. They are not organizer rulings or official score validation:

- **R5:** When Degraded and Uncertain paths both reach a component, display **Degraded** as the strongest supported consequence and keep `uncertainty_any=true`. Preview 0.6 saves and displays a separate uncertain edge/source witness; a separate unsaved `illustrative-v1` analysis provides `possible_risk` and grounded actions.
- **R2:** Treat `Schema incompatible` as the `Data` contract for **first-hop filtering only**. R3 propagates through all contract types on later hops. `config/workbook_mapping.json` and the current preview already implement this mapping.
- R2/R5 no longer require a project decision or organizer question. `rule_status=unverified` and official benchmark mode must still return 409 because no organizer answer key/expected-output validation is available. Do not present exploratory CSV, the public-rule preview, or manual practice checks as an official score or organizer-approved interpretation.

The ignored `.env` contains Supabase Session pooler admin/runtime URLs and default dataset/rule IDs. Admin and restricted runtime roles connected over TLS. The private `impactlens` migration is applied; `anon` and `authenticated` lack schema USAGE, and runtime cannot INSERT/UPDATE/DELETE components. The official public workbook is published once as immutable snapshot `27a50c82-0626-50ad-87b3-46d7a6c925fe`: 60 components, 107 dependency edges, 819 source rows, 36 practice changes. Reimport returns `created:false`. The runtime can read and save simulation runs.

FastAPI now serves dataset/rule/graph/practice/evidence reads, actual readiness, typed exploratory simulation, saved-run retrieval and honestly labeled exploratory CSV export. First save is 201, replay 200; a conflicting idempotency key returns 409 and simultaneous retries produce one insert. Live smoke verifies idempotent POST, GET replay, evidence fields and benchmark 409. React includes change form, Cytoscape graph, accessible result table, explanation pane, telemetry gap view and run-hash reload. Submit, graph/table/filter, saved reload, keyboard selection and retryable error flows were verified in browsers; TypeScript/Vite build and lint pass. The admin password was pasted in chat: rotate it in Supabase and replace `IMPORT_DATABASE_URL` in ignored `.env` before sharing/deploying. Do not copy credentials into this file.

Public rule interpretations A1/A2 are project-final under the user's ideal-policy decision; official benchmark accuracy remains unverified and benchmark mode stays disabled without organizer expected outputs. Live old-dataset-version isolation passed using a deterministic disposable workbook variant. Preview 0.6 records alternative uncertain paths. A separate, unsaved `illustrative-v1` engine returns possible/known consequence, source-backed evidence and grounded actions through its typed endpoint. The browser reloads historical runs with their pinned graph/rules and original change fields; editing a proposal clears stale results. Keyboard result selection and saved-run error handling passed in an isolated Chrome Guest session. The accepted release is local and loopback-only; external hosting is excluded because no access gate exists. Local engine/API latency and the one-process demo are recorded in docs/evaluation.md; docs/architecture.md, docs/demo.md and docs/submission.md provide the final runbook. No background agent runs.

Release checkpoint: API-02 now enforces configurable 5,000-node/20,000-edge limits before either policy traversal. The result table has an assistive caption, explicit pressed/selection state, an explanation target and polite update region; empty filters announce status. Focused backend tests, Ruff and the Vite build pass. External hosting is deliberately excluded from this local hackathon release because no access gate is implemented and the exposed admin credential still requires user rotation.

Fresh-start checkpoint: an isolated copy under `/private/tmp` excluded `.env`, virtualenv, node modules, build output, Git metadata and work artifacts. The first locked install attempt failed because uv/npm tried sandbox-inaccessible home caches; the successful retry used the README's project-local `work/cache` locations. No credential was copied, and the temporary tree was removed after verification.

The clean retry used available CPython 3.12.12 because the machine's uv installation does not offer the previously recorded exact 3.12.14 interpreter. Locked Python/npm installs succeeded with project-local caches; 63 tests, Ruff, Vite build and project consistency passed. The built one-process server returned liveness 200 and UI 200; readiness correctly returned 503/not configured in the credential-free copy. The temporary server was stopped.

## 1. Current checkpoint - read this first

- **Last accepted work:** POL-01 and FINAL-01 for the local release, including the user-final ideal R2/R5 decision, API limits, browser accessibility/errors, clean install/fallback, documentation and full regression. Owner: Codex (single agent); no background worker runs.
- **Actual state:** private Supabase snapshot and restricted runtime role; FastAPI read/simulate/save/retrieve/export routes; deterministic MultiDiGraph, public-rule preview and separate unsaved illustrative state engine; React change form, Cytoscape graph, accessible results and evidence views. Historical replay is pinned. The accepted package is a one-process loopback demo; hosted authentication and official benchmark mode are absent by design.
- **Verification:** 63 application tests, 18 reference checks, 36 live workbook case comparisons, version isolation, smoke and browser checks passed. Ten v2 saved replays measured 420.31 ms p50 and 603.90 ms p95. Full scope in docs/evaluation.md.
- **User constraints:** three team members, 22 build hours, Supabase persistence, deterministic graph, no automatic delegation or external deployment. Supabase configuration was subsequently supplied and connectivity verified.
- **Public workbook:** present and unchanged. Measured 60 components, 107 dependencies, 600 telemetry rows, 36 practice changes, 6 rules, 819 source records. Exact mapping in `config/workbook_mapping.json` supersedes PDF assumptions.
- **Final project interpretations:** R5 uses `High > Degraded > Uncertain` for the displayed supported consequence while retaining uncertainty separately; R2 maps `Schema incompatible` to `Data` on the first hop. The user directed the project to use these ideal interpretations. Benchmark remains disabled only because no official answer-key/expected-output validation is available.
- **In Progress:** FINAL-02 awaits the three-person rehearsal. FINAL-03 awaits the rehearsal and event submission details.
- **Git:** current checkout is on `main` and synced to `origin/main` (`https://github.com/Ironankit525/impactlens.git`). No external event submission was performed.
- **Current task owner:** team members own the final timed rehearsal and credential rotation; the organizers own only the submission destination and any official scoring/expected-output release.
- **Exact next action:** the team adds its names to docs/submission.md, rotates the exposed admin password, rehearses docs/demo.md and completes the event submission.
- **Startup/recovery:** follow `README.md` and `docs/demo.md`. Use the ignored `.env` already present; never print or commit it. Readiness queries the live database and selected snapshot. The prior local server may need restarting. Keep both processes loopback-only until hosted access controls are added. The Supabase admin password was exposed in chat: user must rotate it and update `IMPORT_DATABASE_URL` directly in `.env` before sharing/deploying.

### Progress calculation

Completion is **unweighted accepted task count**, not elapsed time, effort, code coverage or production readiness. Only Completed tasks count; Pending, In Progress and Blocked count as zero. Recompute whenever task scope or status changes.

- **Overall registered work:** **34/36 Completed = 94.4%**. 1 In Progress, 1 Pending, 0 Blocked.
- **Planning/reference/context baseline:** **4/4 Completed = 100.0%**.
- **Application MVP:** **30/32 Completed = 93.8%**. This denominator includes rehearsal and event submission.
- Optional stretch ideas are excluded from this denominator until explicitly added as tasks. The 22-hour schedule is a planning budget; elapsed team build time is not tracked by these task percentages.

| Phase | Window / owner | Completed / tasks | Progress |
|---|---|---:|---:|
| Baseline: review, references, context | Already performed / documentation | 4/4 | 100.0% |
| P0: input semantics | H0-1 / all | 2/2 | 100.0% |
| P1: initialization | H1-2 / all | 2/2 | 100.0% |
| P2: database and ingestion | H2-5 / A | 4/4 | 100.0% |
| P3: graph and discovery | H2-5 / B | 3/3 | 100.0% |
| P4: risk and evidence | H5-8 / B | 3/3 | 100.0% |
| P5: backend API | H5-10 / A | 3/3 | 100.0% |
| P6: frontend | H2-10 / C | 3/3 | 100.0% |
| P7: explanations and integration | H8-12 / B, then all | 2/2 | 100.0% |
| P8: testing and evaluation | H12-16 / all | 4/4 | 100.0% |
| P9: package and documentation | H16-19 / all | 3/3 | 100.0% |
| P10: final acceptance | H19-22 / all | 1/3 | 33.3% |

A = data/API; B = graph/rules; C = frontend/integration. Assign actual member names when known. Owners can work concurrently; this role plan is not an instruction to spawn AI agents automatically.

## 2. Project overview

**Name:** ImpactLens. **Track:** INNOVEDAM 2026 PS-04, *Before It Breaks - Change Impact Analysis*.

Build an explainable pre-deployment simulator for interconnected technical components. An engineer selects a proposed change and receives potentially exposed components, direct/indirect paths, rule-based consequence labels, evidence strength, uncertainty and recommended validation actions. Exposure is not a guaranteed outage.

### Requirements and expected outcome

| Type | Requirement / acceptance intent |
|---|---|
| Functional | Represent directed service and contract dependencies without losing parallel relationships. |
| Functional | Identify direct and indirect exposure for arbitrary supported component changes; terminate on cycles. |
| Functional | Distinguish hard, soft and unknown coupling; retain source evidence and missing information. |
| Functional | Evaluate risk under versioned rules; keep consequence separate from evidence quality. |
| Functional | Explain each result with stable edge IDs, source rows, rule IDs and a useful next test/action. |
| Functional | Pin immutable dataset/rule versions, store runs, retrieve historical results and export benchmark pairs. |
| Functional | Make a change form, interactive graph, result table and evidence drawer usable together. |
| Non-functional | Deterministic results, validated IDs/types, atomic import, idempotent simulation retries and consistent counts. |
| Non-functional | No secrets in browser/Git/logs; restricted database role and explicit hosted access controls. |
| Non-functional | Measure latency at the published scale; local replay p50/p95 were measured, with scope recorded in `docs/evaluation.md`. |
| Non-functional | Readable modules, pure engine tests, table/keyboard alternatives and clear error/loading states. |

**MVP scope:** single synthetic dataset workspace; manual change intake; workbook import; small in-memory graph; saved analyses; uncertainty and evidence; deterministic recommendations; local demo acceptable.

**Out of scope:** guaranteed outage prediction, learned failure probabilities, a chatbot-first product, production rollout execution, notifications, Kafka, Kubernetes, a graph database cluster, enterprise tenancy and live observability infrastructure.

**Best optional feature:** evidence-gap view comparing declared and observed relationships. Other stretch ideas: snapshot-diff UI, explicit mitigation-assumption preview and OpenAPI diff intake. Live telemetry/catalog connectors and historical calibration are post-hackathon work.

### Source authority and provenance

- User preferences and subsequent explicit decisions govern scope. Record them here when changed.
- `/Users/ankit/Downloads/Problem_Statement.pdf`: 3 pages; PS-04 on p.2; high-level requirement wording.
- `/Users/ankit/Downloads/INNOVEDAM_2026_Challenge_Book.pdf`: 17 pages; PS-04 pp.12-14, evaluation/submission pp.15-17. Public workbook README/Rules are the exact benchmark specification when available.
- `/Users/ankit/Downloads/ImpactLens_PS04_Development_Guide.pdf`: original 16-page proposal, all 24 sections critically reviewed. Its additional concept-notes source was not supplied.
- `outputs/ImpactLens_Revised_and_Validated_PS04_Development_Guide.pdf`: reviewed 41-page design baseline with primary technical references, diagrams, SQL, API, algorithms, roadmap and demo.
- The book lists **60 components, six domains, 107 dependency records, 600 illustrative telemetry observations, 36 practice changes and 12 held-out changes**. Public workbook measurements match the first five counts. Held-out changes and jury answers were not obtained or inspected.
- PS-04's ten benchmark marks: affected components 3; direct/indirect reasoning 2; risk/uncertainty 2; unseen changes/cycles 2; mitigation/evidence 1. The event total is 100; benchmark performance is not the entire evaluation.
- The short problem statement says December 2026; the book says 28-29 November and describes proposed event materials. Follow final organizer instructions. The user explicitly shortened this plan to 22 hours.

## 3. Architecture and implementation contract

This section defines the application contract. The register and current checkpoint distinguish implemented behavior from remaining engine, evidence and acceptance work.

### Stack and rationale

| Layer | Decision | Reason / current state |
|---|---|---|
| UI | React + TypeScript + Vite | Change form, results, evidence and saved-run reload implemented and built. Plain CSS. |
| Graph UI | Cytoscape.js | Installed; focused/full graph, direction legend and witness selection implemented. |
| Backend | Python 3.12 baseline, FastAPI, Pydantic, pydantic-settings | Read, simulate, save/replay, export and live readiness routes implemented. |
| Graph computation | NetworkX MultiDiGraph | Preserve parallel relationships with stable edge keys. Application graph.py uses a frozen MultiDiGraph. Historical illustrative script remains adjacency-based. |
| Persistence | Supabase Postgres, psycopg with a small pool | Transactions, constraints and immutable shared snapshots. No SQLite. Live private schema applied and runtime configured. |
| Import | openpyxl; pandas only if useful | Exact workbook parsed and transactionally published to Supabase; 819 source records retained. |
| Testing | pytest + HTTPX, browser acceptance | 63 application checks plus 18 historical reference checks; live persistence, keyboard selection and errors passed. |
| Packaging | Local one-process release | Locked clean install and credential-free fallback verified; hosted access deliberately excluded. |

### Workflow and boundaries

```text
Public workbook + explicit mapping
  -> admin-only import CLI: parse / normalize / validate
  -> one transaction: immutable Supabase snapshot + provenance
  -> backend loads a keyed MultiDiGraph for the requested dataset ID
Browser -> FastAPI typed change request + exact rules/dataset IDs
  -> policy-admitted propagation + evidence + explanations
  -> atomic final result persistence
  -> graph/table/why drawer and benchmark export
```

- Backend owns scoring, direction and validation. Frontend filters change display, not analysis semantics.
- Cache graphs by immutable dataset ID. Hypothetical analyses never mutate the cached baseline.
- Use a private `impactlens` schema excluded from the Data API; disable the unused Data API. Browser never receives a database URI or secret/service-role key.
- Migration/import owner writes input tables. `impactlens_api` is a separate non-superuser/NOBYPASSRLS login with schema USAGE, SELECT on input tables and INSERT on simulation_runs; no topology UPDATE/DELETE/import grants.
- If browser database access or tenancy is later added, design and test explicit grants/RLS/access scope. That is a material architecture change requiring user clarification.
- Local demo binds `127.0.0.1`. Hosted deployment needs an access gate/auth, body/rate limits and secret handling; CORS is not authentication.

### Graph and policy invariants

1. An impact arrow is **provider -> consumer**. For synchronous telemetry, “X calls Y” normalizes to **Y -> X**.
2. Preserve distinct contracts/edges. Plain DiGraph can overwrite parallel attributes; use stable edge IDs in MultiDiGraph. A projection is acceptable only for untyped structural operations.
3. Separate **structural_depth** (raw graph BFS) from **minimum_depth** (shortest policy-admitted path). Direct means admitted depth 1. An excluded shortcut cannot determine direct/indirect classification.
4. Shortest admitted path and risk witness can differ. A longer hard path can be more severe than a short soft path. Store both; never splice severity from one witness with evidence from another.
5. Worklist state for the illustrative policy: `(component, consequence, semantic_uncertainty, evidence_tier)`. Keep distinct states, not just a node visited flag; use deterministic ordering and deque. Exclude root revisits in this fallback.
6. Use finite state transitions and bounded witness paths. Do not enumerate all simple paths. Cycles represent mutual exposure, not proof of causal failure amplification.
7. **Benchmark policy:** public workbook rules override invented formulas. Refuse benchmark mode until exact semantics and labels are reviewed/tested. Do not hardcode practice case answers.
8. **Illustrative fallback only:** unavailable/incompatible seed HIGH. Hard retains tier; soft caps at MEDIUM; unknown retains possible tier and adds uncertainty. Known different root contracts are excluded; absent scope is uncertain. Later hops propagate impairment, not the original contract name. Compatible changes are outside the current typed intake.
9. possible_risk = highest admitted consequence; known_risk = highest consequence among semantically unambiguous paths, or null. “Known” describes this policy's path semantics, not a guaranteed real-world outcome.
10. Evidence uses ordinal UNKNOWN/WEAK/MEDIUM/STRONG tiers (0/1/2/3). Path evidence is the minimum tier on the selected witness. No unsupported percentages, probability products or arbitrary depth discounts.
11. Telemetry confirms observations, not hard coupling. No observations do not prove absence. Preserve timestamps when present; synthetic dates need declared as-of semantics. Unknown freshness remains unknown.
12. Root excluded from downstream counts by default; official rules may override. `uncertainty_any` counts any semantically uncertain path, even if a known path also exists.

### Database schema and relationships

The applied migration is `supabase/migrations/001_initial.sql` (eight tables). The earlier `work/blueprint/schema.sql` is a reference only. The private schema and restricted runtime role were verified live.

| Table | Key fields and relationships |
|---|---|
| dataset_versions | UUID PK; source_sha256; mapping_version; imported_at; as_of; manifest JSONB. Unique source hash + mapping version. |
| components | PK `(dataset_id, id)`; dataset FK; name, domain, kind, criticality, attrs JSONB. |
| source_records | PK `(dataset_id, source_id)`; dataset FK; record_kind, sheet_name, row_number, observed_at, original payload JSONB. Includes telemetry rows. |
| dependencies | PK `(dataset_id, edge_id)`; provider and consumer composite FKs to components in same snapshot; kind hard/soft/unknown; origin declared/telemetry/manual; contract_key; attrs. Endpoint indexes. No pair-only uniqueness. |
| edge_evidence | PK `(dataset_id, edge_id, source_id)`; composite FKs to dependencies and source_records. |
| rule_sets | PK `(dataset_id, id)`; dataset FK; name, benchmark/exploratory mode, unverified/validated status, rules hash, definition JSONB. |
| practice_changes | PK `(dataset_id, change_id)`; composite component/source FKs; original/mapped payload JSONB. |
| simulation_runs | UUID PK; composite FKs to rule_set and changed component; unique idempotency_key; request hash/JSON; full result JSON; engine version; result schema version; created_at. |

Parse and validate before writing; reject missing/dangling topology IDs and unknown required enum values. Preserve IDs as strings, raw row provenance and unresolved telemetry reports. Never execute formulas/macros or silently trust cached formula cells. Expected published counts are diagnostics, not a mandate to force a dataset to fit. Repeated source bytes + mapper version return the existing snapshot; new imports do not overwrite old runs.

**Missing-scope resolution:** applied migration uses SQL NULL and canonical Dependency normalizes None/blank/legacy `*` to None (three tested cases). Public preview rejects absent scope/evidence; source rows remain available for review. The separate illustrative engine retains missing scope as uncertainty. Historical reference SQL remains unchanged.

### API contract - current persistent API and remaining target fields

Current routes include `/api/v1/health/live`, `/api/v1/health/ready`, `/api/v1/setup`, and the read/simulation routes below. Readiness is 200 only when the selected live database snapshot/rules are available. Base: `/api/v1`. Typed request models forbid extra fields; validate IDs, rule mode and supported changes.

| Endpoint | Behavior |
|---|---|
| GET /datasets | Committed snapshot IDs, hashes, counts, as-of metadata and warnings. |
| GET /rulesets?dataset_id=... | Rule-set IDs/mode/status and accepted change types. |
| GET /graph?dataset_id=... | Nodes and keyed edges with `direction=provider_to_consumer`, kinds/origins/contracts/evidence. |
| POST /simulations | Exact dataset/rule IDs, component_id, mode and typed change; optional Idempotency-Key (otherwise a deterministic request/engine key). 201 after save; 200 same-key same-request replay. |
| POST /illustrative-preview | Separate typed, unsaved `illustrative-v1` analysis pinned to dataset ID; returns known/possible consequence, evidence, paths, explanations and deduplicated checks. Never benchmark output. |
| GET /simulations/{id} | Exact saved result; do not rerun against a newer graph. |
| GET /simulations/{id}/export | Current CSV is explicitly exploratory/unverified; official benchmark export remains gated on official expected-output validation. |
| GET /health/live; GET /health/ready | Process check; DB and selected dataset/rules readiness. No secret leakage. |

Request: `dataset_id`, `rule_set_id`, `component_id`, `mode`, `change={type, contract_key?, description?}`. Current saved response pins run/snapshot/rules/engine/schema versions, changed component, counts, impacts, warnings and analysis status. Public preview 0.6 includes risk labels, `known_risk`, uncertainty flags, main and alternative uncertain edge/source witnesses. Separate unsaved `illustrative-v1` returns `possible_risk`, ordinal evidence and grounded actions. Graph edge IDs are not display names.

Counts must agree with the complete array; direct + indirect = affected. Return 422 for malformed/unsupported input, 404 for missing resources, 409 for unverified benchmark mode or conflicting idempotency-key reuse, 413 for configured size limits, and 503 for dependency/persistence/budget failure. Concurrent key conflict: rollback, fetch saved request hash and replay only if identical. Never report partial analysis as complete or a failed save as persisted success.

Initial proposed limits: 2,000-character description, 5,000 nodes/20,000 edges maximum until measured, 5-second analysis guardrail. These are project assumptions, not measured capacities. No public import endpoint is planned; import is CLI/admin-only.

### Configuration and dependency setup

Blank `.env.example` and ignored `.env` policy are in place. User-supplied admin and generated restricted runtime URLs are in ignored `.env`; both connected over TLS. The pasted admin password must be rotated by the user. Tested locks: requirements.lock and frontend/package-lock.json. Runtime checks passed on Python 3.12.12 and 3.12.14, Node 26.12.0 and npm 11.20.0. Use README.md setup commands; do not rerun the Vite generator or regenerate locks unnecessarily.

| Setting | Location / current behavior |
|---|---|
| DATABASE_URL | Backend-only SecretStr for restricted runtime role; used for reads and immutable run inserts. |
| IMPORT_DATABASE_URL | Separate admin-only Session pooler URI used by bootstrap and publisher; never sent to the browser. |
| DEFAULT_DATASET_ID / DEFAULT_RULE_SET_ID | Published snapshot/rule IDs in ignored `.env`; readiness verifies both in the database. |
| CORS_ORIGINS | Loopback localhost/127.0.0.1:5173 allowlist; not authentication. |
| APP_MODE | Only local is accepted; hosted controls are not implemented. |
| WORKBOOK_PATH | Relative to repository root unless absolute; parsed read-only on startup. |

Frontend uses same-origin `/api` with Vite proxy to 127.0.0.1:8000. No browser database credentials or VITE_ secrets. Supabase Session pooler TLS and role grants are verified. The app uses a four-connection psycopg pool. Local replay p50/p95 improved from 2034.77/3322.33 ms to 485.56/710.29 ms; see docs/evaluation.md.

## 4. Existing files versus intended application structure

```text
PROJECT.md, AGENTS.md               live handover and agent instructions
README.md                          verified local setup and commands
PS04_Before_It_Breaks.xlsx           original public workbook, unchanged
outputs/                           original revised PDF and reference ZIP
work/blueprint/                    original design_check.py, SQL, PDF generator/finalizer
work/validation/                   audit JSON, pytest.xml, documentation report (ignored scratch)
backend/main.py, settings.py        live read/simulate/retrieve/export API, readiness and server-only settings
backend/schemas.py                  strict input, preview and versioned saved-run contracts
backend/ingest.py, publish.py       read-only parser and admin-only transactional workbook publication
backend/engine/graph.py, policy.py, evidence.py   directed graph, unverified rules and telemetry gap comparison
backend/tests/                     graph/policy, importer validation and startup tests
frontend/src/                      React change form, Cytoscape graph, results, evidence and gap view
frontend/package-lock.json         installed frontend lock
supabase/migrations/001_initial.sql applied private-schema migration
config/workbook_mapping.json        exact public sheets/rules plus explicit interpretations
config/exploratory_policy.json      isolated illustrative policy definition, unverified
fixtures/                          retail references and two manual public-rule traces
scripts/validate_workbook.py        source audit and optional CLI preview
scripts/check_project.py, benchmark.py, smoke_supabase.py  consistency and live/latency checks
requirements.lock, pyproject.toml   Python dependencies
.env.example, .gitignore            blank secret fields and ignore policy
docs/evaluation.md, architecture.md, demo.md  evidence, actual architecture and walkthrough
```

Remaining human/external actions: team rehearsal, credential rotation and final submission. R2/R5 are final project decisions; official expected-output validation remains unavailable. `backend/engine/analyse.py` and `explain.py` implement the separate illustrative policy and grounded actions; preview 0.6 has an alternative uncertain witness. Current verification is in ignored `work/validation`. Do not recreate a second live progress file.

Preserve original source/reference artifacts. Keep intermediates in work/ and final shareable artifacts in outputs/. PROJECT.md remains the only live context/handover document.

## 5. Task register and roadmap

Allowed statuses: **Pending, In Progress, Completed, Blocked**. Each row specifies dependencies, acceptance and implementation/verification. A dependency on unfinished work normally means Pending. Independent preparatory code can be In Progress; do not mark a task Completed until its own acceptance criteria are met. GRAPH-01/02 consume the implemented canonical input portion of SPEC-01; final saved-result work remains open. Planned paths remain marked by the section/column heading; “not implemented; not run” is deliberate.

### Baseline - planning and reference work

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant existing files | Implementation / verification |
|---|---|---|---|---|---|---|
| REV-01 | Review supplied documents and produce corrected guide | Completed | Supplied three PDFs | All 24 proposal sections evaluated; corrected design, citations, roadmap and visually checked PDF | outputs/ImpactLens_Revised_and_Validated_PS04_Development_Guide.pdf; work/blueprint/build_guide.py | 41 pages/41 bookmarks verified; previous visual review completed; rules caveat explicit |
| REF-01 | Provide Supabase schema reference | Completed | REV-01 design | Eight tables, snapshot FKs, parallel edges, provenance and restricted-role plan included | work/blueprint/schema.sql; outputs/ImpactLens_Reference_Appendices.zip | Reference supplied and ZIP matches bytes; live SQL execution is DB-01, not part of this completion |
| REF-02 | Validate illustrative propagation examples | Completed | REV-01 policy | Synthetic cycles, paths, direction, scope and evidence checks pass | work/blueprint/design_check.py; outputs/ImpactLens_Reference_Appendices.zip | 18/18 unittest cases pass; archived retail result reproduced; not official rules |
| DOC-01 | Establish persistent state and agent handover | Completed | REV-01, REF-01, REF-02 | Required context sections, truthful task counts, agent entry point, verified references and final handover recorded | PROJECT.md; AGENTS.md; work/handover/verification.json | Source/artifact audit complete; 18 tests pass; 36-task IDs, dependencies, phase counts, paths and required sections checked by work/handover/check_project.py |

### P0 - input semantics (H0-1, all)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| MAP-01 | Inspect public workbook and record exact mapping/rules | Completed | Public workbook supplied | README/sheets read; IDs/direction/enums/rule precedence/root inclusion mapped; two cases solved | config/workbook_mapping.json; docs/evaluation.md | Exact mapping, all source rows validated, CH001/CH003 manually traced and tested; ambiguities A1/A2 explicit; docs/evaluation.md |
| SPEC-01 | Freeze canonical data/API fixtures | Completed | REV-01; MAP-01 for official mapping only | Typed node/edge/change/result contract; missing scope normalized; benchmark unverified until mapped | backend/schemas.py; fixtures/; config/exploratory_policy.json | Strict typed component/dependency/change/preview contracts plus versioned StoredResult/SavedRun; missing scope normalized; benchmark status unverified; schema validation tests pass. |

### P1 - initialization (H1-2, all)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| SET-01 | Scaffold app and reproducible tools in this root | Completed | DOC-01 | Backend/frontend start minimally; interpreter/Node versions and locks recorded; ignores and Git initialized if development authorized | backend/; frontend/; requirements.lock; .gitignore | Python/Node locks installed; API startup/live/setup verified; UI production build and browser startup pass; Git initialized with a local root commit |
| SET-02 | Define environment and prove Supabase connectivity | Completed | SET-01; user-supplied Supabase configuration | Placeholder env example; runtime/admin separation; successful restricted-role query with TLS | backend/settings.py; .env.example | Admin and generated restricted runtime login connected over client TLS; schema USAGE, input SELECT, run INSERT and topology INSERT denial verified. Secrets remain in ignored .env |

### P2 - database and ingestion (H2-5, A)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| DB-01 | Apply migration and access controls | Completed | SET-02, REF-01 | Eight tables/FKs/indexes present; runtime cannot modify topology; private exposure verified | supabase/migrations/001_initial.sql | Migration applied in private schema; eight tables/FKs/indexes verified by live import; anon/authenticated USAGE denied; runtime reads components, cannot INSERT/UPDATE/DELETE topology, can INSERT runs. |
| DATA-01 | Build canonical importer and source provenance | Completed | SPEC-01, DB-01 | Canonical fixture imports; source rows retained; invalid IDs/enums rejected; missing scope normalized | backend/ingest.py; backend/tests/test_ingest.py | Canonical workbook parsed/validated before transactional publication; 819 original source rows retained in Supabase. Invalid IDs/enums/formulas rejected in parser tests; live FK rollback verified. |
| DATA-02 | Adapt and validate official workbook import | Completed | DATA-01, MAP-01 | Real sheets map correctly; counts reconciled; formula cells/duplicates/unresolved telemetry handled explicitly | config/workbook_mapping.json; backend/ingest.py | Official workbook mapped and published: 60 components, 107 edges, 819 source records, 36 changes; formula/duplicates/unresolved telemetry parser checks pass. |
| DATA-03 | Publish atomic immutable snapshots | Completed | DATA-01 | Import rollback leaves no partial snapshot; repeated hash+mapper creates no duplicate; old versions remain queryable | backend/repository.py; scripts/check_snapshot_isolation.py | Atomic publisher, deterministic IDs, mapping-version collision guard and FK rollback passed. Live disposable variant produced second snapshot, both queryable; repeat publish returned created=False. Original graph/run unchanged. |

### P3 - graph and discovery (H2-5, B)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| GRAPH-01 | Build keyed MultiDiGraph from canonical input | Completed | SET-01, SPEC-01 | Correct provider/consumer direction; parallel edges preserved; stable IDs and no dangling endpoints | backend/engine/graph.py; backend/tests/test_direction.py | Frozen provider-to-consumer MultiDiGraph; duplicate/dangling validation and stable parallel keys pass test_graph_policy.py; canonical input portion of SPEC-01 available |
| GRAPH-02 | Compute structural reachability and cycle groups | Completed | GRAPH-01 | BFS depth correct; root/self-loop handling explicit; cycles terminate; bounded witnesses | backend/engine/graph.py; backend/tests/test_propagation.py | Deterministic BFS, SCC cycle groups, root/self-loop handling and bounded witnesses pass; two actual cycle groups found |
| DISC-01 | Normalize observations and retain evidence gaps | Completed | GRAPH-01, SPEC-01; MAP-01 for workbook fields | Caller reversal, aliases/dedupe/window rules explicit; unresolvable observations retained; no hard-coupling inference from counts | backend/engine/evidence.py; backend/ingest.py | Explicit provider/consumer IDs need no caller reversal or aliases; unique observation rows retained, grouped by pair across all synthetic rows with no freshness score. Live gap view: 105 observed pairs, zero undeclared, two declared not seen; unresolved endpoints retained. |

### P4 - risk and evidence (H5-8, B)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| POL-01 | Compile and validate public-rule adapter under the project interpretation | Completed | MAP-01; user-final ideal R2/R5 interpretation | Exact public labels/transitions/aggregation/exclusions mapped; unsupported cases rejected; source rule IDs retained | backend/engine/policy.py; fixtures/ | R1-R6 preview tested with 2 manual traces and 36 bounded-witness checks. User finalized R5 Degraded over an Uncertain alternative with uncertainty retained separately, and R2 Schema incompatible -> Data on the first hop. Adapter behavior is accepted; `rule_status` remains unverified and benchmark disabled only because organizer expected outputs are unavailable. |
| POL-02 | Integrate explicit exploratory state engine | Completed | GRAPH-02, SPEC-01, REF-02 | Alternate risk paths preserved; admitted depth separate; scope sentinel normalized; deterministic state/witness selection | backend/engine/analyse.py; backend/tests/test_exploratory_analysis.py | Pure bounded-state `illustrative-v1` engine and typed unsaved API route integrated separately from public preview. Known/possible risk, first-hop missing scope, cycles and deterministic witnesses pass 8 focused cases; 57 app tests, Ruff, live endpoint/OpenAPI pass; no run writes and benchmark 409. |
| CONF-01 | Derive evidence tiers and uncertainty flags | Completed | DISC-01, POL-02 | Source grades/provenance produce explainable ordinal tiers; high consequence survives weak evidence; unavailable freshness/conflict inputs are stated unknown | backend/engine/evidence.py; backend/tests/test_evidence.py | Missing source rows reduce tier to UNKNOWN, telemetry-only support caps at MEDIUM, weakest edge determines path tier without lowering consequence. Reasons cite source rows. Freshness unknown without as-of, conflicts not assessed without independent source. 58 tests, Ruff and live 22-impact check pass. |

### P5 - backend API (H5-10, A)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| API-01 | Implement typed read routes and health checks | Completed | SET-01, SPEC-01, DATA-03 | Dataset/rules/graph contracts validate; readiness reflects DB/data; consistent errors | backend/main.py; backend/schemas.py; backend/repository.py | Live readiness 200 only with selected dataset/rule; datasets, rulesets, graph, practice changes all read from Supabase. Empty/no-DB behavior tested. |
| API-02 | Wire analysis with version/mode validation | Completed | API-01, POL-02, CONF-01; POL-01 for benchmark | Exact snapshots/rules pinned; benchmark unavailable while unverified; complete counts and error limits | backend/main.py; backend/tests/test_startup.py | Saved/illustrative routes pin versions and validate typed modes; benchmark remains 409. Description max 2,000; configurable 5,000-node/20,000-edge limits return 413 before traversal. Unit and live smoke pass. |
| API-03 | Persist/replay/export results | Completed | API-02 | Save before 201; retries return same run; conflicting key 409; concurrent insert handled; history reproducible; export mode honest | backend/repository.py; backend/main.py | First save 201, replay 200, changed input under same key 409, concurrent same-key insert/replay, typed stored result and historical GET verified. CSV includes pinned IDs and unverified exploratory status. |

### P6 - frontend (H2-10, C)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| UI-01 | Build change form and result table; align landing/workspace design | Completed | SET-01, SPEC-01 | Snapshot/rule mode visible; typed form; counts/table agree; no frontend scoring; landing/workspace navigation | landing_page.html; frontend/workspace.html; frontend/src/; frontend/vite.config.ts | Chrome passed focused/full graph paint, viewport fit, Degraded filter and source-row evidence at 1200/400/320px. See docs/evaluation.md for Safari scope. |
| UI-02 | Add responsive graph interaction and evidence drawer | Completed | UI-01 | Readable bounded graph, resize handling, fit/zoom/focus controls, responsive legend and cleanup; preserve evidence/table alternatives | frontend/src/ImpactGraph.tsx; frontend/src/App.tsx; frontend/src/App.css | Build/lint/diff pass. Chrome Guest saved run, bounded fit/zoom, full 60/107 and focused 2/1 views, larger/compact and 400/320px graph screenshots pass. Callback/observer cleanup implemented. No policy changes. |
| UI-03 | Integrate API and complete error/empty states | Completed | UI-02, API-03 | Actual submit/result/reload works; errors distinct; filters display-only; visible count does not alter analysis | frontend/src/api.ts; frontend/src/App.tsx | One-process browser demo verified submit, saved URL reload, filter 2→1→0→2 without changing totals, explicit empty state and status-specific errors; backend unavailable path is tested in API. Broader accessibility is TEST-03. |

### P7 - explanations and integration (H8-12, B then all)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| EXP-01 | Generate grounded explanations and test actions | Completed | POL-02, CONF-01 | Each impact links edges/sources/rules; shortest and risk paths distinguished; action templates deduplicate | backend/engine/explain.py; backend/tests/test_exploratory_analysis.py | Illustrative impacts cite possible/known/shortest/uncertain witnesses, source IDs and internal ILL-01..05 rule IDs; targeted actions deduplicate. 60 app tests and Ruff pass; live S006 returned 22 explained impacts and 16 unique actions. Public preview remains a separate basic explanation. |
| INT-01 | Verify complete source-to-action flow | Completed | API-03, UI-03, EXP-01 | Input -> saved run -> graph/table -> why/evidence -> useful test; all use same snapshot; history reload matches | backend/; frontend/src/App.tsx; docs/evaluation.md | Existing CH001 source-to-action flow and saved reload passed. UI now fetches run first, then its pinned graph/practice/evidence and uses pinned rules on resubmit. Safari loaded second-snapshot variant name/IDs, saved a new historical run, and reloaded it with matching result/explanation. Illustrative action endpoint passed separately. |

### P8 - testing and evaluation (H12-16, all; tests accompany earlier tasks)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| TEST-01 | Verify application engine edge cases | Completed | GRAPH-02, POL-02, CONF-01 | Direction, cycles, diamonds, parallel contracts, shuffled order, unknowns and excluded-shortcut tests pass in app implementation | backend/tests/test_graph_policy.py; backend/tests/test_exploratory_analysis.py | Public preview and illustrative engine checks cover direction, cycles/self-loops, true diamond competing witnesses, parallel contracts, shuffled determinism, unknowns and excluded shortcuts. Focused suite 35 passed; full app suite 62 passed, Ruff clean. Official score remains unverified. |
| TEST-02 | Verify import/API/access failures | Completed | DATA-03, API-03 | Atomic rollback, bad IDs, version isolation, concurrency, DB failure and unauthorized topology writes tested | backend/tests/test_ingest.py; scripts/check_snapshot_isolation.py | Parser rejection, live FK rollback, mapping collision guard, idempotent/concurrent saved run, restricted grants, 503 fail-closed and benchmark guard verified. Old/new snapshot and pinned-run isolation passed live twice; second import idempotent. |
| TEST-03 | Verify browser workflow and accessibility | Completed | UI-03, INT-01 | Submit/retrieve/filter/select flows pass; table alternative, errors and no secret in bundle verified | frontend/; docs/evaluation.md | CH001/CH003/history/filter/empty flows passed. Isolated Chrome AX exposed caption/toggle controls; Tab+Return changed result and live explanation; unknown run showed retryable error. Built-secret scan passed. Safari full-keyboard preference caveat documented. |
| EVAL-01 | Record benchmark and latency evidence | Completed | POL-01, INT-01, TEST-01 | Allowed public expectations checked; component/risk pairs, errors, p50/p95 and machine config recorded; no fabricated score | scripts/benchmark.py; docs/evaluation.md | Public manual pairs/invariants and errors recorded without official score. Final Darwin arm64/Python 3.12.14 smoke: engine 0.04/0.04 ms and API replay 467.51/686.66 ms p50/p95 over 5 samples. Scope and older 10-run evidence documented. |

### P9 - package and documentation (H16-19, all)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| REL-01 | Package a reproducible local/hosted app | Completed | INT-01, TEST-01, TEST-02, TEST-03 | Build from locks; one process serves UI/API; readiness and sample simulation work; local option retained | backend/main.py; frontend/ | Accepted as local-only scope per H16 cut. Locked one-process loopback build served UI/API; configured readiness/simulation passed. No hosted claim or public binding because authentication is absent. |
| REL-02 | Write setup, evaluation and contribution docs | Completed | REL-01; available EVAL-01 evidence | README/runbook, assumptions, role/tool/reuse disclosure and limitations match actual app | README.md; docs/architecture.md; docs/evaluation.md; docs/submission.md | Setup, architecture, evaluation, eight-minute script, role/reuse/AI disclosure, allowed claims, security boundary and final organizer checklist match the accepted local release. Actual names/links remain team inputs. |
| REL-03 | Rehearse fresh start and honest fallback | Completed | REL-01, REL-02 | New environment can start; tested local Supabase if available, otherwise labeled read-only replay; no fake live demo | docs/evaluation.md | Isolated credential-free copy installed locks with local caches, passed 63 tests/Ruff/build, served UI/liveness and failed readiness honestly. Configured checkout then passed live Supabase smoke. Temporary copy/server removed after evidence. |

### P10 - freeze and final acceptance (H19-22, all)

| ID | Task | Status | Dependencies | Acceptance criteria | Relevant files (planned) | Implementation / testing |
|---|---|---|---|---|---|---|
| FINAL-01 | Freeze and run final regression | Completed | TEST-01, TEST-02, TEST-03, REL-03 | Normal/unseen-style/failure checks pass on actual demo machine; only blocker fixes after H19 | docs/evaluation.md | 63 tests, Ruff, Vite build, source audit, 18 reference checks, clean install/fallback, live Supabase smoke, browser keyboard/error flow, limits and project consistency passed. Feature freeze begins after release commit. |
| FINAL-02 | Rehearse eight-minute presentation | In Progress | FINAL-01, EXP-01 | 1 min problem, 1 architecture, 3 live demo, 1 unseen case, 2 jury questions; everyone explains their work | docs/demo.md | Exact eight-minute, three-member script and fallback are ready; the three humans must perform the timed rehearsal and insert actual names. |
| FINAL-03 | Verify submission and final handover | Pending | FINAL-02, REL-02 | Runnable source, event commits, docs/evaluation/disclosure ready; limitations and unverified items explicit; PROJECT.md current | README.md; PROJECT.md; docs/submission.md; outputs/ | Local package/checklist/handover are ready. Pending human rehearsal, credential rotation and organizer-provided repository/video/form destinations; no external submission authorized. |

### Milestones and scope cuts

- H5: schema/import + keyed graph + mocked UI; if official import blocked, use canonical fixtures and show the gap.
- H9 target: first actual API-to-UI analysis. If missed, all members focus on integration.
- H12 gate: full source-to-action flow before optional work.
- H16: prefer a local demo over unfamiliar hosting work.
- H19: feature freeze. H19-20 regression; H20-21 only blockers/submission; H21-22 rehearsal/fallback/rest.
- Cut first: AI summaries, OpenAPI diff, mitigation preview, live connectors, extra screens and animation. Next cut rich snapshot-diff UI; retain version IDs. Do not cut direction, cycle, path/risk/evidence, security or failure checks.

## 6. Current implementation, testing and unresolved work

### Completed and partial work

Accepted: source review/reference/context baseline, scaffold/tools, canonical contracts, public workbook mapping/publication and version isolation, keyed graph/reachability, telemetry gap comparison, private Supabase schema/access controls, saved-run API, integrated accessible local UI, separate illustrative state/evidence/action engine, historical flow, clean release packaging, evaluation and final regression. External work includes the three-person rehearsal, event submission and any future official scoring.

### Verification evidence

| Check | Latest result / scope |
|---|---|
| Application tests | 63 passed in the final full suite; one upstream Starlette/HTTPX warning. Re-run if code changes. |
| Reference tests | 18 passed, unchanged illustrative policy only. |
| Public workbook | Counts/819 source records validated; unchanged SHA-256 d1a3f28acefc0f6ed7514d982adc0a7857c43cb5e62e8bbdc9a556a3441bc365. |
| Public cases | CH001/CH003 match independently traced pairs; all 36 changes have bounded connected witnesses. No official answer-key score. |
| Frontend | TypeScript + Vite production build passed; CH001/CH003/CH009/history flows verified. Isolated Chrome AX/keyboard selection and retryable 404 passed. Targeted built-asset secret scan passed. |
| API | Live readiness and read routes, typed saved POST/GET/export, idempotent replay/conflict/concurrent insert and benchmark 409 verified. Separate typed illustrative preview returns known/possible risk, source-backed ordinal evidence and deduplicated actions without run writes. CH009 version-4 result retained alternative uncertain edge/source IDs; historical schema-3 run still loads. |
| Supabase/SQL/persistence | Private eight-table migration applied; public workbook published (60 components, 107 edges, 819 source rows, 36 changes); admin/runtime TLS, grants and saved runs verified. Controlled second snapshot and pinned old/new run isolation passed; repeat variant import was idempotent. |
| Documentation | scripts/check_project.py checks current 36-task totals, phases and required files; submission and eight-minute runbooks are included. |
| Original PDF/ZIP | Preserved; earlier review recorded 41 pages/41 bookmarks and CRC/source matches. No regeneration during this task. |

Run `.venv/bin/python -m pytest -q`, `npm --prefix frontend run build`, `.venv/bin/python scripts/check_project.py` and `.venv/bin/python work/blueprint/design_check.py` as appropriate to changed scope. Complete reproducible commands and caveats are in README.md/docs/evaluation.md. Do not run the mutating PDF finalizer for an application health check.

### Known issues, risks and debt

| ID | Finding / impact | Resolution owner / state |
|---|---|---|
| GAP-01 | Workbook is supplied/mapped and the user finalized ideal R5/R2 semantics; organizer expected outputs/answer keys are unavailable. | POL-01 is accepted under the project interpretation. Keep `rule_status=unverified` and benchmark disabled until official expected-output validation; do not claim organizer approval. |
| GAP-02 | Supabase connection and private-schema grants passed; admin password was exposed in chat. | User must rotate admin password and update ignored `.env` before sharing or deployment. |
| GAP-03 | Legacy missing-scope sentinel needed normalization. | Canonical None/blank/* normalization tested; migration uses NULL; live import/read path verified. |
| GAP-04 | Separate illustrative possible-risk, evidence-tier and grounded-action engine is complete. Dataset has no authoritative as-of date or independent conflict source. | Freshness remains unknown and conflicts not assessed; never fabricate percentages. Public preview remains separate/unverified. |
| GAP-05 | Historical PDF generator/finalizer paths and non-idempotent bookmarks. | Avoid unrelated document regeneration. |
| GAP-06 | Credential-free fallback and live saved-run replay passed; hosted authentication is absent. | Local release accepted; keep loopback binding. Hosted work requires explicit architecture and authorization. |
| GAP-07 | Release checkpoint is local only; no remote push/submission. | `.env`, node_modules, dist and work scratch are ignored. Commit locally, then add organizer links when supplied. |
| GAP-08 | Starlette warns that HTTPX TestClient support is deprecated. | Current pinned tests pass; revisit dependency integration if it stops working. |

### Files changed in resumed development

Backend schemas/parser/graph/public policy/evidence/settings/repository/publisher/API and tests; config mappings; manual public fixtures; validation/documentation scripts; integrated frontend and proxy; package locks; README/architecture/evaluation/demo docs and this live record. Original workbook, reference SQL/algorithm/PDF/ZIP unchanged. Credentials remain only in ignored `.env`; database migration, publication and saved-run writes occurred and are recorded above.

## 7. Persistent decisions and user instructions

| Decision | Rationale / authority |
|---|---|
| DEC-01: three people, 22 hours | Explicit user correction of the previous four-person/24-hour plan. Parallel ownership with final three hours protected. |
| DEC-02: Supabase, no SQLite | Explicit user preference; original guide already selected Supabase. Use Postgres for persistence and Python for analysis. |
| DEC-03: keep a small deterministic core | The benchmark favors correct graph/risk/path behavior. AI is optional and should not replace the engine. |
| DEC-04: keyed multiedges | Corrects DiGraph overwrite risk while preserving multiple contracts/evidence. |
| DEC-05: distinguish structural and policy-admitted depth | Contract exclusions can invalidate a shortest structural shortcut. Risk paths can differ again. |
| DEC-06: evidence separated from consequence | Corrects unsupported 93%/98% confidence claims and severity dilution by weak evidence. |
| DEC-07: immutable dataset/rule/result versions | Makes saved analyses reproducible through architecture evolution. |
| DEC-08: private backend data gateway | Concrete security choice replaces blanket “RLS optional”; no frontend database credentials. |
| DEC-09: compact result JSONB | At this scale, one saved response avoids premature impact/recommendation table complexity. |
| DEC-10: official and exploratory policies isolated | Missing workbook must not be hidden by presenting a made-up formula as the benchmark. |
| DEC-11: source-backed uncertainty view as optional feature | More feasible and defensible than learned outage prediction or hardcoded mitigation improvements. |
| DEC-12: root PROJECT.md is the living handover | Explicit user request. Existing PDF remains a reference snapshot; future code changes must update this file immediately. |
| DEC-13: final project R5/R2 handling | User directed the project to use the ideal interpretation: Degraded is the supported label when a separate Uncertain path exists while uncertainty remains visible; Schema incompatible maps to Data only for first-hop filtering. This closes the project ambiguity but is not an organizer ruling. Keep `rule_status=unverified` and benchmark 409 until official expected-output validation. |

Coding conventions: typed schemas; stable IDs; pure graph/policy/evidence functions without SQL/env/HTTP; parameterized queries in one repository boundary; deterministic ordering; UTC stored timestamps and explicit source timezone handling; user-facing timestamps in IST; no silent enum coercion or fabricated missing values. Small modules and meaningful tests; preserve functionality and avoid unrelated refactors.

Ask the user before a **major unapproved architecture/scope change** (e.g. database replacement, multi-tenancy, changing direction semantics or adding paid external dependencies). Routine choices inside the recorded design do not require repeated confirmation. Do not treat a future-agent handover as permission to deploy externally or implement unrelated features.

### Attempts, corrections and recoverable failures

- 2026-11-28 17:14 IST: a redundant focused-test command referenced removed `test_direction.py` and `test_propagation.py` filenames and collected no tests. The actual modules are `test_graph_policy.py`, `test_exploratory_analysis.py` and `test_evidence.py`; the corrected focused run passed 37/37, and the full suite passed 63/63.

- Prior PDF workflow attempted `fitz`/PyMuPDF; bundled Python lacked it (`ModuleNotFoundError`). Used pypdf for extraction and pypdfium2 for rendering. Do not repeat installation attempts merely to inspect these PDFs.
- Initial algorithm tests covered 15 toy cases. Review found policy-excluded shortcuts could misclassify direct/indirect depth; added contract exclusion/scope tests and separate admitted depth. Current 18-case reference passes.
- Original plan used four people/24 hours; revised to user's three people/22 hours. Do not revert it based on old source text.
- DOC-01 originally found no Git repository; Git was initialized later and now has two local commits before this handoff edit. Do not use reset/clean to “repair” it.
- No failed live deployment occurred. DB migration and application integration subsequently succeeded; see current checkpoint.

## 8. Mandatory continuous-update protocol

1. **Before each task:** read this file, applicable AGENTS.md instructions and relevant code; compare actual state to the record. Follow the latest checkpoint, not presumed chat history.
2. Select a task ID with acceptance criteria and file scope; mark **In Progress before implementation**. Record assigned agent/person and intended next checkpoint in the handover.
3. For complex work, split checkpoints (contract, implementation, verification). After every meaningful code/file change, decision, failure or test result, update current state and the concise history; do not wait for whole-feature completion.
4. Record actual commands/outcomes and limitations. Do not store secrets, long raw logs or fabricated pass results. Link evidence under work/ when useful.
5. Before switching tasks, verify what exists, record partial work/unresolved errors and set the status accurately. **Completed requires acceptance plus recorded verification.**
6. Update task counts/phase progress from the register after status or scope changes. New accepted tasks change the denominator; note why. In Progress earns no completion credit.
7. Keep the current task, last completed task, Git reference, exact next action and recovery instructions synchronized before stopping, handoff or context exhaustion.
8. Resolve contradictions by inspecting implementation/tests and correcting documentation. Do not silently rewrite the architecture or treat stale prose as executable truth.
9. Coordinate multiple agents with explicit task/file ownership in this file. Re-read the latest version before editing shared sections; merge another agent's updates, never overwrite them with a stale full-file copy. Do not claim an already owned task without coordination.
10. Keep history concise; move bulky logs to work/, but retain decisions, active blockers and latest accepted verification here. Future agents must read AGENTS.md and this file. Updating this record is part of every meaningful task, not a separate optional cleanup.

## 9. Agent handover and recovery

- **Accepted checkpoint:** 34/36 total and 30/32 application tasks Completed. UI-01 passed production browser checks. R2/R5 are final project policy.
- **Owner/state:** team owns FINAL-02 rehearsal (In Progress) and FINAL-03 event submission (Pending).
- **Immediate work:** use the current demo and submission checklist. Add team names, rotate the exposed admin password, conduct the eight-minute rehearsal and fill in the event links.
- **Rule boundary:** user-final ideal R5 gives Degraded over an Uncertain alternative while keeping `uncertainty_any=true`; R2 maps Schema incompatible to Data only at the first hop. Preview 0.6 includes a separate uncertain edge/source witness. Illustrative `possible_risk` is available only through the unsaved `illustrative-v1` endpoint. The choice is project-final but not organizer-validated, so benchmark stays 409 until official expected-output validation. Exact source mapping is `config/workbook_mapping.json`.
- **Useful code:** `backend/ingest.py` parser, `backend/publish.py` publisher, `backend/repository.py` gateway, `backend/engine/`, `backend/main.py`, `frontend/src/App.tsx`, `frontend/src/ImpactGraph.tsx`, `scripts/check_project.py`, and `docs/{evaluation,demo,submission}.md`.
- **Verification/recovery:** see docs/evaluation.md for the latest v2 checks. The running release is http://127.0.0.1:8014/. README.md documents a fresh startup on port 8000. Use scripts/check_project.py to validate the register.
- **Secrets/security:** ignored `.env` contains URLs and selected IDs. Never print or commit credentials. The user must rotate the pasted Supabase admin password and replace `IMPORT_DATABASE_URL` in `.env` before sharing/deployment. Keep loopback binding until hosted authentication/access controls are built.
- **Git:** current checkout is on `main` and synced to `origin/main` (`https://github.com/Ironankit525/impactlens.git`). No external event submission was performed.

## 10. Development history

Times are IST. Entries below are historical checkpoints; Section 1 and Section 9 override older "next action" and missing-setup statements. Historical work before this document has a date but no invented precise timestamp.

| Date/time | Task | Changes / affected files | Verification | Remaining issue / next action |
|---|---|---|---|---|
| 2026-11-28 19:33 | UI-02 | Added responsive graph cards/layout/controls/legend, bounded fit and ResizeObserver cleanup. Removed leftover CSS conflict markers, preserving pre-redesign side. | Build/lint/diff pass; Chrome Guest saved CH001, zoom/Fit, full/focused, larger/compact and 400/320px graph checks passed. | Human rehearsal/names/password rotation/submission links remain; no backend changes. |
| 2026-11-28 17:58 | UI-01 | Integrated supplied landing as home; matched workspace typography/palette/logo/graph/panels; added workspace entry, CTAs and legacy saved-link redirect. Updated README/demo/evaluation. | Production build/lint/63 tests/project check/diff pass; home/workspace HTTP 200; Vite dev serves both correct titles; Safari desktop live CH001/reload/legacy redirect and 390×844 top-layout screenshots passed. Temporary Vite dev server stopped; port-8000 preview retained. | Lower mobile scrolling screenshots limited by transient native window errors; human rehearsal/names/password rotation/submission links remain. |
| 2026-11-28 17:15 | POL-01 | User finalized the ideal R2/R5 interpretations; updated canonical mapping language, UI/docs/handover, and removed organizer clarification as a project blocker. | Adapter behavior already matched the decision; 37 focused tests and 63 full tests passed, plus Ruff, frontend lint/build, mapping JSON, project consistency and diff checks. | Benchmark remains disabled without official expected-output validation; human rehearsal, names, password rotation and submission links remain. |
| 2026-11-28 16:40 | API-02 / TEST-03 / EVAL-01 / REL-01-03 / FINAL-01 | Added graph limits and assistive table semantics; completed clean install/fallback, browser keyboard/error acceptance, final docs/checklist and feature freeze. | 63 tests, Ruff, Vite build, workbook audit, 18 reference checks, live Supabase smoke, current latency replay, isolated Chrome Guest flow, project check and secret scans. | Human rehearsal/names/password rotation/submission links and organizer R2/R5 confirmation remain. |
| 2026-11-28 16:30 | TEST-01 | Added illustrative parallel-contract/direction and known-versus-uncertain diamond cases; accepted engine edge-case coverage across both policies. | 35 focused tests, 62 full app tests, Ruff and diff check passed; docs/evaluation.md records scope. | TEST-03 keyboard/error acceptance remains; benchmark interpretations unverified. |
| 2026-11-28 16:28 | TEST-03 / TEST-01 | Closed a follow-up Safari test when the active window switched to an unrelated page; stopped its temporary server. Marked independent TEST-01 engine coverage review In Progress. | No UI input sent to the unrelated page; `9ded40d` was committed clean with 60 tests, Ruff, Vite build, project check and staged/bundle secret scans. | Verify engine acceptance; retry keyboard/error browser flow later without changing the user's active window. |
| 2026-11-28 16:25 | TEST-03 partial | Restored saved change type/contract/description in frontend form; edits now clear the old result and run URL. Updated evaluation and handover evidence. | Vite build passed; Safari CH003 Event-incompatible saved run restored all fields and result; description edit removed results/hash. Temporary tab/server closed. | Full keyboard/screen-reader row traversal and browser error-state flow remain. |
| 2026-11-28 16:20 | POL-02 / CONF-01 / EXP-01 / INT-01 | Added pure illustrative engine, conservative evidence and grounded actions with typed unsaved endpoint. Fixed UI historical-run loading to fetch pinned graph/rules before rendering. | 60 app tests, Ruff, Vite build, live illustrative preview (no DB writes), 36 public practice changes bounded, Safari second-snapshot name/IDs/submission/reload, targeted built-asset secret scan. | TEST-03 full keyboard/screen-reader traversal and browser error-state acceptance; hosted controls and organizer rule confirmation remain. |
| 2026-11-28 15:27 | POL-02 partial | Added separate uncertain edge/source witnesses to preview 0.6/schema 4, persisted them, exported them in CSV, and rendered them in graph/explanation. | 49 app tests, Ruff, Vite build, live CH009 S011 Degraded plus uncertain alternative, browser AX selection, schema-3 saved-run compatibility. | Dedicated illustrative possible-risk engine and confidence derivation remain; benchmark disabled. |
| 2026-11-28 15:21 | DATA-03 / TEST-02 | Added opt-in live `scripts/check_snapshot_isolation.py`, documented its persistent variant side effect in README/evaluation, and accepted both tasks. | First run published one changed-name workbook snapshot; old graph/saved run were unchanged; new dataset/rule/run IDs differed. Second run returned `variant_created=False`. Original workbook unchanged. | Start POL-02/CONF-01; official rule interpretations remain unverified. |
| 2026-11-28, earlier session | REV-01 / REF-01 / REF-02 | Reviewed three PDFs; produced corrected PDF, reference SQL, test script and ZIP under outputs/ and work/blueprint/. Incorporated 3-member/22-hour constraint. | 41 pages rendered/reviewed; 18 toy tests and retail assertions passed; output references included. | Workbook absent; app not built. |
| 2026-11-28 11:10 | DOC-01 | Created bootstrap PROJECT.md; inspected root and ancestor instructions. | No pre-existing PROJECT.md/AGENTS.md/app manifests; Git reports no repository. | Audit source files and preserve accurate state. |
| 2026-11-28 11:11 | DOC-01 | Updated checkpoint after reference/script/schema review. | 18/18 reference tests pass; SQL eight tables confirmed; missing-scope adapter gap identified. | Retain gap for app integration; verify delivered artifacts read-only. |
| 2026-11-28 11:12 | DOC-01 | Created work/handover/verification.json; expanded this file with architecture, roadmap, decisions and handover. | PDF 41 pages/bookmarks; ZIP CRC/source bytes/retail result pass. | Add agent entry point and run documentation consistency check. |
| 2026-11-28 11:18 | DOC-01 | Added AGENTS.md and work/handover/check_project.py; recorded the 36-task roadmap and missing-scope integration gap in PROJECT.md. | Reference checks/artifact evidence remain passing; documentation checks next. | Verify counts/paths and finalize handover. |
| 2026-11-28 11:19 | DOC-01 | Completed PROJECT.md and AGENTS.md; finalized recovery instructions and progress totals; generalized documentation checker to derive counts from the register. | Documentation checks PASS; 4/36 overall (11.1%), 0/32 application (0%); 18 reference tests passed; PDF/ZIP unchanged. | No active task. Next authorized application work: SET-01; official mapping remains blocked. |

### Setup checkpoint: references restored

Restored the revised PDF/ZIP, SQL, 18-test reference and retail fixtures in this root. Added .gitignore, Python/Node version selectors, pyproject.toml, blank .env.example and migration draft. Updated AGENTS.md to make PROJECT.md authoritative over PROJECT_STATE.md instructions. Original workbook remains at root and unchanged. Migration draft uses NULL for missing contract scope; the historical reference SQL remains unchanged. No Supabase connection attempted. Next: install dependencies, validate exact workbook schema/rules, and build startup checks.

Setup recovery: uv initially could not write the shared cache at ~/.cache/uv under the filesystem sandbox. Retry with UV_CACHE_DIR inside work/cache/uv; no extra permissions or application changes are needed.

### Register reconciliation checkpoint - 2026-11-28 12:10 IST

- Reconciled obsolete setup/architecture/file/handover statements with actual code, preserved earlier checkpoint history below, and accepted MAP-01/SET-01/GRAPH-01/GRAPH-02. Current totals: **8/36 (22.2%)**, application **4/32 (12.5%)**, 4 In Progress / 23 Pending / 1 Blocked. scripts/check_project.py passes and wrote work/validation/documentation_check.json.
- Corrected CLI audit persistence wording to `not_used_read_only`: this command never inspects or connects database configuration. No connectivity inference from a standalone workbook audit.
- Safari responsive mode was restored to normal after the limited mobile check. Final teardown and final evidence refresh next.

### Resumed development checkpoints (historical sequence; current state is section 1)

Final teardown: refreshed the source audit and CH003 CLI report successfully; documentation consistency passed with 8 Completed / 4 In Progress / 23 Pending / 1 Blocked. Frontend source/build scan found no DATABASE_URL, IMPORT_DATABASE_URL, Postgres URI or Supabase service-role references. Git ignore checks cover .env, .venv, work, node_modules and dist. Frontend README now points to the real root setup instead of Vite boilerplate. Backend stop exposed the expected retryable API-unavailable UI; both owned servers stopped cleanly and the temporary browser tab closed. No credentials, database writes, commits or external deployments occurred. Exact next task remains SPEC-01 final version-pinned persisted/exploratory models, then POL-02/CONF-01; Supabase remains deferred.

## Resumed development checkpoint - 2026-11-28 11:49 IST

- User authorized continuing under AGENTS.md. Owner: Codex (single agent). SET-01 and MAP-01 remain **In Progress**; first checkpoint is a working local scaffold plus exact workbook mapping and source-row validation.
- Inspected actual code: Git is initialized (no commits), Python 3.12.14 virtualenv exists, backend contains only package markers, frontend is the untouched React/Vite starter, migration draft exists. No Python application dependencies are installed yet; importing FastAPI failed with ModuleNotFoundError. Node v26.12.0 / npm 11.20.0 available. requirements.lock exists; frontend lock does not yet exist.
- Supabase remains explicitly deferred. No live persistence, migrations or readiness will be claimed. No credentials were read or invented.
- File ownership: PROJECT.md, config/, backend/, scripts/, docs/, README.md and frontend/ for setup; existing source workbook/PDF/ZIP/reference fixtures preserved.
- Progress at resume: **4/36 Completed (11.1%)**, **2 In Progress**, **29 Pending**, **1 Blocked**; application **0/32**. Older checkpoints below are historical and will be reconciled after verification.
- Next: install locked dependencies, inspect Readme/Rules and all workbook headers/enums, record exact mapping, add startup/validation commands, run acceptance checks.

### Development checkpoint - 2026-11-28 11:54 IST

- Python lock installed successfully after sandbox DNS failure and approved network retry (36 packages). npm also hit ENOTFOUND; stopped the retrying process and requested the scoped installation retry. Python 3.12.14, Node 26.12.0, npm 11.20.0.
- Workbook Readme and Rules R1-R6 read directly. Measured 60 components / 107 dependencies / 600 telemetry / 36 changes / 6 rules; SHA-256 `d1a3f28acefc0f6ed7514d982adc0a7857c43cb5e62e8bbdc9a556a3441bc365`. Six domains. Source is unchanged.
- Decisions: provider-to-consumer; root High is included in public-rule outputs; contract filter on first hop only. Ambiguities to expose: Schema incompatible -> Data, and ordering of Uncertain versus Degraded. Use High > Degraded > Uncertain for local preview, explicitly unverified; do not enable official benchmark/saved simulations on this assumption. Telemetry has no contract field and must not add benchmark edges or upgrade dependency evidence.
- Next checkpoint expands within the approved design to SPEC-01, GRAPH-01, GRAPH-02 and POL-01 implementation. All are **In Progress** under the same owner before code changes. DATA-01/DATA-02 parser work can be prepared but remain **In Progress** until database import acceptance is possible. SET-02 is **Blocked** on user-supplied Supabase configuration; no connection attempt.
- Planned files: backend/schemas.py, settings.py, ingest.py, engine/graph.py, engine/policy.py, tests/, scripts/validate_workbook.py, config/workbook_mapping.json, fixtures/public_rule_cases.json, docs/evaluation.md, README.md; local frontend startup view. Keep simulation persistence deferred; no substitute database.
- Register status/counts will be synchronized in this checkpoint: 4 Completed, 8 In Progress, 23 Pending, 1 Blocked (36 total).

### Implementation checkpoint - canonical input and graph core

- Added backend/schemas.py (typed source/component/edge/change/preview contracts, explicit missing-scope normalization), backend/ingest.py (read-only validation with exact rows, formula rejection, UTC-offset-aware IST observations, duplicate/dangling checks), backend/engine/graph.py (frozen keyed MultiDiGraph, structural BFS, cycle groups) and backend/engine/policy.py (finite-state public-rule preview with root inclusion, first-hop scope and separate shortest/risk witnesses).
- Policy remains unverified and is separated from future saved benchmark API. Telemetry never changes the 107 declared benchmark edges. No persistence layer or migration was executed.
- Verification pending: generate exact reviewed mapping, add meaningful input/graph/rule/startup tests, then run against source workbook. Work is In Progress and earns no completion credit yet.

### Implementation checkpoint - mapping and local startup

- Added exact config/workbook_mapping.json, separate config/exploratory_policy.json, two manually traced public fixtures (CH001 and CH003), repeatable scripts/validate_workbook.py, server-only settings and FastAPI liveness/readiness/setup routes. First source validation command completed successfully and wrote work/validation/workbook_audit.json; detailed checks follow.
- frontend/package-lock.json now exists; npm installed 28 packages successfully after approved network access. Both install failures/recoveries are resolved.
- FastAPI readiness deliberately remains 503, even if a URI is entered, until persistence/dataset checks are implemented and verified. Setup only reports workbook audit metadata; no saved simulation API exists.
- Public preview is CLI-only and always labeled unverified/not persisted. Baseline exploratory reference remains separate; POL-02 is still Pending.

### Frontend setup checkpoint

- Preparing local data-foundation view under SET-01: actual audit metadata, loading/retry/error states and pending Supabase status. This is not UI-01's simulation form/table.
- Applying Sites local-only workflow; no registration, source upload or publication. Initial frontend patch was rejected because the patch tool forbids delete/add on one path in a single patch; no files changed. Retry with separate replacement operations, then build/browser checks.

### Verification preparation checkpoint

- Frontend replacements and local proxy/title/favicon are now applied successfully. System fonts are used; no external asset/network dependency for rendering.
- Added backend/tests/conftest.py, test_graph_policy.py, test_ingest.py and test_startup.py. Coverage includes R4 precedence, weakest/strongest paths, cycle/parallel/direction/scope behavior, stable witnesses, source formulas/duplicates/invalid fields/rule drift, and honest readiness/secret redaction. Source mutation tests write disposable XML fixtures only.
- Measured audit: 819 source records; 600 resolved observations covering 105 component pairs; two declared pairs without observations; no observed-only pairs; two cycle groups (S032/S037 and S042/S047). Counts match Readme; no source warnings. The 18 illustrative reference tests pass unchanged. Application suite and frontend build results next.

### Test checkpoint

- Application suite: **46 passed in 0.96s**. One upstream Starlette warning deprecates HTTPX in its TestClient in favor of httpx2; current tests work with the pinned lock. No dependency churn solely to silence it.
- Frontend: `npm run build` passed (TypeScript + Vite 8.4.0). Development server starts on http://127.0.0.1:5173/.
- Backend startup completes, but sandbox denied binding port 8000. Requested the scoped local-server retry; this is an environment restriction, not an application startup failure. Browser acceptance remains pending.
- Review follow-up before acceptance: guard Readme timezone semantics against drift, handle optional metadata deterministically, and add adversarial tests for those cases. Documentation/recovery reconciliation follows verification.

### Acceptance evidence checkpoint - 2026-11-28 12:08 IST

- Added Readme timezone drift guard and optional-metadata audit handling. Updated suite: **48 passed in 0.92s**, one upstream warning. Evidence: work/validation/pytest.xml. Source workbook audit and 18 reference checks remain valid.
- Live API server started successfully after scoped permission. Safari desktop showed actual source counts/rules and a successful Refresh status interaction. Safari 390×844 responsive preview showed a fitting top section/banner/two-column metrics. A subsequent mobile scroll call failed with noWindowsAvailable; no lower-mobile/full accessibility claim.
- Added README.md, docs/evaluation.md and scripts/check_project.py. Pinned version selectors to the tested Python 3.12.14 / Node 26.12.0. Current docs describe actual startup and no database readiness, preserve unresolved rule assumptions, and distinguish previews from saved analyses.
- Reconcile status now: MAP-01 and SET-01 meet acceptance; GRAPH-01/GRAPH-02 meet graph acceptance. SPEC-01 remains partial (final persisted/exploratory response contract needed). POL-01 remains partial/unverified. DATA-01/DATA-02 parsing is tested but database import acceptance is outstanding. Next: synchronize register/totals/handover, run documentation check, verify read-only HTTP and cleanly stop owned preview processes.

## Active setup checkpoint - 2026-11-28 11:39 IST

User authorized resolving Desktop readiness issues and adding the supplied workbook. Supabase configuration is explicitly deferred until the user provides it. Target root is `/Users/ankit/Desktop/24`; older state below is being reconciled and is historical until this checkpoint closes.

- SET-01: In Progress - Git, Python 3.12 virtualenv, React/Vite scaffold, restored references and runnable setup checks.
- MAP-01: In Progress - public workbook is present. Read sheet names dynamically; the initial exact `README` lookup failed because the sheet uses different casing. No source data was changed.
- Documentation correction in progress: keep PROJECT.md only; supersede PROJECT_STATE.md instructions and old root paths.
- Actual workbook Rules R1-R6 already expose important differences: root High; labels High/Degraded/Uncertain; contract type filter on first hop only. Do not apply illustrative rules as official rules.
- Next: finish exact README/rule inspection, record mappings and validate all source rows; restore assets and install dependencies.


### Supabase configuration supplied

User supplied Session pooler admin access. SET-02 In Progress, owner Codex. Store only in ignored .env; check encrypted read-only connection before any migration. Password rotation advised because it appeared in chat. No secret values recorded here. Next: validate admin TLS, then prepare restricted-role setup. Totals: 8 Completed / 5 In Progress / 23 Pending / 0 Blocked.

### Database checkpoint (current turn)

User-supplied admin Session pooler URI connected over client TLS. `scripts/bootstrap_supabase.py` applied `supabase/migrations/001_initial.sql`, created `impactlens_api` with a generated password in ignored `.env`, and verified runtime schema/table grants. Admin password was exposed in chat; rotate it after setup and update IMPORT_DATABASE_URL, then recheck. No password stored in tracked files or logs. Workbook import and readiness remain pending.
