# Evaluation evidence and interpretation register

This file records reproducible technical evidence. Current task status and next actions live only in [PROJECT.md](../PROJECT.md).

## Graph click behavior, 29 November 2026

Graph node selection is now distinct from changing the proposal in the form. The saved result stays visible and exposed nodes update its explanation. Root highlighting updates in the existing Cytoscape instance without recalculating the layout. Build and lint passed. A scripted Safari click on the saved CH001 root updated the explanation while the saved result remained in the accessibility tree. Safari canvas rendering was blank during this check, so a pixel-level viewport assertion was unavailable.

## Organizer criteria audit, 29 November 2026

**Decision: go for the local PS-04 demonstration.** The short problem statement (page 2) and challenge book (pages 12–14) require technical exposure analysis before implementation, including incomplete information, architecture changes, indirect consumers and uncertainty. Page 2 of the book permits local execution. Pages 15–16 add judging and submission obligations.

| Page 14 capability | Evidence in the accepted build |
|---|---|
| Topology | The released workbook validates. The directed multigraph preserves 60 components and 107 typed provider-to-consumer edges. |
| Change evaluation | Manual and practice intake handle unavailable services and incompatible API, Data, Event and Auth contracts. CH009 returns 1 direct and 19 indirect consumers. |
| Risk classification | R4 combines coupling and evidence. The project-final R2 uses Schema → Data on the first hop. R5 chooses High > Degraded > Uncertain and retains an uncertain alternative. No official interpretation or score is claimed. |
| Explainability | The CH001 worker result links the Soft/Event/Confirmed relationship L060 to Dependencies!61. CH009 exposes competing witnesses to commerce-gateway. Counts distinguish the root from downstream exposure. |
| Engineering action | The supported worker path calls for a contract and downstream integration test. Uncertain-only results call for verifying the relationship and adding a targeted test. Recommendations are rule-based and can repeat. |

The snapshot-isolation test passed on old and new versions. The workspace compares sampled telemetry with declarations and identifies two declared pairs absent from the sample. Automatic creation of inferred topology from telemetry and a ranked mitigation list are advanced extensions on page 14. The live workspace provides gap review and per-result recommendations.

**Verification during this audit.** Application suite 63/63, reference suite 18/18, Ruff, frontend lint/build, workbook audit, live Supabase smoke and snapshot-isolation checks passed. The loopback demo on port 8014 served the landing page, workspace and ready API. Live retrieval succeeded for CH001 and CH009. Independently scanning workbook rows to a fixed point agreed with the simulator on affected IDs, labels, minimum depths and uncertainty flags for all 300 supported root/change configurations (60 roots × five proposals). Both calculations used the team's finalized R2/R5 interpretation. This is a public-model consistency check. A new S004/Auth-incompatible combination outside the 36 practice inputs passed through the live API and CSV export with 25 component/risk pairs, including 3 direct and 21 indirect consumers. Saved run: 52069ae5-23cd-5527-bf17-bb283e200e43. Prior Chrome testing covered interactive graph, filter and evidence rendering at three widths. This audit reran the HTTP flow and build.

**Scoring.** Page 14 allocates the ten live marks to affected IDs (3), direct/indirect reasoning (2), risk/uncertainty (2), unseen inputs/cycles (2), and mitigation/evidence (1). Page 15 includes these ten marks within the 70-mark final, alongside functional completeness, engineering quality, innovation, industry applicability, reliability/security, user experience and technical defence. The other 30 marks come from the two checkpoints, including individual contribution. The private 12-case key belongs to the jury. Manual input and CSV export allow the judges to score pairs without exposing the key or enabling an in-app official scoring mode. The project cannot award itself checkpoint, benchmark or jury marks.

