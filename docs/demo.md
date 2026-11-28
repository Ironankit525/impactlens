# Eight-minute local presentation runbook

## Start

1. Confirm ignored `.env` has valid `DATABASE_URL`, `DEFAULT_DATASET_ID` and `DEFAULT_RULE_SET_ID`. Do not display credentials in the demo.
2. Run `npm --prefix frontend run build`.
3. Run `.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.
4. Open http://127.0.0.1:8000/ for the landing page and choose **Open workspace** (or open `/workspace.html`). Confirm “Dataset ready · Simulation mode,” 60 components, 107 dependencies and 36 practice changes. The verified local session is on port 8014. Its saved CH001 link is [billing-queue demo](http://127.0.0.1:8014/workspace.html#run=948da892-4029-5343-8202-2b1fdfe52eec). A saved link still requires Supabase connectivity. Older `/#run=...` links redirect automatically.

## Timed presentation

### 0:00-1:00 — problem and boundary (Member C)

Explain that teams often change a component without seeing indirect consumers. ImpactLens simulates technical exposure before a proposed change and shows why each component is included. It does not predict a production outage.

### 1:00-2:00 — architecture (Member A)

Show the provider-to-consumer flow: public workbook → validated immutable Supabase snapshot → FastAPI → bounded NetworkX MultiDiGraph analysis → saved result → React graph/table/explanation. Mention the restricted runtime role and pinned dataset/rule IDs.

### 2:00-5:00 — live demo (Member C)

1. Choose **CH001** (billing-queue unavailable), then **Run impact analysis**. The provider-to-consumer witness is `L060`: billing-queue → billing-worker, a Soft/Event/Confirmed dependency from `Dependencies!61`. Expect the root High and billing-worker Degraded; downstream count is one.
2. Select billing-worker in the result table. Show its risk witness, source row, Strong evidence label and recommended contract/integration check. Explain that the label is simulated exposure, not an outage forecast.
3. Toggle **Show full graph**, then **Focus on impact**. Set risk filter to Degraded; visible rows become one while the total remains two. Open **Export exploratory CSV** and point out pinned IDs and `rule_status=unverified`.
4. Reload the saved run URL to show immutable replay. At the bottom, show the evidence-gap comparison: zero observed undeclared pairs, two declared pairs not seen in this synthetic sample. Explain that “not seen” does not mean nonexistent.
5. Choose **CH003** (identity-api Event incompatible). The first hop admits Event edge `L007` and excludes API/Data edges. Later hops are not constrained by the original Event scope.

### 5:00-6:00 — unseen-style reasoning (Member B)

Use a manual unavailable change on a component not shown in the first demo. Explain that traversal is data-driven, bounded by finite policy states and cycle-safe. Show one indirect result and distinguish its shortest admitted path from its strongest risk witness when they differ.

### 6:00-8:00 — evidence, differentiation and questions (Members B/A)

Show source rows, ordinal evidence and an uncertain alternative if available. Explain that telemetry gaps are review candidates and do not silently create benchmark topology. State the project-final ideal policy: Degraded remains the supported consequence when a separate Uncertain path exists, uncertainty stays visible, and Schema incompatible maps to Data only on the first hop. Benchmark mode remains disabled because official expected outputs are unavailable.

## Judge questions

- **Why this differs from outage prediction:** it simulates possible technical exposure before a change, with inspectable paths and source evidence. It does not estimate failure probability.
- **Why no code sandbox:** PS-04 supplies component/dependency/change data. A code diff parser could later suggest a component and contract, but the impact engine needs a reviewed change event; it should not execute arbitrary code.
- **How incomplete maps are handled:** unknown/inferred declared edges keep uncertainty visible; telemetry gaps are review candidates. Missing contract scope blocks the public-rule preview instead of inventing a contract.
- **Why benchmark mode is disabled:** the project owner finalized the ideal R5 and Schema/Data interpretations, but no organizer answer key or expected-output validation is available. The UI and export therefore remain exploratory rather than claim an official score.

The exposed admin database password must be rotated in Supabase and updated in ignored `.env` before sharing credentials. Do not paste a replacement into chat or a repository file.
