# API for researchers

Stable, versioned HTTP API for external tools and scripts. All proof results are verified in Lean 4.

## Base URL and versioning

- **Base:** `https://your-deployment/api`
- **Versioned (recommended):** `https://your-deployment/api/v1` — same contract, optional API key enforcement.

## Optional API key

When the server is configured with `API_KEY` or `FRONTIER_API_KEY`, **v1** endpoints require the header:

```
X-API-Key: <your-key>
```

Requests without a valid key receive `401 Unauthorized`. When no key is set in the environment, the v1 API is open (same as unversioned `/api`).

## Endpoints

### Submit a proof attempt (sync)

- **POST** `/api/v1/proof/attempt` (or `/api/proof/attempt`)
- **Body:** `{ "goal": "<Lean 4 goal or statement>", "context": ["premise1", ...] | null, "timeout_seconds": 60 }`
- **Response:** `{ "success": bool, "tactic_script": str, "lean_success": bool, "attempt": int }`

### Proof-worker contract (sync)

- **POST** `/api/v1/proof/prove` (or `/api/proof/prove`)
- **Body:** `{ "goal": str, "context": list[str] | null, "timeout_seconds": 60 }`
- **Response:** `{ "tactic_script": str, "lean_result": { "success", "return_code", "stderr", "duration_seconds", ... } }`

### Enqueue a job (async)

- **POST** `/api/v1/jobs` (or `/api/jobs`)
- **Body:** `{ "goal": str, "context": list[str] | null, "timeout_seconds": 60 }`
- **Response:** `{ "job_id": str, "status": "running" }`

### Poll job status

- **GET** `/api/v1/jobs/{job_id}` (or `/api/jobs/{job_id}`)
- **Response:** `{ "job_id": str, "status": "pending" | "running" | "completed" | "failed", "result": { ... } | null, "error": str | null }`

When `status` is `completed`, `result` contains `tactic_script`, `lean_result`, and `success`.

## OpenAPI

Interactive docs: `GET /docs` (Swagger UI) and `GET /openapi.json` on the same host.

## Rate limits

Not enforced by the app. Use a reverse proxy or API gateway to add rate limits if needed.