**Submission status.** Setup, architecture, cases, metrics, limitations and tool/reuse disclosure are available. The local checkout contains release-critical uncommitted changes, including untracked frontend/workspace.html and frontend/src/ImpactGraph.tsx. A checkout of the last commit does not reproduce the demonstrated revision. Commit the intended release files and verify a clean checkout before handing over. The team must confirm event-window history eligibility, add actual contributor names, perform its timed rehearsal, rotate the previously exposed admin password and complete the organizer handoff. This audit did not stage, commit, publish or submit the team's work.

## Local technical release, 29 November 2026

| Check | Result |
|---|---|
| Final R2 and R5 | Schema-incompatible changes use Data on the first hop. High ranks above Degraded and Degraded above Uncertain. A separate uncertain path retains its flag, edges and source evidence. |
| Workbook and persistence | Published mapping ps04-public-v2. Re-import was idempotent, isolation passed and a v1 saved run still loaded with its original dataset ID. All 36 practice changes produced identical impact rows and counts through the saved API and workbook engine. This checks integration. Official expected outputs are unavailable. |
| Automated checks | 63 application tests and 18 reference checks passed, plus workbook audit, Ruff, frontend lint and production build. Live Supabase checks covered readiness, replay, key conflicts, retrieval, CSV export and rejection of benchmark mode. |
| Browser | Chrome Guest ran CH001 at viewport widths 1200, 400 and 320. Both graph views painted at every width and the document fit without horizontal overflow. Selecting billing-worker and filtering to Degraded left one visible row with Dependencies!61. A 320px capture showed both labeled nodes and the directed edge. |
| Browser limit | Safari showed valid graph geometry but reported its document hidden during blank canvas captures. The observed runs do not establish foreground Safari rendering. |
| Latency | Ten saved replays through the in-process API and live database measured 420.31 ms p50 and 603.90 ms p95. Pure engine p50/p95 over 100 runs measured 0.04/0.05 ms. |
| Presentation | Current demo is on port 8014. Chrome passed the presentation flow. Team names, password rotation, the timed rehearsal and the event submission remain with the team. |

The earlier checkpoints below describe previous versions.

## Workspace styling restoration — 29 November 2026

The previous revert retained old green base CSS but omitted styles required by the newer header/hero markup. Replaced the obsolete workspace styles in App.css and updated index.css to the accepted orange/charcoal/pale-blue identity. Added actual navigation spacing/active state, keyboard-only skip-link display, structured hero, readable inputs, metrics, result/evidence styling and narrow layouts. Retained ImpactGraph.tsx and the graph CSS unchanged. No API, engine or policy changes.

Production build and lint pass. Chrome desktop header/hero/metrics render correctly. Safari desktop lower styling and 320px header/hero/status/form/graph controls were inspected. QA caught native Safari selects ignoring intended heights and a mobile badge squeezing notice content; both corrected and rebuilt. Current 320px screenshots show the corrected notice and full-height form inputs fitting inside the viewport.

Final visual acceptance is incomplete: Safari captures show a blank Cytoscape canvas although graph counts/zoom and full/focus controls respond; this pass cannot distinguish a rendering defect from capture behavior. Native Chrome actions/scrolling became unreliable/noWindowsAvailable. After several dist rebuilds, its existing tab reported a 404 for an old hashed stylesheet, requiring fresh navigation before further diagnosis. Safari switched between workspace windows during recovery. No complete cross-browser canvas or lower-mobile-results pass is claimed; UI-01 stays In Progress. The previous graph-specific Chrome checks below are historical. Backend regression was not rerun for these stylesheet-only changes.

## Responsive dependency graph — 28 November 2026

Extracted `frontend/src/ImpactGraph.tsx`: component-name/ID/risk cards, directional focused layout, bounded automatic fit at 100%, full graph overview, zoom/Fit/larger-view controls, wrapped legend and ResizeObserver refit/cleanup. Callback updates no longer destroy the graph on unrelated form renders. Full view remains 60/107; focused saved CH001 remains 2 nodes/1 edge. Existing kind/origin/witness semantics and root selection behavior are preserved. Removed stale App.css merge markers and retained its pre-redesign side, as required by the prior revert request. Landing and backend unchanged.

