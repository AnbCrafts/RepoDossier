# RepoDossier — Non-Negotiable Architectural Rules

> **Status:** Planning & Guardrails Doc  
> **Companion docs:** [architecture_and_tech_stack.md](file:///D:/Anubhaw/Projects/RepoDossier/architecture_and_tech_stack.md) · [ai_llm_and_pipeline.md](file:///D:/Anubhaw/Projects/RepoDossier/ai_llm_and_pipeline.md) · [consumerbase.md](file:///D:/Anubhaw/Projects/RepoDossier/consumerbase.md) · [product_and_architecture_plan.md](file:///D:/Anubhaw/Projects/RepoDossier/product_and_architecture_plan.md)  
> **Purpose:** The **19 rules** you must follow while building RepoDossier so the two-service setup (NestJS + Python Engine + Redis + Postgres + R2 + LLMs) stays clean instead of turning into debugging hell.

---

## 1. Service Boundaries & Database Rules
*(Prevents distributed-system spaghetti)*

### Rule 1 — **Single DB Writer: ONLY NestJS writes to PostgreSQL**
- **Never** share ORM models or let both NestJS and Python write to the same Postgres tables. Every migration will break silently across two codebases.
- **How it works:** Python **only** uploads blobs to R2/S3 and emits structured events (`progress`, `completed`, `failed`) over Redis. NestJS owns **100%** of Postgres reads, writes, credits, and migrations.

### Rule 2 — **One Shared Contracts Folder (`contracts/`)**
- TypeScript (NestJS) and Python drift apart fast (`repoUrl` vs. `repo_url`, mismatched status enums).
- **How it works:** Define all cross-service payloads in one versioned `contracts/` folder using JSON Schema (with a `schema_version` field):
  - `job_request.schema.json` (NestJS → Redis → Python)
  - `stage_event.schema.json` (Python → Redis Pub/Sub → NestJS SSE)
  - `job_result.schema.json` (Python → Redis → NestJS final DB write)
  - `report.schema.json` (Python → R2 → Next.js UI)

### Rule 3 — **Python Never Knows About Product/Business Logic**
- Python Engine must know **zero** about users, emails, billing plans, subscriptions, teams, or OAuth accounts.
- It only receives a **self-contained job spec** (*"analyze this source with these limits & this mode"*). If a private repo is needed, NestJS passes a **short-lived, single-repo, read-only token** valid only for that job — never logged or stored.

### Rule 4 — **Never Pass Large Payloads Through Redis or Postgres**
- Redis messages carry **IDs, status, and R2 object keys / signed URLs only** — never raw PDF bytes, cloned files, or multi-MB `report.json` blobs.
- Keep Postgres rows slim: IDs, statuses, credits, cache keys, small `JSONB` summaries (scores, stats), and `*_uri` pointers to R2/S3.

---

## 2. Async Jobs, Reliability & Billing Safety
*(Prevents stuck spinners and angry users losing credits)*

### Rule 5 — **Strict One-Way State Machine & Idempotency**
- Every `analysis_run` follows one explicit state graph:
  `queued → cloning → indexing → analyzing → verifying → rendering → completed | failed | cancelled`
- Every job carries an `idempotency_key` (`run_id`). If Redis redelivers a message after a worker restart, a run that is already `completed` or `cancelled` **must never** re-run or double-charge credits.

### Rule 6 — **Reserve → Commit or Auto-Refund Credits**
- **On create:** Reserve credit inside a Postgres transaction (`ledger: reserved`).
- **On `completed`:** Finalize (`ledger: committed`).
- **On `failed` / timeout / dead-letter:** **Automatically refund** the credit and record the failure reason. Never charge users for pipeline crashes.

### Rule 7 — **Hard Timeouts + Dead-Letter Queue + Orphan Sweeper**
- Never allow jobs to hang at `"Analyzing..."` forever.
- Set:
  - Per-stage timeout (clone, AST, each LLM call)
  - Max retries per job (e.g., `2`) before moving to a dead-letter stream (`runs:dlq`)
  - A **NestJS cron sweeper** (every ~5 min) that finds runs stuck past max TTL, marks them `failed`, alerts logs, and refunds reserved credits.

### Rule 8 — **One `run_id` Propagated Everywhere**
- Pass the exact same `run_id` from:
  `HTTP request → NestJS log → Redis job → Python log → LLM trace → R2 path → SSE event → error report`
- When something breaks, one search for `run_id` shows the entire story end to end.

---

## 3. Pipeline & AI Engineering Rules
*(Prevents hallucinations, brittle prompts, and surprise API bills)*

### Rule 9 — **Keep `core/` Pure (No Web, No Redis, No R2 Imports)**
- The Python core pipeline (`services/engine/core/`) must accept plain Python inputs (paths/bytes/config) and return typed Pydantic objects + generated files.
- **No** FastAPI, Redis, or S3/R2 calls inside `core/`. Only the thin `worker.py` wrapper handles infrastructure.
- *Payoff:* You can run unit tests, local CLI demos, and evals in seconds without booting Docker, Redis, or MinIO.

### Rule 10 — **Agents Emit Strict JSON — Templates Emit Markdown**
- **Never** let an LLM write final `00..06.md` files or Mermaid diagrams directly.
- Pipeline rule: **LLM → Pydantic Schema → Deterministic Verifier → Jinja2 Template → `.md` & Mermaid.**

### Rule 11 — **No Hardcoded Model Names or Inline Prompt Strings**
- All model names live in config/env (`LLM_FAST_MODEL`, `LLM_STRONG_MODEL`, `LLM_FALLBACK_MODEL`).
- All prompts live in versioned files (`prompts/v1/*.md`).
- Compute `pipeline_version` from `(schema_version + prompt_version + analyzer_version)`. **Always bump it** when changing prompts or output structure — otherwise cached `PROJECT_SNAPSHOT`s serve stale results mixed with new logic.

### Rule 12 — **Graceful Partial Failure Over Total Collapse**
- If 1 out of 7 modules fails retries, or 2 citations fail the Verifier Gate, **do not kill the entire 90-second run.**
- Mark that specific module/claim as `status: incomplete | unverified` and ship the rest cleanly so the user still gets value.

### Rule 13 — **Enforce Fact vs. Inference in the Schema Itself**
- Never rely on *"please don't hallucinate"* alone.
- Every analytical item carries structural fields: `evidence_type` (`observed` \| `inferred` \| `missing_in_source`), `confidence`, and `citations[]`. The renderer displays them clearly without guessing.

### Rule 14 — **Hard Token, File & Dollar Circuit Breakers**
- Before firing parallel LLM calls in Stage 6, compute the estimated token load against the user's tier limit.
- Enforce:
  - Max clone size (MB) & max analyzed file count
  - Max concurrency semaphore per worker (prevents `429` storms)
  - **Hard per-run cost/token ceiling** (stops a weird repo or retry loop from draining your API balance on a Free user).

---

## 4. Storage, Security & Cleanup Rules
*(Prevents leaked code, runaway storage bills, and security incidents)*

### Rule 15 — **Predictable R2/S3 Key Structure + Auto-Expiry TTL**
- Lock in one path convention from day one:
  - `uploads/jds/<jd_id>/raw.pdf`
  - `snapshots/<source_hash>/<commit_sha>/<pipeline_version>/verified_project.json`
  - `runs/<run_id>/report.json`
  - `runs/<run_id>/dossier.zip`
- Configure **R2/S3 lifecycle rules** on day one to auto-delete expired raw uploads and Free-tier bundles.

### Rule 16 — **Ephemeral Clone Cleanup in `finally:` + Startup Janitor**
- Always clone into `/tmp/repodossier/<run_id>/` and wipe it inside a `try ... finally` block.
- On **worker container startup**, delete any leftover folders in `/tmp/repodossier/` (catches leftovers from OOM kills or hard crashes).

### Rule 17 — **Zero Sensitive Data in Logs or Telemetry**
- Never log: GitHub clone tokens, API keys, raw `.env` contents, private repo source code, full uploaded PDFs, or full raw LLM prompts in production.
- Log metadata only: `run_id`, stage, token counts, latency, cost estimate, error code, repo file count.

---

## 5. Discipline & Anti-Overengineering Rules
*(Saves months of wasted build time)*

### Rule 18 — **One Pipeline, Config-Driven Perspectives (No Forking)**
- **Never** duplicate the pipeline (`candidate_pipeline.py` vs. `interviewer_pipeline.py`).
- Drive differences through typed config flags: `mode` (`mode_a` \| `mode_b`), `perspective` (`candidate` \| `interviewer`), `source_fidelity` (`repo` \| `markdown_only`), `tier_limits`.

### Rule 19 — **Add New Infra Only When Metrics Hurt**
- **Do NOT add** MongoDB, a separate PDF microservice, a Vector DB, Kafka, or Kubernetes until a **real measured bottleneck** proves Postgres (`JSONB`) + Redis Streams + R2 + NestJS + Python Engine cannot handle the load.

---

## Quick Reference: What Breaks If You Ignore These?

| Rule Ignored | Real-World Mess You Hit |
| :--- | :--- |
| Rule 1 (Single DB Writer) | Schema migrations silently crash either NestJS or Python in production |
| Rule 2 (Shared Contracts) | Frontend crashes because Python sent `snake_case` and Nest expected `camelCase` |
| Rule 5 & 6 (Idempotency + Refund) | Users get charged twice or lose paid credits on a timeout |
| Rule 7 (Sweeper & Timeouts) | Runs stay stuck at `"Analyzing..."` forever with no error |
| Rule 9 (Pure `core/`) | Testing a 1-line prompt tweak requires spinning up Docker, Redis, Postgres & MinIO |
| Rule 11 (Versioned Prompts & Cache) | Cached snapshots serve old schema fields and break new JD comparisons |
| Rule 14 (Cost Circuit Breakers) | One giant monorepo burns an entire day's API budget in 30 seconds |
| Rule 16 (Startup Janitor) | OOM-killed clones slowly fill worker disk until the whole service crashes |

---

## Pre-Code Enforcement Checklist (Turn Rules Into Guardrails)
When you eventually start Phase 0, set these **5 tiny guardrails up on Day 1** — not "later":
1. **Shared `contracts/` folder** checked by CI when either `apps/api` or `services/engine` changes.
2. **Pre-commit / secret scanner** + `.gitignore` blocking `.env`, temp clones, and sample private repos.
3. **One `docker-compose.yml`** booting `postgres`, `redis`, `minio`, `api`, `engine` locally with identical versions.
4. **Central `llm_config`** file enforcing model names, timeouts, retries, and per-run cost caps.
5. **Minimal `evals/` folder** (even just 3 test repos at first) asserting **0% invalid file paths** and valid JSON schema on every prompt change.
