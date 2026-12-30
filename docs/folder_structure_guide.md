# RepoDossier — Folder Structure & Purpose Guide

> **Purpose:** Plain-English map of **every folder** in `D:\Anubhaw\Projects\RepoDossier\`: why it exists, what real files go inside, and **what must NOT go inside** (so the project stays clean as it grows).

---

## 1. Root Directory

| Folder / File | Purpose | What Goes Inside | Does NOT Belong Here |
| :--- | :--- | :--- | :--- |
| **`client/`** | Frontend web app (Next.js 16) | Pages, React UI components, SSE hook, Markdown/Mermaid viewer, Supabase browser auth | DB queries, secret keys, LLM calls, PDF parsing |
| **`server/`** | Product REST API (NestJS 12) | Auth, users, repos, JDs, credits/billing, SSE relay, Prisma (**ONLY Postgres writer!**) | `git clone`, `tree-sitter`, PDF parsing, LLM prompts |
| **`ai/`** | Heavy processing engine (Python 3.14) | Safe clone, secret redaction, AST/graph, PDF parsing, LLM DAG, Verifier, Markdown/ZIP rendering | Users, billing, subscriptions, Postgres writes |
| **`contracts/`** | Shared JSON Schema rulebooks | Versioned `.schema.json` files validated by `ajv` (`server/`) & `jsonschema` (`ai/`) | Business logic, code, real data |
| **`test/`** | Cross-service testing & evals | Sample fixture repos/JDs, Golden Eval Suite, Playwright E2E, k6 load tests | Production app code, private client repos |
| **`docs/`** | Architecture & planning docs | All `.md` blueprints, rules, risk playbook, tracker | Source code, `.env` secrets |
| **`.gitignore`** | Git safety shield | Blocks `.env`, `node_modules/`, `.venv/`, temp clones, ZIPs, eval outputs | — |

---

## 2. Inside `contracts/` (Shared Wire Rulebooks)

| File | Purpose & Content |
| :--- | :--- |
| `job_request.schema.json` | Defines the **Order Ticket** NestJS pushes to Redis Streams for Python (`run_id`, source info, mode, perspective, limits, cache key). |
| `stage_event.schema.json` | Defines **Live Progress Pings** Python publishes to Redis Pub/Sub (`stage`, `progress_pct`, `message`, optional counters) for the Next.js SSE checklist. |
| `job_result.schema.json` | Defines the **Final Receipt** Python sends back (`completed`/`failed`, R2 keys, match counts, tokens, cost, `refund_credit`) so **only NestJS writes to Postgres**. |
| `report.schema.json` | Defines the canonical **`report.json`** uploaded to R2 that feeds **both** the Next.js tabs and the `.md` ZIP bundle. |
| `README.md` | Versioning & `snake_case` wire conventions. |

---

## 3. Inside `ai/` (Python Engine + PDF Service)

Split into **two strict worlds**: `app/` (infrastructure) and `core/` (pure pipeline).

### `ai/app/` — Infrastructure Wrapper *(Redis, FastAPI, R2 live ONLY here)*
| File | What Goes Inside |
| :--- | :--- |
| `config.py` | Typed `pydantic-settings` loader reading `ai/.env` (model names, limits, Redis/R2 creds, secrets). |
| `main.py` | Private internal **FastAPI** server: `/health` + `POST /internal/pdf/extract` (protected by `INTERNAL_SERVICE_SECRET`). |
| `worker.py` | **Redis Streams consumer** (`XREADGROUP`, `XAUTOCLAIM` crash recovery, DLQ after max retries, `/tmp` startup janitor). |
| `storage.py` | Uploads `inventory.json`, `verified_project.json`, `report.json`, and `dossier.zip` to MinIO / R2 / S3. |
| `events.py` | Publishes validated `stage_event` (Pub/Sub) and `job_result` (Streams) back to NestJS. |

### `ai/core/` — Pure Reusable Pipeline *(NO FastAPI, NO Redis, NO R2 imports!)*
| Subfolder | Pipeline Stage | What Goes Inside |
| :--- | :--- | :--- |
| **`ingestion/`** | Stage 3 + PDF/MD | `repo_fetcher.py` (safe shallow `git clone`, anti-SSRF, cleanup), `file_filter.py` (`.gitignore` + noise filters + line numbering), `secret_redactor.py` (drops `.env`, masks keys), `pdf_parser.py` (`PyMuPDF` JD extractor), `md_parser.py` (`mistune` `.md` splitter). |
| **`static_analysis/`** | Stage 4 ($0 tokens) | `manifest_parser.py` (declared deps from `package.json`, `pyproject.toml`, `go.mod`, `Dockerfile`), `ast_extractor.py` (`tree-sitter` symbols/imports + fallback), `graph_builder.py` (`networkx` import graph, centrality ranking, topo order), `skeletonizer.py` (compresses huge files to signatures). |
| **`schemas/`** | Data Contracts | Canonical Pydantic models used *inside* Python (`inventory.py`, `analysis.py`, `interview.py`, `report.py`). |
| **`llm/`** | AI Gateway | `client.py` (`LiteLLM` adapter, two-tier routing, retries, timeouts, fallback, cost tracking) & `token_budget.py` (pre-call token counting/trimming). |
| **`stages/`** | Stages 5–7, 9–11 | One file per specialist AI step: `cartographer.py`, `module_decomposer.py` (parallel, partial-failure safe), `roadmap_architect.py`, `jd_analyst.py`, `alignment_strategist.py`, `interview_coach.py`. |
| **`verifier/`** | Stage 8 (Anti-Hallucination) | `verifier.py`: checks every cited path, line range (`Lstart-Lend`), and dependency against `repo_inventory.json`, plus Stage 5 Sanity Gate. |
| **`renderer/`** | Stage 12 (Export) | `mermaid.py` (deterministic safe diagram generator), `markdown.py` (Jinja2 renderer → `00..06.md`), `packager.py` (ZIP bundler). |
| `pipeline.py` | Orchestrator | Wires `ingestion → static_analysis → stages → verifier → renderer` for Mode A & Mode B (also called by `cli.py`!). |

### Other Folders in `ai/`
| Folder / File | What Goes Inside |
| :--- | :--- |
| **`prompts/v1/`** | External versioned `.md` prompt templates (never buried inside Python strings!). Bump folder version when changing prompt contracts. |
| **`templates/`** | Jinja2 templates (`00_executive_brief.md.j2` → `06_prep_guide.md.j2`) turning verified JSON into clean Markdown. |
| **`tests/`** | Fast `pytest` unit tests using **mocked LLMs** ($0 cost — runs in seconds!). |
| `cli.py` | Local terminal runner (`inspect` / `analyze`) so you test `ai/core/` in Phase 0 without NestJS, Redis, or UI. |

---

## 4. Inside `server/` (NestJS 12 REST API — *Only Postgres Writer!*)

| Folder | What Goes Inside |
| :--- | :--- |
| **`prisma/`** | `schema.prisma` + SQL migration history targeting **Supabase PostgreSQL**. |
| **`src/config/`** | Zod-validated environment config loaded from `server/.env`. |
| **`src/common/`** | Cross-cutting NestJS helpers: **`guards/`** (Auth JWT, IDOR ownership check, tier check), **`filters/`** (clean global error formatting), **`interceptors/`** (`run_id` correlation logging, secret scrubbing). |
| **`src/infrastructure/`** | Low-level clients shared across modules: **`prisma/`** (`PrismaService`), **`redis/`** (Streams producer/consumer + Pub/Sub), **`storage/`** (R2/S3 uploads, presigned URLs, delete), **`ai-engine/`** (sync HTTP call to Python `/internal/pdf/extract`). |
| **`src/modules/auth/`** | Supabase/GitHub auth verification, session endpoints, user sync on first login. |
| **`src/modules/users/`** | Profile, default perspective, tier limits, account deletion trigger. |
| **`src/modules/repos/`** | Validates repo URLs (anti-SSRF), stores `repo_sources`, handles GitHub metadata / private repo tokens (later). |
| **`src/modules/jds/`** | Handles pasted text, `.txt`, or `.pdf` JD uploads (size/page checks), saves raw file to R2, proxies text preview from Python. |
| **`src/modules/runs/`** | **Heart of backend:** creates `analysis_run`, checks idempotency & snapshot cache, dispatches `job_request` to Redis, consumes `job_result` → updates Postgres, streams **SSE progress** (with reconnect replay), runs **orphan sweeper cron**, deletes runs. |
| **`src/modules/credits/`** | Atomic **Reserve → Commit / Auto-Refund** credit ledger (negative-balance protection!). |
| **`src/modules/billing/`** | *(M8)* Stripe / Razorpay checkout + idempotent webhooks (`UNIQUE payment_event_id`). |
| **`src/modules/feedback/`** | 👍 / 👎 ratings + reason tags on modules & interview questions (feeds future evals!). |
| **`test/`** | NestJS API integration/e2e tests (`Vitest` + `supertest`). |

---

## 5. Inside `client/` (Next.js 16 App Router Frontend)

*(Route groups `(marketing)` and `(app)` organize layouts cleanly without showing up in the URL!)*

| Folder | What Goes Inside |
| :--- | :--- |
| **`src/app/(marketing)/`** | Public SEO pages: landing page, sample dossier preview, pricing. |
| **`src/app/(app)/dashboard/`** | Logged-in home: credit balance, recent runs, quick "New Dossier" button. |
| **`src/app/(app)/new/`** | Submit flow: Repo URL / `.md` upload, optional JD text/`.txt`/`.pdf` + editable preview, *"Skip JD"* toggle, context toggles. |
| **`src/app/(app)/runs/[id]/`** | Live SSE progress checklist → transforms into the **Tabbed Dossier Explorer** once `completed`. |
| **`src/app/(app)/settings/`** | Account settings, billing/credits history, *"Delete My Data"* button. |
| **`src/components/ui/`** | Base `shadcn/ui` primitives (`button`, `card`, `tabs`, `dialog`, `accordion`, etc.). |
| **`src/components/layout/`** | Shared navbar, app sidebar, footer, privacy reassurance banner. |
| **`src/components/new-run/`** | Forms & uploaders used on `/new` (`RepoInput`, `JdUploader`, `JdPreviewEditor`, `RunOptions`). |
| **`src/components/dossier/`** | Display pieces for `/runs/[id]` (`ExecutiveBrief`, `ModuleCard`, `RoadmapStep`, `AlignmentTable`, `QuestionAccordion`, `MermaidViewer`, sanitized `MarkdownViewer`, `FeedbackButtons`). |
| **`src/hooks/`** | Custom React hooks: `useRunStream.ts` (SSE + auto-reconnect), `useCredits.ts`. |
| **`src/lib/`** | `api.ts` (typed fetch wrapper to NestJS), `supabase.ts` (browser auth client), `utils.ts` (existing helper). |
| **`src/types/`** | TypeScript interfaces matching `contracts/report.schema.json` & `stage_event.schema.json`. |

---

## 6. Inside `test/` (Cross-Service Tests & AI Evals)

| Folder | What Goes Inside |
| :--- | :--- |
| **`fixtures/`** | Tiny synthetic test repos (JS/TS, Python, secret-leak repo, empty repo, malicious Zip-Slip) + sample JDs (clean, multi-column PDF, scanned PDF, prompt-injection JD). |
| **`evals/`** | **Golden Eval Suite** hitting real LLMs on 6–10 diverse repos + 4–5 JDs, checking **0% fake paths**, schema pass rate, Mermaid validity, and USD cost/run. |
| **`e2e/`** | *(M8)* `Playwright` browser tests driving full user journeys across `client/` + `server/` + `ai/`. |
| **`load/`** | *(M8)* `k6` scripts simulating traffic spikes, 200+ concurrent SSE streams, and double-click floods. |

---

## 3 Golden Boundary Rules to Remember
1. **If it touches Postgres → it lives in `server/`.** (Never inside `ai/` or `client/`!)
2. **If it reads code, PDFs, or calls an LLM → it lives in `ai/core/`.** (Keep `ai/app/` razor-thin!)
3. **If two services share a JSON shape → define it in `contracts/`.** (Never guess field names!)