Production build/lint/diff checks pass. Initial TypeScript mismatch for breadthfirst `roots` was fixed to use an ID array. Chrome Guest verified saved CH001 labels/evidence, zoom 100→125→Fit 100, full graph 60/107 at overview zoom, return to focused graph, larger/compact views, and ResizeObserver refitting. Device toolbar screenshots at 400px and 320px show wrapped toolbar/legend, readable cards and contained touch controls. No full-site mobile acceptance is implied. Closed the owned Guest window after QA; reused the existing backend server. The older ~500KB chunk warning remains nonfatal.

## Final local-release acceptance — 28 November 2026

### User-authorized landing/workspace refresh — 28 November 2026

Superseded visually by the subsequent Swiss/technical revision: shared design-system.css provides Inter sentence-case headlines, JetBrains Mono metadata, #FAFAFA/#FFFFFF surfaces, #E4E4E7 borders and #09090B ink. #FF5500 is restricted to primary CTA controls and tiny active dots. One 01–04 workflow integrates request, structural dependency, rule and test previews; duplicate diagrams, pastel icon cards and decorative media/scripts are removed. Capability rows use specific engineering questions and a grounded CH001 trace. Workspace graph/risk/source controls use grayscale, explicit labels and line patterns. Header height is 64px with a hairline border, backdrop blur and anchor offsets.

Current revision verification: production TypeScript/Vite build, frontend lint, diff and structural/palette assertions passed. Desktop Safari verified the single workflow/anchors, saved CH001 retrieval, unchanged result/evidence and row-to-explanation selection. Landing mobile appearance was inspected. Workspace phone-preview verification remains incomplete: Safari's selected 390–393px preset rendered a wider effective page. Conventional max-width CSS and a temporary unminified-stylesheet experiment did not establish the cause; the unminified experiment was reverted. No complete mobile-workspace pass is claimed. Native window/capture errors and active-window changes also interrupted checks. Inspector/responsive mode were closed afterward. Existing ~678KB JS bundle warning remains. The engine and database were unchanged, so the earlier backend regression evidence is historical, not a newly rerun suite.

The supplied root `landing_page.html` is now the production home page through Vite's HTML transform; `frontend/workspace.html` is the live React entry. Both build into the single FastAPI static directory. Main landing actions open the live workspace; legacy root saved-run hashes redirect to the workspace with their ID preserved. The visual system uses the supplied orange/charcoal/pale-blue palette, Anton headings, Inter body copy, monospace labels, responsive panels, and matching graph colors/favicon. Removed forced page zoom and disabled hero/nav entrance animations after Safari showed invisible copy. Corrected landing claims to match actual evidence, recommendation, filter and benchmark behavior. The retail example remains explicitly illustrative.

Verification: TypeScript/Vite production build, frontend lint, 63 backend tests and diff checks passed. HTTP home/workspace/readiness returned 200. Safari desktop verified landing → workspace, the 60/107/36 counts, CH001 submit, High root plus Degraded billing-worker, L060/Dependencies!61/Strong evidence/action and saved-run reload. Safari responsive 390×844 verified landing/workspace headers, wrapped hero/actions and two-column metrics visually; the full result remained accessible in the responsive tree. A transient `noWindowsAvailable` screenshot failure recovered by rebinding Safari; lower responsive scrolling could not be fully visually verified. Existing pinned saved results retain historical warning text. No policy, migration or schema change occurred.

An isolated copy under `/private/tmp` excluded `.env`, Git metadata, virtualenv, node modules, build output and work artifacts. With project-local package caches, Python 3.12.12 and npm installed the locked dependencies; 63 application tests, Ruff, the Vite production build and `scripts/check_project.py` passed. The one-process build served the UI and liveness on loopback. Because no credentials were copied, readiness correctly failed closed with `database=not_configured`. The temporary process was stopped. A direct script invocation failure was traced to Python module search paths; the verified command is `python -m scripts.validate_workbook` and is now used in the runbook.

