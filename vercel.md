# Deploy ImpactLens to Vercel

Deploy a **protected Preview** from your local checkout with the Vercel CLI. GitHub can stay disconnected. Vercel runs `backend.main:app`, which already mounts the compiled Vite pages. The browser calls `/api/v1` on the same domain, and FastAPI connects to the published Supabase snapshot. Use the temporary upload directory below as the Vercel project root. [FastAPI on Vercel](https://vercel.com/docs/frameworks/backend/fastapi) · [Deploy from the CLI](https://vercel.com/docs/projects/deploy-from-cli)

## 1. Prepare the upload

Run the following in **Bash** from the ImpactLens checkout. Use the Node version that builds the local app (Node 26 was verified for ImpactLens). Vercel installs the Python dependencies declared in `pyproject.toml`. This example deploys the revision at `HEAD`. Use a local commit containing the exact revision you intend to demo. [Vercel Python runtime](https://vercel.com/docs/functions/runtimes/python)

```bash
set -euo pipefail
cd /Users/ankit/Desktop/24
git status --short

stage="$(mktemp -d "${TMPDIR:-/tmp}/impactlens-vercel.XXXXXX")"
mkdir -p "$stage/build" "$stage/upload"

git archive HEAD frontend/index.html frontend/workspace.html frontend/package.json \
  frontend/package-lock.json frontend/vite.config.ts frontend/tsconfig.json \
  frontend/tsconfig.app.json frontend/tsconfig.node.json frontend/src frontend/public \
  landing_page.html | tar -x -C "$stage/build"

(
  cd "$stage/build/frontend"
  npm ci
  npm run build
)

git archive HEAD pyproject.toml PS04_Before_It_Breaks.xlsx \
  config/workbook_mapping.json config/exploratory_policy.json \
  backend/__init__.py backend/engine backend/ingest.py backend/main.py \
  backend/repository.py backend/schemas.py backend/settings.py \
  scripts/__init__.py scripts/validate_workbook.py | tar -x -C "$stage/upload"

mkdir -p "$stage/upload/frontend"
cp -R "$stage/build/frontend/dist" "$stage/upload/frontend/dist"
printf '3.12\n' > "$stage/upload/.python-version"
cat >> "$stage/upload/pyproject.toml" <<'TOML'

[tool.vercel]
entrypoint = "backend.main:app"
TOML

cd "$stage/upload"
find . -type f | sort
```

The upload listing should include `frontend/dist/index.html`, `frontend/dist/workspace.html`, the compiled assets, Python modules, the public workbook and its rule configuration. The workbook is needed by the startup audit and sits outside the served frontend directory. The build directory holds `node_modules` separately. The upload allowlist excludes `.env`, Git metadata, virtual environments, local caches, tests, admin import tools and unrelated files.

## 2. Link a protected Vercel project

Stay in the temporary `upload` directory. Sign in with the CLI and link or create a dedicated project for the demo. When prompted, use the current directory (`./`). In the Vercel dashboard, use the FastAPI framework with its default build settings. The frontend has already been built, so leave the Build Command and Output Directory overrides off. [Vercel CLI setup](https://vercel.com/docs/projects/deploy-from-cli)

```bash
npx --yes vercel@latest login
npx --yes vercel@latest link
```

Under **Settings → Deployment Protection**, enable **Vercel Authentication** and use **All Deployments**, or **Standard Protection** for the Preview URL. The app can save simulation runs through its API, so the protection should cover both the workspace and API. Test protected URLs in a signed-out browser before sharing access. [Deployment Protection](https://vercel.com/docs/deployment-protection)

## 3. Set the Preview environment variables

In **Settings → Environment Variables**, set these for **Preview**, with no branch restriction. Copy values from the working local configuration privately. [Vercel environment variables](https://vercel.com/docs/environment-variables)

| Variable | Value |
|---|---|
| `DATABASE_URL` | The restricted `impactlens_api` Postgres URI from your working local setup. Use the Supabase **Session pooler** for this build. Treat the full URI as a secret. |
| `DEFAULT_DATASET_ID` | UUID of the published dataset in that Supabase database. |
| `DEFAULT_RULE_SET_ID` | UUID of the published rule set for the same dataset. |

`WORKBOOK_PATH` defaults to the bundled `PS04_Before_It_Breaks.xlsx`. The same-domain frontend and API use the existing default CORS configuration. Keep `IMPORT_DATABASE_URL` on the admin machine and leave it out of Vercel. If the dataset has yet to be published, follow the local Supabase setup in the [project README](README.md) first.

The tested app uses Psycopg with its current prepared-statement behavior. The Session pooler is suitable for a small demo with limited concurrent use. Transaction pooling requires disabling prepared statements in the driver and retesting the connection behavior. [Supabase connection modes](https://supabase.com/docs/guides/database/connecting-to-postgres)

## 4. Deploy and check the Preview

Run from the linked temporary upload directory.

```bash
npx --yes vercel@latest deploy --environment=preview
```

Open the **Preview URL** printed by the CLI. Sign in with an account that can access the deployment.

1. Open `/api/v1/health/live` and expect HTTP 200 with `status: alive`.
2. Open `/api/v1/health/ready` and expect HTTP 200 with `status: ready`, `database: connected` and `benchmark_enabled: false`.
3. Open `/api/v1/setup` and expect `persistence_ready: true` and `workbook_error: null`.
4. Open `/`, select **Open workspace** and check that `/workspace.html` loads **60 components**, **107 dependencies** and **36 practice changes**.
5. Run **CH001 · billing-queue**. Expect **1 downstream component**, with **billing-worker** labeled **Degraded**. Reload the saved URL, then use **Export exploratory CSV** to check that the saved run and download work.
6. In a signed-out window, check that the Preview landing page and `/api/v1/health/live` both require access. Share the protected Preview URL with people who have access.

| Symptom | Check |
|---|---|
| Build cannot find the FastAPI entry point | Confirm Vercel is linked from `upload` and its `pyproject.toml` has the `backend.main:app` entry point. |
| API liveness passes but `/` or `/workspace.html` returns 404 | Confirm both built HTML files exist in `upload/frontend/dist` and the project uses the FastAPI preset. |
| Readiness returns 503 | Check the restricted Session pooler URI, the two UUIDs, and access to the selected Supabase project. Apply any environment variable changes by creating a new Preview deployment. |
| Setup reports workbook validation failure | Confirm the public workbook and `config/workbook_mapping.json` were included in the upload at their original paths. |

Keep this release on a protected Preview for the demo. An open public launch needs application access controls and request limits first. The staged frontend build, landing page, workspace, API liveness and workbook audit passed locally. Use the checks above to verify the hosted deployment and its database connection.
