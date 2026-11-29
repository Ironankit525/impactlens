# ImpactLens solo demo script · 4 minutes 45 seconds

Use this as one presenter. **Click** lines are silent operator instructions. **Say** lines are the words to speak. The timings include ordinary page scrolling. Rehearse once with the actual projector and adjust only the pauses.

## Before the timer starts

1. Start the local build using [README.md](../README.md). Open the landing page on the port that is running. The previously verified local session used `http://127.0.0.1:8014/`. A fresh start in [docs/demo.md](demo.md) uses port `8000`.
2. Open **Workspace** and wait for **Dataset ready · Simulation mode**. Check the three fixed counts, **60 components**, **107 dependencies** and **36 practice changes**. Keep browser zoom at 100%.
3. Keep these saved runs in bookmarks or nearby tabs as a fallback. [CH001 billing queue](http://127.0.0.1:8014/workspace.html#run=948da892-4029-5343-8202-2b1fdfe52eec), [CH003 identity API](http://127.0.0.1:8014/workspace.html#run=05367ea5-1b69-5bfd-86fb-51da263dd52e), [CH009 identity queue](http://127.0.0.1:8014/workspace.html#run=d9ceba95-85e9-55bb-8158-89b4fdc26467). A saved link requires the same Supabase data and a working backend. Replace `8014` with your actual local port.
4. Return to the **plain workspace URL** without `#run=…`. Ensure **Use a practice change** reads **Manual change** and **Downstream exposed** shows a dash. Close other tabs that could cover the demo. Keep the [illustrated guide](../guide.md) open as a backup.

**Presenter rule:** Select an *affected graph node* or a *result table row* to inspect its explanation. Use the **Changed component** field or a new practice change when proposing another change. Graph node clicks now keep the current analysis in view.

## Timed presentation

### 0:00–0:35 · The problem

**Screen:** Landing page, then workspace. If you are already in the workspace, begin there.

**Click:** On the landing page, choose **Open workspace**. Point to **60 Components** and **107 Dependencies**.

**Say:** “An engineer may change one API, queue or schema without knowing every downstream consumer. ImpactLens lets us ask *before deployment* which technical components could be affected, how we reached them and what to test next. We simulate exposure using this 60-component system map.”

### 0:35–1:05 · How the system works

**Screen:** Workspace counters, the change form and graph. Keep the page near the top.

**Click:** Point to **01 / Change** and **02 / Topology**. Do not press Run yet.

**Say:** “We import the public workbook into a versioned Supabase snapshot. Dependencies point from provider to consumer. The browser sends a proposed change to FastAPI. A deterministic graph engine applies the contract and risk rules, saves the result and returns a path and workbook source for each affected component. The 36 practice changes are inputs we can try.”

### 1:05–2:15 · First live case, CH001

**Click:** Under **Use a practice change**, select **CH001 · billing-queue**. Show that **Changed component** becomes **billing-queue (S036)** and **Change type** becomes **Unavailable**. Press **Run impact analysis**.

**Expected:** **Downstream exposed = 1**. The focused graph reads **2 components · 1 link**. The result table has **billing-queue · High · root** and **billing-worker · Degraded · direct · 1 hop**.

**Say while it loads:** “Suppose we plan to take the billing queue offline. Unavailable means every first-hop contract can be exposed. The root is High by the supplied rule. Here one worker depends on the queue, so we have one downstream component to validate.”

**Click:** Scroll to **03 / Results** and click **billing-worker** in the table. Point to **04 / Why**, especially **L060**, **Dependencies!61**, **Strong** and **Recommended check**.

**Say:** “This is the reason, not just a colored node. Relationship L060 runs from billing-queue to billing-worker. It is a Soft Event dependency, so the worker gets Degraded exposure. The source marks the relationship Confirmed, giving Strong evidence. The suggested action is a contract and downstream integration test before release.”

### 2:15–3:05 · Contract-specific case, CH003

**Click:** Return to **01 / Change**. Under **Use a practice change**, choose **CH003 · identity-api**. Confirm **Change type = Incompatible contract** and **Contract = Event**. Press **Run impact analysis**.

**Expected:** **Downstream exposed = 1**. The result contains **identity-api · High · root** and **identity-worker · High · direct**. The worker’s evidence is **Medium**. Its witness is **L007** from **Dependencies!8**.

**Say:** “Now the service is still present, but its Event contract changes incompatibly. Only matching Event dependencies qualify on the first hop. The Data and API relationships leaving identity-api are excluded for this proposal. Identity-worker is reached through L007. That relationship is Hard and Observed, so its exposure is High with Medium evidence.”

### 3:05–4:15 · Indirect effects and uncertainty, CH009

**Click:** Under **Use a practice change**, select **CH009 · identity-queue**. Confirm **Incompatible contract / Event** and press **Run impact analysis**. Scroll to **03 / Results** and click **commerce-gateway** in its table row. The default filter should be **All**. If it was changed, set **Show risk → All**.

**Expected:** **Downstream exposed = 20**, comprising **1 direct + 19 indirect**. The table contains **21 total including the root**. The **commerce-gateway** row says **indirect · 2 hops**, **Degraded**, with **Possible** under Evidence gap. In **04 / Why**, the supported witness is **L008 → L018** and the uncertain alternative is **L008 → L029 → L017**.

**Say while selecting the row:** “A single Event change can travel beyond the first consumer. CH009 reaches 20 downstream components, 19 indirectly. Commerce-gateway has a supported two-hop path with Degraded exposure. Another path reaches it through an Inferred relationship, so we also show an Uncertain alternative and its source rows. The component is counted once, and the uncertainty stays visible for the engineer to investigate.”

**Click:** Point to **Recommended check**, then briefly to the **05 / Evidence gaps** panel below if it is already visible. Avoid opening the full 60-node graph during this timed version.

**Say:** “The recommended check tells us where to spend test effort. The bottom panel also identifies two declared relationships absent from the sample telemetry. Those are review candidates. A missing observation does not remove the declared edge.”

### 4:15–4:45 · Close

**Screen:** Keep the CH009 result and its explanation visible.

**Say:** “This gives a developer a reproducible path from a proposed change to a focused test plan. The result can be reopened using its saved URL or exported as a CSV. Our rule choices are disclosed in **About these results**. The organizers’ private expected outputs are unavailable to participants, so this demo presents an exploratory simulation, not an official benchmark score or a prediction of an outage.”

Stop here. The full flow should finish by **4:45**, leaving about **15 seconds** for a slow scroll or network response.

## If a step takes longer than expected

- **Slow database response:** Continue the spoken explanation while the spinner says **Analysing…**. If it does not finish, open the saved link for that case and identify it as a saved replay.
- **Graph is blank in a browser capture:** Read the **Results** and **Why** panels. They show the same affected components, witness edge IDs and source rows. The previously verified Chrome build rendered the focused graph.
- **Time reaches 3:40 before CH009:** Skip CH009 and close after CH003. You have already shown a proposed change, contract filtering, a saved result and source-backed explanation.
- **A judge asks about unseen changes:** Explain that the form accepts a manual component, unavailable or incompatible change, and a contract. The team tested combinations outside the 36 practice changes. You can run one after the timed script.
- **A judge asks about R2/R5:** “Schema incompatible maps to the Data contract on the first hop. For competing paths, the displayed supported ordering is High, Degraded, Uncertain. We retain a separate uncertain witness.” These are the team’s documented interpretations.