The configured checkout then passed the live Supabase smoke: readiness, 60/107/36 data counts, evidence gaps, idempotent saved/retrieved run, exploratory CSV and benchmark 409. The source audit and 18 reference checks passed. No credential was printed.

In an isolated Chrome Guest window, saved CH003 restored the Incompatible/Event form and its two-row result. The accessibility tree exposed the result caption and component toggle buttons. Starting on identity-api, Tab followed by Return selected identity-worker and updated the live explanation. Reloading an unknown run UUID displayed the retryable “requested snapshot or saved run was not found” error state. The Guest window and temporary server were closed. This completes TEST-03 for the supported local demo; Safari's system preference-dependent Tab behavior remains an environment note rather than an application blocker.

API analysis now rejects graphs over the configured 5,000-node or 20,000-edge limits before traversal. Description length remains capped at 2,000 characters by the typed input model. The release is intentionally loopback-only: there is no hosted authentication layer, so external deployment is not accepted or authorized.

## Engine edge-case acceptance — 28 November 2026, 16:30 IST

TEST-01 combines the public-rule preview checks in `backend/tests/test_graph_policy.py` with the separate illustrative engine checks in `backend/tests/test_exploratory_analysis.py`. Directed provider-to-consumer traversal, parallel edge preservation, incompatible first-hop contract filtering, cycles and self-loops, excluded structural shortcuts, longer stronger paths, unknown coupling, deterministic shuffled input and all 36 public practice changes were checked. Two added illustrative cases verify that an API-incompatible change excludes a parallel Data edge and never propagates in reverse, and that a diamond preserves HIGH possible versus MEDIUM known consequence with its distinct witnesses. Focused engine suite: 35 passed. Full application suite: 62 passed; Ruff clean. These tests establish implementation invariants, not official benchmark accuracy.

## Historical browser integration — 28 November 2026, 16:25 IST

The UI previously loaded the default graph before resolving a saved-run hash, so an older run could be displayed with newer component names. It now fetches the run first, then loads graph, practice changes and evidence gaps using the run's pinned dataset ID; subsequent submissions use the run's pinned rule-set ID. In Safari, opening a saved run from the second snapshot displayed its distinct dataset/rule IDs and the changed name `Snapshot isolation fixture component (S001)`. Selecting that component and submitting a change created a run under the same historical dataset. Reloading the new run restored the historical dataset, component name, result table and explanation. This verifies the browser's source-to-action path for a controlled older snapshot. The illustrative endpoint remains separate and unsaved.

The rebuilt frontend assets were scanned for the configured admin/runtime database URLs, hosts, usernames and passwords; none appeared. Safari's accessibility tree exposed the result table, selected explanation and source rows. A Tab/Return trial from the table moved to the Run ID disclosure, so full keyboard and screen-reader traversal of result rows remains unverified. Safari's keyboard navigation preferences may affect that trial; do not claim TEST-03 complete from it.

A second Safari check opened saved CH003 run `3ed21b7b-3ee2-5e91-83fc-bfa94331d780` in the built one-process app. Reload restored `identity-api (S002)`, Incompatible contract, Event, the original description and the saved two-row result. Editing the description removed the stale results and `#run=` URL, so the form no longer appears to describe a different analysis. The temporary browser tab and server were closed after verification; the user's original tab was left open.

## Separate illustrative engine — 28 November 2026, 16:09 IST

`backend/engine/analyse.py` implements a pure bounded-state exploratory policy, separate from the public R1–R6 preview. It reports `possible_risk`, `known_risk`, semantic uncertainty, ordinal evidence and deterministic paths. Unit checks cover a mixed known/unknown diamond, missing first-hop scope (including blank and legacy `*`), excluded structural shortcuts, longer stronger paths, evidence/consequence separation, cycles and shuffled input. The typed, unsaved `POST /api/v1/illustrative-preview` endpoint was checked against the live published dataset: it returned a pinned, unverified `illustrative-v1` result within the state bound; the simulation-run count was unchanged; benchmark mode still returned 409. This is an engineering aid, not a benchmark score.

