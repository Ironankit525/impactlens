# ImpactLens · Operator and presenter guide

**Before changing a component, which other components should we test, and why?** ImpactLens answers that question using a published system map. A developer describes a proposed change. The simulator follows the dependencies that the change can affect, labels each reachable component, and shows the relationships and workbook rows behind its conclusion. The developer leaves with a test to run before release.

**Start here for a demo.** Open the [local workspace](http://127.0.0.1:8014/workspace.html), choose **CH001 · billing-queue**, then **Run impact analysis**. You should see **one downstream component**. Select **billing-worker** in the results. Its event dependency is **Soft**, so its exposure is **Degraded**. The workbook marks that dependency **Confirmed**, so its evidence is **Strong**. This single example explains most of the product.

| If you need to… | Go to |
|---|---|
| Understand what the team built | [System and data](#system-and-data) |
| Start the app on the presentation laptop | [Start the demo](#start-the-demo) |
| Learn every workspace control and output | [Read the workspace](#read-the-workspace) |
| Explain how the algorithm decides | [The six rules](#the-six-rules) |
| Demonstrate first-hop filtering and competing paths | [Three cases to rehearse](#three-cases-to-rehearse) |
| Know what to click and say, minute by minute | [Eight-minute presentation](#eight-minute-presentation) |
| Answer judges or recover from a problem | [Questions and recovery](#questions-and-recovery) |

## System and data

A **component** is one named part of the modeled system, such as a queue, API, worker or data adapter. A **dependency** says that one component relies on another. In the billing example the worker consumes events from the queue. To answer “what could this queue change affect?”, start at the **provider** (queue) and follow the arrow to the **consumer** (worker). One arrow is one **hop**.

The project is a sandbox for **what-if changes to a dependency model**. Inputs are a component, a change type and sometimes a contract. The optional description records the developer’s intent. The system does not execute a patch, discover every import in a repository, monitor production or send a developer notification. Developers inspect results in the workspace or export them.

![Architecture diagram showing workbook publication, the saved simulation and the browser explanation](docs/guide-images/architecture.svg)

| Part | What it contributes | Where the team implemented it |
|---|---|---|
| Public PS-04 workbook | **60** components, **107** declared dependencies, **600** synthetic telemetry observations, **36** practice changes and **6** rules. Readme describes the dataset. A source such as `Dependencies!61` means row 61 on the Dependencies sheet. | [Workbook mapping](config/workbook_mapping.json) |
| Import and publication | Python and openpyxl validate sheets, identifiers and reviewed rules. The publisher stores the workbook and its mapping as a versioned snapshot in one transaction. A later mapping or architecture can receive a new version. | [Importer](backend/ingest.py) · [Publisher](backend/publish.py) |
| Supabase Postgres | Eight tables hold dataset versions, components, source records, dependencies, edge evidence, rule sets, practice changes and simulation runs. Admin credentials are for publication. The restricted runtime role reads the model and saves runs. | [Database schema](supabase/migrations/001_initial.sql) |
| FastAPI | Validates the request, resolves the chosen dataset and rule set, obtains the graph, runs the engine and returns a saved result. Repeating the same normalized request against the same versions can reuse its stored run. | [API](backend/main.py) · [Persistence](backend/repository.py) |
| NetworkX engine | A directed multigraph preserves separate relationships between the same two components. The engine applies contract, coupling and evidence rules in provider-to-consumer order. Each retained path can be explained using its edge IDs. | [Graph](backend/engine/graph.py) · [Saved-run policy](backend/engine/policy.py) |
| React, TypeScript and Cytoscape.js | The browser collects input and displays the server’s graph, counts, evidence and recommended checks. Changing the table filter changes only the view. | [Workspace](frontend/src/App.tsx) · [Graph controls](frontend/src/ImpactGraph.tsx) |

**What happens during one run.** The workspace loads setup, graph, practice changes and evidence gaps. **Run impact analysis** submits the selected dataset, rule set, component and change to `POST /api/v1/simulations`. The engine finds admitted paths, assigns labels and returns witnesses. FastAPI saves the result with its version information. The browser switches to impact paths, fills the table, selects a downstream result when available and adds `#run=…` to the URL. Opening that link retrieves the saved run and its original graph. The snapshot IDs identify the model and rules; the run ID identifies one analysis.

| PS-04 objective | Where to demonstrate fulfillment |
|---|---|
| Assess technical impact **before** a change | Submit a hypothetical queue outage or contract incompatibility while the modeled components remain untouched. |
| Find direct and indirect exposure | CH001 has one direct consumer. CH009 reaches 19 indirect components through admitted downstream paths. |
| Explain the reasoning and its limits | Select a row to inspect its witness, weakest edge, evidence tier, uncertainty and source records. |
| Handle incomplete and evolving information | Unknown or inferred relationships retain uncertainty. Telemetry discrepancies appear as review candidates. Version-pinned runs preserve earlier architecture and results. |
| Give the developer a next step | Read **Recommended check** and export the affected components. The output supports test planning. A prediction of production failure is outside the simulation. |

## Start the demo

The verified session uses port **8014**. Open the [landing page](http://127.0.0.1:8014/) on the presentation laptop. **Open workspace**, **Analyse a change** and **Open analysis workspace** enter the simulator. **How it works**, **Features**, **Demo**, **Evidence model** and **Architecture** jump to explanatory sections. **Explore the example** opens the landing page’s static six-component identity example. Its Possible/Known labels and root-excluded count belong to an illustrative fixture. For live workbook results, enter **Workspace**.

For a fresh start in the configured project checkout:

```sh
cd /Users/ankit/Desktop/24
npm --prefix frontend run build
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [the fresh local instance](http://127.0.0.1:8000/) and use that port in the example links. One FastAPI process serves the built site and API. The demo laptop needs the configured Supabase connection even for saved links. For a new machine, follow the Python, npm and private environment setup in the [README](README.md). Keep the ignored environment file off the presentation screen.

**Before handing the laptop to a presenter**, confirm **Dataset ready · Simulation mode**, **60 Components**, **107 Dependencies** and **36 Practice changes**. Run CH001 once. Keep its saved URL and this guide open. The figures below can carry the explanation if the network drops.

## Read the workspace

![Workspace header showing dataset status, About these results, refresh and four counters after CH001](docs/guide-images/workspace.jpg)

*After CH001, the last counter reads 1. The first three numbers describe the whole snapshot.*

### Navigation, status and counters

| On screen | What it means or does |
|---|---|
| **ImpactLens / Overview / Workspace** | The logo and Overview return to the landing page. Workspace opens the simulator. Keyboard users can Tab to **Skip to analysis** to jump to the main content. |
| **Pre-change simulation** | Identifies the operating mode. The tool uses synthetic workbook data to model a proposed change. |
| **Refresh dataset / Retry connection** | Reloads setup and the displayed data. A saved-run URL reloads its pinned snapshot. To return to the current default, open the plain workspace URL without the run fragment. Refresh does not re-import a workbook. |
| **Dataset ready · Simulation mode / About these results** | Ready means a published graph was loaded. Expand the disclosure for the R2 and R5 interpretations, dataset ID, rule-set ID and official scoring status. An older saved run can show **Historical snapshot**. |
| **Components / Dependencies / Practice changes** | Counts of system nodes, declared relationship records and prepared input scenarios. The practice scenarios are inputs, not an answer key. |
| **Downstream exposed** | Number of distinct affected components **excluding the changed component**. A dash means there is no current result; zero means the run found no admitted downstream component. |

### 01 · Propose a change

![Reading diagram of the CH001 form and the dependency it exposes](docs/guide-images/billing.svg)

| Field or action | How to use it |
|---|---|
| **Use a practice change** | Choose a CH number to populate the component, change type, relevant contract and description. You still need to run it. **Manual change** lets you use the existing field values and edit them yourself. On saved replay this selector can read Manual change because replay restores the actual request fields. |
| **Changed component** | Starting point for traversal. Names are readable and IDs are stable. `billing-queue (S036)` and `billing-worker (S033)` are different components. |
| **Change type → Unavailable** | Assume the selected provider becomes unavailable. Admit all its outgoing first-hop contract types. The contract selector is hidden. |
| **Change type → Incompatible contract** | Assume a breaking change to one interface. Choose a **Contract**. **API** is a call interface, **Data** a schema/data interface, **Event** a message interface, **Auth** an authentication or authorization interface. These are workbook categories. |
| **Description (optional)** | Up to 2,000 characters of context. Typing “breaking schema” here does not set the contract; choose **Data** in the field. The rule engine uses the structured choices. |
| **Run impact analysis / Analysing…** | Submits the current proposal. Editing a change field or choosing another component clears the displayed run. The previous saved URL can still retrieve it. |

### 02 · Dependency graph

Before a run, **Full topology** displays the system map. After a run, **Impact paths** shows the impacted components and their retained witness edges. CH001’s focused graph has **2 components · 1 link**. The full view has **60 components · 107 links**. A node’s position on the canvas has no severity meaning.

| Control or mark | How to read it |
|---|---|
| **Changed root / Exposed** | The highlighted root is the proposed change. Other highlighted nodes have an admitted path from that root. Arrowheads point toward consumers. |
| **Strongest path / Uncertain alternative** | The graph emphasizes the edge sequence used to explain the displayed label. A separately retained uncertain route can share edges with it. The details panel lists the exact IDs. |
| **Relationship styles** | Expand the legend. Solid, dashed and dotted lines distinguish hard, soft and unknown relationships. It also shows colors for telemetry/manual origins where applicable. In the supplied public runs, telemetry does not automatically add dependency edges. |
| **Show full graph / Focus on impact** | Switch between global context and the saved run’s selected paths. Neither action recomputes the result. |
| **Larger view / Compact view** | Changes the canvas height. Drag to pan, pinch or use **+ / −** to zoom. The percentage is magnification. **Fit** recenters the current graph. |
| **Select a graph node** | With a saved run, click an exposed node to inspect its explanation while keeping the graph and its zoom in place. In the full graph, other nodes can be selected visually without changing the saved result. Before a run, clicking a node chooses the component in the form. Use the **Changed component** field to start a different proposal. The results table is the keyboard alternative for inspecting affected components. |

### 03 · Potentially affected components

![CH001 result table showing billing-queue High and billing-worker Degraded, with risk filter and CSV link](docs/guide-images/results.png)

- **Component** is a button. Select it to update **04 / Why**.
- **Path** shows the classification and minimum number of admitted hops. **Root** is the changed component at depth zero. **Direct** means one hop. **Indirect** means at least two. A component reached multiple ways counts once.
- **Risk label** is the simulated consequence assigned by the six rules. **Evidence gap** shows **Possible** when any admitted path is uncertain. A dash means this run found no such path under the mapped rules.
- **Show risk** accepts **All**, **High**, **Degraded** or **Uncertain**. For CH001, choose Degraded and the table reads **Visible 1 of 2**. The run still contains two rows and one downstream component. Choosing Uncertain produces an empty filtered table.
- **Export exploratory CSV** downloads the entire saved run, including the root, regardless of the display filter. The CSV carries run/dataset/rule IDs, mode and rule status, component ID, risk, depth/classification, uncertainty and evidence, and witness edge/source IDs. **Run ID** in the explanation identifies the same saved analysis.

### 04 · Why this component appears

![CH001 explanation for billing-worker with relationship details, source row, evidence and recommended check](docs/guide-images/why.png)

| Field | How to explain it to the audience |
|---|---|
| **Risk witness edge IDs** | A *witness* is one concrete route supporting the displayed label. For billing-worker it is `L060`. The shortest admitted route sets the table depth; the strongest supported route sets the label. They can differ. |
| **Relationship details** | For each witness edge, read provider → consumer, coupling, contract, source evidence and origin. Here the row reads billing-queue → billing-worker, soft, Event, Confirmed, declared. |
| **Source rows** | Trace the result back to its source. `Dependencies!61` is a workbook row. `L060` is the relationship ID in that row. |
| **Evidence strength** | The least-supported edge on the selected witness sets its tier. Confirmed → **Strong**, Observed → **Medium**, Inferred → **Weak**. The root has **None** because no edge was needed to reach it. These are ordinal evidence levels. |
| **Known-path risk** | Best admitted High or Degraded consequence with a supported path. **None established** means only uncertain paths were found for that component. |
| **Uncertainty on any path** | **Yes** means at least one admitted witness is uncertain, even when another supports High or Degraded. When present, **Uncertain alternative edge IDs** and **Uncertain path source rows** show the route to investigate. |
| **Recommended check** | For billing-worker, run a contract and downstream integration test before release. For an uncertain result, confirm the dependency and add a targeted integration test. For the root, review the proposed change and validate its contract. These are developer actions to perform. |
| **Interpretation notes / Run ID** | Notes disclose the project’s rule decisions and scoring status. Expand Run ID to identify this specific saved run. |

### 05 · Declared relationships versus sampled telemetry

![Evidence-gap panel with zero observed undeclared pairs and two declared pairs missing from the sample](docs/guide-images/gaps.png)

There are **600 observation rows** and **105 distinct observed provider–consumer pairs**. The two cards compare pairs across the whole snapshot. **Observed without declaration = 0** means every observed pair had a declaration. **Declared, not seen in sample = 2** identifies `identity-cache → identity-adapter (L010)` and `platform-queue → platform-worker (L099)`. A quiet sampling window can miss a real relationship. The app keeps both declarations for analysis. Telemetry has no contract-type column, so the comparison cannot establish which contract a call exercised.

**Presenter line:** “The table’s Evidence gap is about paths to this component. The bottom panel is about coverage of our entire system map. They answer different questions.”


## The six rules

| Rule | Decision | Example to say aloud |
|---|---|---|
| **R1 · Direction** | Follow provider → consumer. | “The worker uses the queue, so we start at the queue and look outward to the worker.” |
| **R2 · First hop** | Unavailable admits every outgoing contract. Incompatible admits only the specified contract on the first hop. The team maps **Schema incompatible** to **Data**. | “An Event change on identity-api admits its Event relationship to identity-worker.” |
| **R3 · Later hops** | Once the first edge qualifies, any downstream contract type may transmit exposure. | “In CH009 we start with an Event edge and then follow an API edge to commerce-gateway.” |
| **R4 · Individual edge** | Hard + Confirmed/Observed → **High**. Soft + Confirmed/Observed → **Degraded**. Unknown coupling **or** Inferred evidence → **Uncertain**, even if the coupling says Hard. | “Coupling describes how the consumer relies on the provider. Evidence describes how we know the relationship exists.” |
| **R5 · Combine paths** | Root is High. The weakest edge on a path sets its label. The strongest admitted path wins for a component under the team’s order **High > Degraded > Uncertain**. Retain an uncertain witness separately. | “A Soft edge followed by a High edge still gives Degraded. Another inferred route raises an evidence question without erasing the supported result.” |
| **R6 · Interpret** | Report modeled pre-change exposure. | “These are the components we should validate before release. We have no measured outage probability.” |

**Why traversal finishes.** The engine tracks a pair consisting of a component ID and the risk label arriving there. It explores a pair once and can visit the same component again under a different label. This preserves competing consequences without walking a cycle forever. It also keeps the changed root at depth zero. Edges are traversed in stable ID order, so the same input and versions produce reproducible witnesses. Counting unique components keeps a diamond-shaped graph from double-counting its shared consumer.

**Three different questions.** *High/Degraded/Uncertain* answers “what consequence does the model support?” *Strong/Medium/Weak* answers “how well is the chosen path sourced?” *Uncertainty on any path* answers “is there another admitted route we should investigate?” CH001’s worker is Degraded with Strong evidence. CH003’s worker is High with Medium evidence. Both combinations make sense.

## Three cases to rehearse

### CH001 · Start with a change everyone can follow

1. Choose **CH001 · billing-queue**. Point to **Unavailable**. Say, “Imagine we’re planning maintenance on this queue. Before changing it, who consumes it?”
2. Click **Run impact analysis**. Expect **1 downstream**, **1 direct**, **0 indirect**, **2 rows including root**. On the graph, trace the arrow from billing-queue to billing-worker.
3. Click **billing-worker in the table**. Point to `L060` and `Dependencies!61`. Say, “The worker consumes an event through a soft, confirmed dependency. Our next step is a downstream integration test covering that event.”
4. Set **Show risk → Degraded**. Expect **1 of 2**. Toggle **Show full graph**, then **Focus on impact**. Say, “This result narrows a 60-component map to one consumer to check.” Reload the [saved CH001 run](http://127.0.0.1:8014/workspace.html#run=948da892-4029-5343-8202-2b1fdfe52eec) to return to both rows.

### CH003 · Change only the contract and watch the answer change

Select **CH003 · identity-api**, check **Incompatible contract / Event**, and run. The root has three outgoing declarations. `L007` qualifies because its contract is Event. `L003` is Data and `L102` is API. **identity-worker (S003)** appears as **High**, **direct · 1 hop**, with **Medium** evidence. `L007` is Hard and Observed, from `Dependencies!8`. The root plus the worker make two High rows. [Saved CH003 run](http://127.0.0.1:8014/workspace.html#run=05367ea5-1b69-5bfd-86fb-51da263dd52e)

For a controlled comparison, keep **identity-api (S002)** as the root:

| Input to run | Expected downstream result |
|---|---|
| **Incompatible / Event** (CH003) | **1** · identity-worker via `L007`, High |
| **Incompatible / Data** (or practice CH007, workbook “Schema incompatible”) | **1** · identity-gateway via `L003`, Degraded |
| **Unavailable** (edit the form and rerun) | **3 direct** · identity-worker, identity-gateway and platform-adapter. Four total including the root. |

**Presenter line:** “The architecture stayed fixed. Only the proposed change varied. That is why a static dependency count cannot answer this question on its own.”

### CH009 · Explain indirect exposure and uncertainty together

Select **CH009 · identity-queue**, **Incompatible contract / Event**, then run. Expect **20 downstream** (**1 direct + 19 indirect**) and **21 total** (**1 High + 15 Degraded + 5 Uncertain**). In the table select **commerce-gateway**. Its row says **indirect · 2 hops**, **Degraded**, evidence gap **Possible**. [Saved CH009 run](http://127.0.0.1:8014/workspace.html#run=d9ceba95-85e9-55bb-8158-89b4fdc26467)

![CH009 diagram showing a shared first hop, a two-hop supported witness, and a three-hop alternative with an inferred relationship](docs/guide-images/routes.svg)

| Route to commerce-gateway | Why it matters |
|---|---|
| `L008 → L018` | identity-queue → identity-adapter → commerce-gateway. The first edge is Soft/Event/Confirmed. The next is Hard/API/Observed. The weaker consequence is **Degraded**, and the weaker source support is **Medium**. Inspect rows 9 and 19 of Dependencies. |
| `L008 → L029 → L017` | The alternative reaches commerce-adapter before commerce-gateway. Its last edge is **Inferred**, so this route is **Uncertain**. Inspect rows 9, 30 and 18. |
| Final row | **Known-path risk = Degraded**, **Uncertainty on any path = Yes**. Filtering to **Uncertain** alone would hide this Degraded row. To explain both paths, select it under **All** or **Degraded**. |

**Presenter line:** “We can justify testing commerce-gateway even before someone confirms L017. If they investigate that edge, the run tells them exactly which declaration to review.”

## Eight-minute presentation

| Time and speaker | On screen / action | Words you can use |
|---|---|---|
| **0:00–1:00 · C, frontend** | Landing page → **Open workspace**. Point to the snapshot counts. | “Suppose billing is about to take its event queue offline. A list of services tells us what exists. We need to know which consumer to test and which evidence justifies that decision.” |
| **1:00–2:00 · A, data/API** | Show the architecture figure in this guide, then **About these results** in the workspace. | “We publish declared relationships and their workbook rows to a versioned Supabase snapshot. FastAPI runs the rules on that graph and saves the explanation against those exact versions.” |
| **2:00–3:30 · C** | Run CH001. Trace the arrow. Select **billing-worker** in the table. | “Two rows include the changed queue. One other component is exposed. L060 is soft and confirmed, so the consequence is Degraded and the evidence is Strong.” |
| **3:30–4:15 · C** | Filter to Degraded, show full graph, return to focus, point to CSV and saved URL. | “Filtering changes what I see. Export and replay preserve the whole run. The recommended next check is the event contract and downstream integration.” |
| **4:15–5:00 · B, engine** | Run CH003. Show **Event** and identity-worker. | “Only the matching contract gets us past the first hop. The Data and API consumers do not qualify for this particular change.” |
| **5:00–6:00 · B** | Manually switch identity-api to **Unavailable** and rerun. | “My prediction before clicking is three direct consumers. Unavailability admits all three first-hop contracts.” Confirm the displayed three downstream and four total. |
| **6:00–7:00 · B** | Open CH009, select **commerce-gateway** and point to both witness lists. | “One route supports Degraded. A second route has an inferred relationship. We keep a single consumer row and expose both pieces of reasoning.” |
| **7:00–8:00 · A, then all** | Show the two telemetry gaps and take questions. | “Two declared pairs were absent from this sample. Those are leads for the team to check. Our deliverable is an explainable pre-release test scope.” |

If you only get **90 seconds**, use CH001, select billing-worker, point to L060 and its source, and finish on the recommended check. Skip the full graph unless someone asks for global context.

## Questions and recovery

| If a judge asks… | Answer |
|---|---|
| “How do you discover dependencies?” | The public workbook supplies declared provider/consumer relationships. We normalize them into directed edges, preserve parallel contracts, and compare against sampled telemetry. A dependency absent from both sources can escape the model. |
| “How is this different from a service map or monitoring dashboard?” | A service map establishes topology. A monitoring dashboard describes observations. Here the input is a *proposed* change, the first hop depends on its contract, and each result gives a source-backed reason and a specific check before deployment. |
| “Why does the root always say High?” | R5 defines the changed component as High at depth zero. The downstream counter excludes it, so the question “who else should I test?” has an unambiguous answer. |
| “Is this confidence percentage or official accuracy?” | Evidence is ordinal. The team verified 63 application tests, 18 illustrative reference checks and agreement between API and engine on all 36 practice inputs. Official expected outputs are unavailable, so benchmark mode stays disabled. These checks establish behavior and integration. |
| “What happens when the architecture changes?” | Publish a new snapshot and run the proposal against it. A saved link retrieves the old result with its pinned model. In the UI, open the plain workspace to use the configured current snapshot. |
| “Where is Possible risk from the landing example?” | The static reference and separate, unsaved illustrative API explore known versus possible consequences. The saved workbook workspace applies R1–R6 and displays the project’s High/Degraded/Uncertain labels plus uncertainty witnesses. |
| “What does zero affected mean?” | No downstream component was reachable under this change and these reviewed rules in this snapshot. An incomplete dependency map limits that conclusion. |
| “Did the tool run a test or alert the owner?” | It recommends the next validation step and exports the analysis. The developer runs the test and contacts the owner as needed. |

### Developer reference for the live demo

All paths below are relative to `/api/v1`. The browser uses FastAPI; Supabase credentials stay on the backend.

| API call | What to use it for |
|---|---|
| `GET /health/live` · `GET /health/ready` | Check the process, then database and selected snapshot readiness. |
| `GET /setup` · `GET /datasets` · `GET /rulesets` | Inspect the current defaults and available versions. **About these results** is the presenter-friendly view. |
| `GET /graph` · `GET /practice-changes` · `GET /evidence-gaps` | Load topology, sample proposals and telemetry comparisons for a dataset ID. |
| `POST /simulations` · `GET /simulations/{run_id}` | Save a typed proposal and retrieve its frozen result. The browser does this when you run and replay. |
| `GET /simulations/{run_id}/export.csv` | Download the saved analysis from **Export exploratory CSV**. |
| `POST /illustrative-preview` | Developer-only comparison with a separate policy for possible/known consequences. Its response is unsaved. The public-workbook demo uses the simulations route. |

**During a demo**

| Symptom | What to do |
|---|---|
| Results disappeared after changing a form field | A form edit starts a new proposal. Rerun it, or reopen the saved URL. Click an affected graph node or its table row to inspect evidence while keeping the result. |
| Graph is too dense or labels are tiny | Use **Focus on impact**, **Larger view**, **+** or **Fit**. The results table provides the component names and paths without requiring the canvas. |
| Result table is empty | Check **Show risk → All**, then the downstream counter. A filtered empty table and a completed root-only run mean different things. |
| Saved run or snapshot missing (404) | Open the plain workspace at the correct port and rerun the practice case. An older database may lack a newer run. |
| Database unavailable (503) / API unreachable | Confirm the backend is running, check local readiness at `/api/v1/health/ready` and the laptop’s network, then use **Retry connection**. If connectivity stays down, present the figures and verified cases in this file. |
| Request rejected (409 or 422) | For 409, check the mode and published rule set. Official benchmark requests are disabled. For 422, check the component, change type, contract and description. |
| Need the exact implementation or commands | [README and setup](README.md) · [Architecture](docs/architecture.md) · [Verification evidence](docs/evaluation.md) · [Submission checklist](docs/submission.md) · [Current handover](PROJECT.md) |

**Presentation finish line.** The audience should be able to say which consumer needs a test, trace the specific dependency that included it, explain what remains uncertain, and reopen the saved result. For the billing demo that answer is **billing-worker**, via **L060**, supported by **Dependencies!61**, with a **contract and downstream integration test** as the next action.
