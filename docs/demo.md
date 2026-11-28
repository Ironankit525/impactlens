# Local demo runbook

## Start

1. Confirm ignored `.env` has valid `DATABASE_URL`, `DEFAULT_DATASET_ID` and `DEFAULT_RULE_SET_ID`. Do not display credentials in the demo.
2. Run `npm --prefix frontend run build`.
3. Run `.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.
4. Open http://127.0.0.1:8000/ and confirm “Supabase snapshot ready,” 60 components, 107 dependencies and 36 practice changes. Keep a saved run URL ready in case the live network stalls.

## Two-minute walkthrough

1. Choose **CH001** (billing-queue unavailable), then **Run impact analysis**. The provider-to-consumer witness is `L060`: billing-queue → billing-worker, a Soft/Event/Confirmed dependency from `Dependencies!61`. Expect the root High and billing-worker Degraded; downstream count is one.
2. Select billing-worker in the result table. Show its risk witness, source row, Strong evidence label and recommended contract/integration check. Explain that the label is simulated exposure, not an outage forecast.
3. Toggle **Show full graph**, then **Focus on impact**. Set risk filter to Degraded; visible rows become one while the total remains two. Open **Export exploratory CSV** and point out pinned IDs and `rule_status=unverified`.
4. Reload the saved run URL to show immutable replay. At the bottom, show the evidence-gap comparison: zero observed undeclared pairs, two declared pairs not seen in this synthetic sample. Explain that “not seen” does not mean nonexistent.
5. If asked about contract filtering, choose **CH003** (identity-api Event incompatible). The first hop admits Event edge `L007` and excludes API/Data edges. Later hops are not constrained by the original Event scope.

## Judge questions

- **Why this differs from outage prediction:** it simulates possible technical exposure before a change, with inspectable paths and source evidence. It does not estimate failure probability.
- **Why no code sandbox:** PS-04 supplies component/dependency/change data. A code diff parser could later suggest a component and contract, but the impact engine needs a reviewed change event; it should not execute arbitrary code.
- **How incomplete maps are handled:** unknown/inferred declared edges keep uncertainty visible; telemetry gaps are review candidates. Missing contract scope blocks the public-rule preview instead of inventing a contract.
- **Why benchmark mode is disabled:** public R5 and Schema/Data wording leave two interpretations unresolved; the UI and export label results exploratory rather than claim an official score.

The exposed admin database password must be rotated in Supabase and updated in ignored `.env` before sharing credentials. Do not paste a replacement into chat or a repository file.