Evidence derivation is deliberately conservative: Confirmed/Observed/Inferred/missing labels map to ordinal tiers, absent source rows reduce support to UNKNOWN, and telemetry-only evidence cannot exceed MEDIUM. The weakest edge sets a path's evidence tier without changing its consequence. Explanations cite edge and source IDs. Freshness remains `unknown_no_as_of` because the synthetic workbook provides no authoritative as-of date. Conflict status remains `not_assessed` because neither a second independent contract source nor conflict semantics are supplied. A live API check returned these explicit statuses for 22 downstream impacts. Grounded illustrative explanations distinguish shortest/possible/known/uncertain witnesses and cite internal ILL-01..05 rules; live S006 returned 22 explained impacts and 16 deduplicated actions. At this checkpoint 60 application tests passed, with Ruff clean.

## Mixed-path uncertainty witness — 28 November 2026, 15:27 IST

Public preview engine `public-preview-0.6` now writes result schema 4 with optional `uncertain_edge_path` and `uncertain_source_ids`. This records an admitted uncertain path separately from the strongest risk witness. It implements the user-final ideal R5 display policy without claiming organizer approval. When both paths exist, the supported Degraded label remains visible and `uncertainty_any=true`.

On the public workbook, CH009 reaches S011 through a Degraded witness `L008 → L018` and an uncertain alternative `L008 → L029 → L017`. A live Supabase POST saved this result; GET replay and exploratory CSV retained the alternative path/source IDs. In the browser, selecting commerce-gateway displayed Degraded, the uncertainty flag, both witness paths and uncertain source rows. A previously stored schema-3 run still loaded, with empty optional alternative-witness fields. Full Python suite: 49 passed; Ruff and Vite production build passed. The preview remains unverified, and this does not complete the dedicated exploratory policy or confidence engine.

## Snapshot-version isolation — 28 November 2026, 15:21 IST

`python -m scripts.check_snapshot_isolation` passed against the live Supabase project. The opt-in check made a disposable copy of the supplied workbook with only `Components!B2` renamed, then published it as a second immutable dataset. Both snapshots were queryable with 60 components and 107 dependencies; exactly one component name differed. The original dataset graph and previously saved run remained byte-for-byte equal through API retrieval and replay. A simulation against the variant received different dataset/rule/run IDs. A second execution returned `variant_created=False`, proving the variant import was idempotent. The original workbook was not modified.

This check creates a persistent second dataset and saved run on first execution. It verifies isolation for this one controlled variant, not every possible migration or concurrent importer scenario. The script prints no connection strings or raw source payloads.

## Live integration update — 28 November 2026, 13:57 IST

The private Supabase `impactlens` schema and restricted runtime role were verified over TLS. The public workbook was published with 60 components, 107 dependencies, 819 source rows and 36 practice changes. Reimport returned the same snapshot (`created:false`). An injected FK failure after snapshot insertion rolled back without leaving a dataset row. The runtime can SELECT topology and INSERT simulation runs, but cannot INSERT/UPDATE/DELETE components; `anon` and `authenticated` lack schema USAGE.

The live smoke passed readiness, graph/practice counts, telemetry evidence gaps (105 observed pairs, zero undeclared pairs, two declared pairs not seen in the sample), saved-run idempotency/retrieval and benchmark-mode rejection. The browser accepted CH001 submit, the focused provider-to-consumer graph, full graph toggle, table/explanation, and saved-run URL reload. The TypeScript/Vite build and 49 Python tests pass; Ruff passes. The source audit and older startup verification below remain historical evidence. The old “not verified” section at the end is superseded for Supabase connectivity, import rollback, saved runs and interactive graph.

