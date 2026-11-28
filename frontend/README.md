# ImpactLens frontend

See the [root README](../README.md) for the full setup. This React/Vite workspace provides the manual and practice change form, focused/full Cytoscape dependency graph, saved result table, relationship/evidence explanation, telemetry gap view and saved-run URL reload.

Run `npm run dev` here with the backend on 127.0.0.1:8000. Vite binds 127.0.0.1:5173 and proxies `/api`. `npm run build` type-checks and produces `dist/`. The current app is local-demo scope; hosted authentication and production serving are pending. No database credentials belong in frontend code or `VITE_` variables.
