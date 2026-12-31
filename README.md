# DataPilot AI

Start from the repository root with the preinstalled dependencies. Use two terminals.

```bash
cd apps/api
WEB_ORIGIN=http://localhost:3107 .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8107
```

```bash
cd apps/web
NEXT_PUBLIC_API_URL=http://localhost:8107 npm run dev -- --hostname 127.0.0.1 --port 3107
```

Open http://localhost:3107 and choose **Explore synthetic orders**. Check Records and Measures, inspect the first rows, then open Forecast and run the seven-period backtest. Record a decision and download its evidence in Decision center. API schema and interactive requests are at http://localhost:8107/docs. Send X-DataPilot with value 1 for POSTs.

Development mode shares one unauthenticated identity. Keep both services local and use non-sensitive examples. Imports persist in apps/api/datapilot.db. See [status](docs/IMPLEMENTATION_STATUS.md) and [setup, tests and deployment](docs/FINAL_DEVELOPMENT_REPORT.md).