The final local API also returns 201 on first save, 200 on replay, 409 for a reused key with different input, and an exploratory CSV with pinned IDs and `rule_status=unverified`. Two concurrent requests with one key produced one insert and one replay. A malformed database URL returns 503 without exposing the secret. The built frontend is served by FastAPI on loopback port 8000; browser reload restored the saved run, and risk filtering changed only the visible table count (2 → 1 → 0 → 2), not analysis totals.
The built frontend assets were scanned for the previously pasted admin password, pooler username and host; none appeared. This is a targeted secret scan, not a general security audit.

Latency, 10 saved-run API replays after warm-up on Darwin arm64 / Python 3.12.14, measured by `scripts/benchmark.py` with in-process TestClient and live remote Supabase: before connection pooling p50 **2034.77 ms**, p95 **3322.33 ms**; after a 4-connection backend pool p50 **485.56 ms**, p95 **710.29 ms**. Pure engine traversal across 100 runs after pooling: p50 **0.04 ms**, p95 **0.04 ms**. JSON reports are in ignored `work/validation/latency.json` and `latency_pooled.json`. These are local engineering timings and exclude browser network and official scoring.

Final five-run replay check at 16:40 IST on the same machine: engine p50/p95 **0.04/0.04 ms**; live API replay p50/p95 **467.51/686.66 ms**, maximum **731.30 ms**. The report is in ignored `work/validation/final_latency.json`. Five samples are a release smoke, not a statistical performance claim.

## Source audit — 28 November 2026

Source SHA-256: `d1a3f28acefc0f6ed7514d982adc0a7857c43cb5e62e8bbdc9a556a3441bc365`.

`Readme!A1:B11`, `Rules!A1:B7` and all source rows were inspected. `config/workbook_mapping.json` records exact headers, enums, change types, rule text and source ranges. Source file is unchanged. Formula/error cells are rejected with location; cached formula values are never trusted. Duplicate topology/change/observation/rule IDs and dangling topology/change endpoints are rejected. Unresolved telemetry is retained with a warning.

| Sheet | Measured rows | Declared in Readme |
|---|---:|---:|
| Components | 60 | 60 |
| Dependencies | 107 | 107 |
| Telemetry | 600 | 600 |
| Changes | 36 | 36 |
| Rules | 6 | 6 |

819 non-header source records include the ten Readme rows. Six domains contain ten components each. Dependencies: 67 Hard, 28 Soft, 12 Unknown; evidence: 34 Confirmed, 49 Observed, 24 Inferred. Impact direction is provider to consumer. Parallel edges are preserved by stable edge IDs even though this workbook has one dependency per component pair.

All 600 observations have resolvable component endpoints. They cover 105 distinct pairs, leaving two declared pairs without observations; no observed pair is absent from declared topology. This says nothing about unobserved dependencies being absent. Telemetry has no contract field and neither adds benchmark edges nor upgrades the dependency sheet's evidence. Local IST observation timestamps range from 2026-08-01 12:11 to 2026-10-30 01:57. No dataset as-of or present-day freshness score is invented.

Observation normalization for this workbook uses its explicit `provider_id` and `consumer_id` as canonical IDs, so no caller reversal or alias mapping is needed. The parser rejects duplicate `observation_id` values but retains every unique row. The evidence-gap view groups observations by provider-consumer pair; it does not turn call counts into coupling strength. The comparison uses the entire synthetic sample because no dataset as-of or actionable time window is specified. Unresolved endpoints are retained and counted, not silently discarded.

Strongly connected cycle groups: S032/S037 and S042/S047. The graph uses bounded state traversal rather than enumerating all simple paths.

## Public rules and unresolved interpretations

- R1: impact traverses provider to consumer.
- R2/R3: Unavailable admits every first-hop type; incompatible admits the selected type only on the first hop; later hops admit all contract types.
- R4: Unknown strength or Inferred evidence gives Uncertain. Hard with Confirmed/Observed gives High; Soft with Confirmed/Observed gives Degraded.
- R5: weakest link per path, strongest path across alternatives, root High, cycles terminate.
- R6: simulated exposure is not a guaranteed outage.

