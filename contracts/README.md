# RepoDossier — Shared Contracts (`contracts/`)

This folder is the **single source of truth** for JSON payloads exchanged between:
- **`server/`** (NestJS — TypeScript, validated with `ajv` / Zod)
- **`ai/`** (Python Engine — validated with `jsonschema` / Pydantic)
- **`client/`** (Next.js — reads `report.json` shape & SSE events)

## Files
| Schema | Direction | Purpose |
| :--- | :--- | :--- |
| `job_request.schema.json` | `server/` → Redis Streams → `ai/` | Everything Python needs to run a single job (zero DB/user knowledge!) |
| `stage_event.schema.json` | `ai/` → Redis Pub/Sub → `server/` SSE → `client/` | Live progress updates & replayable stage log |
| `job_result.schema.json` | `ai/` → Redis Streams → `server/` | Final completion/failure payload so **only NestJS writes to Postgres** |
| `report.schema.json` | `ai/` → R2/S3 → `client/` | Canonical `report.json` backing the tabbed Dossier UI & `.md` bundle |

## Versioning Rule
- Every payload includes `schema_version` (currently `"1.0"`).
- Always bump `schema_version` on breaking changes and keep `server/` and `ai/` validators passing on shared fixture payloads.
- Field naming convention across **all** wire payloads: **`snake_case`**.