| Interpretation | Current preview choice | Validation status |
|---|---|---|
| R5 does not explicitly compare Uncertain with Degraded | User-final ideal display: High > Degraded > Uncertain, with uncertain alternative retained separately | Project decision complete; not an organizer ruling or answer-key validation |
| Changes says Schema incompatible; R2 says Data | User-final ideal map: Schema incompatible selects Data on the first hop only | Project decision complete; not an organizer ruling or answer-key validation |
| Root output/counts | Include root High at depth 0; downstream direct/indirect counts exclude root | Total/risk counts explicitly include root to avoid ambiguity |
| Missing scope | `None`, blank and legacy `*` normalize to null | Public preview refuses unknown contract/evidence; no invented contract |
| Returning to root through a cycle | Root stays High and is not re-expanded | Prevent a cycle from bypassing the first-hop contract filter |

The rule set is **unverified**; official benchmark mode is disabled. Two manual checks and synthetic invariants establish implementation behavior, not an organizer score.

## Two manual traces

**CH001** (`Changes!A2:E2`): S036 Unavailable. Its only outgoing edge is L060 (`Dependencies!A61:F61`), S036 → S033, Event/Soft/Confirmed. R4 makes S033 Degraded. S033 has no outgoing edges. R5 retains S036 High. Expected pairs: S036/High and S033/Degraded.

**CH003** (`Changes!A4:E4`): S002 Event incompatible. L007 (`Dependencies!A8:F8`) exposes S003 through Event/Hard/Observed. L003 Data and L102 API are excluded by R2. S003 has no outgoing edges. Expected pairs: S002/High and S003/High.

These traces are independently written fixtures in `fixtures/public_rule_cases.json`; they are not extracted from an answer workbook. All 36 public changes additionally pass bounded-state and connected-witness invariant checks. No recall/precision score is claimed.

## Verification performed

- Final `python -m pytest -q --junitxml=work/validation/final_pytest.xml`: **63 passed**, 0 failures, 1.05 s. One upstream Starlette TestClient/HTTPX deprecation warning; locked dependencies remain functional.
- `npm --prefix frontend run build`: TypeScript and Vite production build passed.
- `python work/blueprint/design_check.py`: **18 passed** for the separate illustrative reference.
- Safari desktop: actual 60/107/600/36 source counts, pending Supabase status and rules visible; Refresh status reloads data successfully.
- After stopping the owned API process, Refresh status displayed the expected backend-unavailable message and Retry connection button. Both temporary servers were stopped after verification, responsive mode exited and only the task-created preview tab closed.
- Safari responsive preview at **390 × 844**: top layout, wrapped heading, pending-state banner and two-column metrics fit. This is a startup-page visual check, not full mobile or simulation-workflow acceptance. A later mobile scroll inspection returned `noWindowsAvailable`; lower mobile panels were not visually verified.
- Backend liveness and setup HTTP contracts passed through TestClient; readiness returns 503 both without configuration and with an unverified test-only secret marker. No marker appears in response/OpenAPI output. CORS limits origins; it is not authentication.

Recorded environment: Python 3.12.14, Node 26.12.0, npm 11.20.0, FastAPI 0.165.0, NetworkX 3.7, openpyxl 3.1.5, React 19.3.1, TypeScript 7.0.2, Vite 8.4.0. Follow existing locks rather than upgrading during the build.

Still not verified: official benchmark export or accuracy, organizer expected-output validation, hosted access controls, and the three humans' final timed rehearsal. R2/R5 are final project interpretations, not organizer rulings. Ordinal evidence is implemented; freshness remains explicitly unknown because the source has no authoritative as-of date.

Implementation references checked: [NetworkX MultiDiGraph](https://networkx.org/documentation/stable/reference/classes/multidigraph.html), [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/), [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/).
