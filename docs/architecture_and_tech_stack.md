# RepoDossier — Architecture & Tech Stack Blueprint

> **Status:** Planning & Understanding Phase (no code written yet)  
> **Architecture Locked:** **Option C — Two-Service Hybrid** (**NestJS** SaaS/REST API + **Python Engine** for AI pipeline, static analysis & PDF parsing)  
> **Database Locked:** **PostgreSQL (`JSONB`) + Redis + Object Storage (R2/S3)** — *no MongoDB*

---

## 1. Core Architectural Philosophy

Six rules keep **RepoDossier** accurate, affordable, fast, and maintainable:

1. **Right runtime for each job (2 services, not 3+).** **NestJS** owns the SaaS product backend (REST APIs, auth, billing, credits, teams, SSE). **Python** owns the entire heavy processing engine (cloning, AST/graphs, PDF extraction, LLM DAG, verification, Markdown rendering). PDF parsing lives as a **module inside the Python service**, never as a separate microservice.
2. **Deterministic first, AI second.** File indexing, AST parsing, dependency graphing, PDF extraction, secret scanning, and path verification happen in **plain code** — never waste LLM tokens on tasks code does better.
3. **Structured DAG, not chatty agents.** Specialist LLM stages communicate through **strict Pydantic JSON schemas**, never loose prose.
4. **Canonical JSON state, Markdown last.** Generate verified JSON first; render `00..06.md` files, Mermaid diagrams, and the web UI from that single source of truth.
5. **Single source of truth for data.** **PostgreSQL** (with `JSONB`) handles all relational and semi-structured data in ACID transactions; large files live in **Object Storage (R2/S3)**; ephemeral queues/events live in **Redis**.
6. **Never execute user code.** 100% static analysis on ephemeral clones that are deleted immediately after indexing.

---

## 2. High-Level System Architecture

```mermaid
flowchart LR
    subgraph Client["Client Layer"]
        Web["Next.js Web App\n(Tabs, Mermaid, ZIP Download)"]
        CLI["Optional Local CLI / BYOK\n(Future Open-Core)"]
    end

    subgraph NestSvc["Service 1: NestJS API Backend (TypeScript)"]
        API["NestJS REST API\n(Auth, Repos, JDs, Credits, Teams)"]
        SSE["SSE Gateway\n(Live Run Progress)"]
        Auth["GitHub App & OAuth\n(Fine-Grained Read-Only)"]
    end

    subgraph Bus["Messaging & Cache"]
        Redis["Redis\n(Redis Streams Queue + Pub/Sub Events)"]
    end

    subgraph PySvc["Service 2: Python Engine Service"]
        Preview["FastAPI Internal Endpoint\n(Fast Sync PDF Text Preview)"]
        Worker["Async Pipeline Worker\n(Clone, AST, Graph, PDF, AI DAG, Verifier)"]
        Sandbox["Ephemeral Temp Dir\n(Shallow Clone -> Index -> Delete)"]
    end

    subgraph AI["AI Providers"]
        Adapter["LLM Adapter (LiteLLM / SDKs)\n+ Retries + Cost Tracking"]
        FastModel["Fast / Cheap Model\n(Modules, JD Cleanup)"]
        StrongModel["Reasoning Model\n(Architecture, Roadmap, Q&A)"]
    end

    subgraph Data["Persistence Layer (No MongoDB)"]
        PG["PostgreSQL (+ JSONB)\n(Users, Credits, Snapshots, Runs, Metadata)"]
        Obj["Object Storage (R2 / S3 / MinIO)\n(PDFs, report.json, .md ZIP Bundles)"]
    end

    Web --> API
    Web <-->|"SSE Stream"| SSE
    API <--> Auth
    API --> PG
    API --> Obj
    API -->|"Sync HTTP (~300ms)"| Preview
    API -->|"Enqueue Job (Stream)"| Redis
    Redis -->|"Consume Job"| Worker
    CLI --> Worker
    Worker <--> Sandbox
    Worker --> Adapter
    Adapter --> FastModel
    Adapter --> StrongModel
    Worker --> PG
    Worker --> Obj
    Worker -->|"Stage Events (Pub/Sub)"| Redis
    Redis --> SSE
```

### How NestJS & Python Talk to Each Other
- **Fast synchronous actions (~200–500ms):** e.g., extracting text from an uploaded JD PDF so the user can review it before spending credits → NestJS calls a private internal HTTP endpoint on the Python service (`POST /internal/pdf/extract`).
- **Long-running analysis jobs (30–120s):** Never block HTTP!
  1. NestJS validates the request, checks/reserves credit in **PostgreSQL**, creates an `analysis_run` (`queued`), and pushes a job message to **Redis Streams**.
  2. NestJS immediately returns `{ jobId }` to the frontend, which opens an **SSE connection** (`GET /runs/:id/events`).
  3. The **Python Worker** pulls the job from Redis Streams, executes the full pipeline (cloning → indexing → PDF → LLM DAG → verifier → Markdown render), uploads artifacts to **R2/S3**, updates **PostgreSQL**, and publishes live stage events to **Redis Pub/Sub**.
  4. NestJS relays those events to the browser in real time (*"Indexing 142 files → Found 6 modules → Verifying citations → Mapping JD gaps"*).

> [!IMPORTANT]
> **Use Redis Streams (not raw BullMQ internals) across Node ↔ Python.** BullMQ stores JS-specific metadata in Redis that Python workers cannot safely parse directly. **Redis Streams** with consumer groups work natively, cleanly, and reliably in both `ioredis` (Node) and `redis-py` (Python) — with proper acknowledgments and retries. *(Keep BullMQ strictly for NestJS-only jobs like emails, cleanup cron, or webhook retries if needed.)*

---

## 3. Recommended Tech Stack (Layer by Layer)

| Layer | Recommended Choice | Why This Choice |
| :--- | :--- | :--- |
| **Product Backend (Service 1)** | **NestJS (TypeScript) + Zod / class-validator** | Clean modular architecture, DI, guards/RBAC, Stripe/Razorpay webhooks, team workspaces (B2B), GitHub App integration, and SSE streaming. |
| **ORM & Migrations (API)** | **Prisma** or **Drizzle** (PostgreSQL) | Type-safe queries shared cleanly with NestJS services, reliable SQL migrations. *(Pick one; Drizzle is lighter/faster, Prisma has great DX.)* |
| **AI & Analysis Engine (Service 2)** | **Python 3.12 + FastAPI (internal) + Pydantic v2** | One service housing static analysis, `networkx` graphs, **PDF parsing module**, LLM pipeline, verifier, and Markdown renderer. |
| **Repo Fetching** | **`git` CLI (`--depth 1 --single-branch`)** | Fast shallow clone, native commit-SHA lookup, supports `git log --author` for ownership weighting. |
| **Static Code Parsing** | **`tree-sitter`** | Language-agnostic AST extraction (JS/TS, Python, Go, Java, Rust, etc.) with **zero code execution**. |
| **Dependency & Order Graph** | **`networkx`** | Builds import/module graphs, ranks central files, detects cycles, computes **topological reading order**. |
| **Ignore & Filter Rules** | **`pathspec` + custom heuristics** | Honors `.gitignore` accurately while stripping lockfiles, `dist/`, `node_modules/`, binaries, minified assets. |
| **PDF Parsing Module** | **`PyMuPDF` (`fitz`)** (fallback: `pdfplumber` / OCR) | Lives **inside** the Python engine (`ingestion/pdf_parser.py`). Handles multi-column JD PDFs cleanly. |
| **Markdown Parsing** | **`mistune`** / heading-based AST splitter | Cleanly sections user-uploaded project `.md` docs without breaking on `#` inside code blocks. |
| **Secret Scanning** | **Regex + entropy rules (`detect-secrets` patterns)** | Redacts leaked API keys/tokens **before** any snippet reaches an LLM provider. |
| **LLM Orchestration** | **Direct SDKs / `LiteLLM` + `asyncio.gather` + `tenacity`** | Transparent DAG control, provider-agnostic model switching (Gemini / OpenAI / Anthropic / local Ollama), retries & timeouts. *(Avoid CrewAI/AutoGen for this pipeline.)* |
| **Cross-Service Messaging** | **Redis Streams + Redis Pub/Sub** | Language-agnostic job queue between NestJS and Python + live stage events for SSE. |
| **Primary Database** | **PostgreSQL (`JSONB`)** | Single ACID source of truth for relational tables **and** semi-structured JSON metadata (`jd_profile_json`, scores, config). **No MongoDB.** |
| **Blob / Artifact Storage** | **Cloudflare R2 / AWS S3** (MinIO locally) | Stores raw JD PDFs, full `verified_project.json`, `report.json`, and generated `.md` ZIP bundles cheaply. |
| **Frontend (v1)** | **Next.js (App Router) + TypeScript + Tailwind + shadcn/ui** | Fast DX, SEO-friendly landing pages, clean interactive dashboard. |
| **Markdown & Diagrams UI** | **`react-markdown` + `remark-gfm` + `mermaid` + `shiki`** | Renders tables, code blocks, and interactive architecture diagrams directly from outputs. |
| **Auth & Private Repos** | **Fine-grained GitHub App (read-only)** + Auth (Clerk / Auth.js / Supabase Auth) | Lets users grant access only to *selected* private repos rather than broad account-wide OAuth permissions. |
| **Payments** | **Stripe** (global) / **Razorpay** (India) | Handles both one-time Sprint Packs (Category 1) and recurring subscriptions (Category 2/3). |
| **Observability & Evals** | **`structlog` + Pino (Nest) + Langfuse + `pytest` Golden Eval Set** | Correlated `job_id` tracing across NestJS → Python, LLM token/cost tracking, and **0% hallucinated path** checks. |
| **Local Dev & Deployment** | **Docker Compose** (Vercel + Railway / Fly.io / Render for v1) | Reproducible local stack (`web`, `api`, `engine`, `postgres`, `redis`, `minio`). No Kubernetes needed early. |

---

## 4. Key Architectural Decision Records (ADRs)

| ID | Decision | Chosen Option | Rejected Option | Reasoning |
| :--- | :--- | :--- | :--- | :--- |
| **ADR-01** | Service split | **Two services: NestJS API + Python Engine** | Monolith in one lang *or* 3+ microservices (separate PDF svc) | Gives each runtime what it's best at without microservice bloat. PDF extraction is ~200ms and belongs inside Python. |
| **ADR-02** | Database strategy | **PostgreSQL (`JSONB`) + R2/S3 + Redis** | PostgreSQL **+** MongoDB dual-DB | Running both destroys cross-DB transactions (credits vs. run results), doubles ops, and gives nothing Postgres `JSONB` + R2 doesn't already solve. |
| **ADR-03** | Cross-service queue | **Redis Streams (job queue) + Pub/Sub (SSE)** | Sync HTTP for long runs / BullMQ read from Python | Prevents HTTP timeouts and avoids brittle coupling to JS-only BullMQ internals. |
| **ADR-04** | Orchestration style | **Deterministic DAG + bounded LLM nodes** | Open-ended multi-agent debate | Cuts cost 3–5×, cuts latency, avoids "telephone game" hallucinations, keeps runs debuggable. |
| **ADR-05** | Intermediate format | **Strict JSON (Pydantic) → template-rendered `.md`** | LLMs directly emitting Markdown | Keeps `.md` files and web UI tabs consistent; enables deterministic path/citation verification. |
| **ADR-06** | Code inspection | **Pure static analysis (`tree-sitter` + graph)** | Running repo code / installing deps | Executing arbitrary user repos introduces severe RCE/supply-chain risk. |
| **ADR-07** | Snapshot caching | **Cache Mode A by `(repo_url, commit_sha, pipeline_version)`** | Re-analyze repo for every JD | Testing 5 JDs on 1 repo triggers **1** expensive repo analysis + **5** cheap JD comparisons. |
| **ADR-08** | Model allocation | **Two-tier routing (fast model + reasoning model)** | Single flagship model everywhere | Parallel module extraction excels on cheap models; roadmap, gap mapping & Q&A deserve reasoning models. |
| **ADR-09** | Repo persistence | **Ephemeral clone, delete right after indexing** | Persisting cloned repos | Stronger privacy, lower storage costs, minimal breach blast radius. |
| **ADR-10** | Module boundaries | **Vertical slices (entry-point + import graph)** | Grouping by folder (`controllers/`, `models/`) | Users learn *features* ("Auth", "Payments"), not arbitrary folder names. |
| **ADR-11** | Private repo auth | **Fine-grained GitHub App (read-only)** | Broad `repo` OAuth scope | Higher developer trust for private repos (Category 1B / 2B / 2C). |
| **ADR-12** | Perspective model | **One `verified_project.json`, multiple output personas** | Separate pipelines per audience | Candidate, Onboarding, and B2B Interviewer modes share ~85% of the engine; only Stage 2B/3 framing flips. |

---

## 5. Conceptual Data Model (PostgreSQL + R2/S3)

> **Rule:** PostgreSQL owns IDs, relationships, billing, status, and small queryable `JSONB` payloads. **Object Storage (R2/S3)** owns PDFs, full JSON reports, and `.md` ZIPs (referenced via `*_uri` columns).

```mermaid
erDiagram
    USER ||--o{ REPO_SOURCE : connects
    USER ||--o{ JD_DOCUMENT : uploads
    USER ||--o{ ANALYSIS_RUN : triggers
    USER ||--o{ CREDIT_LEDGER : has

    REPO_SOURCE ||--o{ PROJECT_SNAPSHOT : produces
    PROJECT_SNAPSHOT ||--o{ ANALYSIS_RUN : powers
    JD_DOCUMENT ||--o{ ANALYSIS_RUN : optionally_guides
    ANALYSIS_RUN ||--o{ OUTPUT_BUNDLE : renders

    USER {
        uuid id
        string email
        string tier
        string perspective_default
    }
    REPO_SOURCE {
        uuid id
        string source_type "github | zip | md_only"
        string repo_url
        bool is_private
    }
    PROJECT_SNAPSHOT {
        uuid id
        string commit_sha "or md content hash"
        string pipeline_version
        string source_fidelity "repo | markdown_only"
        string inventory_uri "R2/S3 path"
        string verified_project_uri "R2/S3 path"
        jsonb summary_stats "file count, module count, langs"
        timestamp created_at
    }
    JD_DOCUMENT {
        uuid id
        string input_type "text | txt | pdf"
        string raw_uri "R2/S3 path"
        jsonb jd_profile_json "normalized skills, seniority"
    }
    ANALYSIS_RUN {
        uuid id
        string mode "mode_a | mode_b_candidate | mode_b_interviewer"
        string status "queued | indexing | analyzing | verifying | done | failed"
        jsonb match_scores "small queryable summary"
        int total_tokens
        float estimated_cost_usd
        int duration_ms
    }
    OUTPUT_BUNDLE {
        uuid id
        string report_json_uri "R2/S3 path"
        string md_zip_uri "R2/S3 path"
        bool is_watermarked
        timestamp expires_at
    }
    CREDIT_LEDGER {
        uuid id
        int delta
        string reason
        timestamp created_at
    }
```

**Notice who writes what (clear ownership):**
- **NestJS owns:** `USER`, `CREDIT_LEDGER`, `REPO_SOURCE`, `JD_DOCUMENT` creation, `ANALYSIS_RUN` creation (`queued`).
- **Python Engine owns:** writing `PROJECT_SNAPSHOT`, updating `ANALYSIS_RUN` execution status/metrics, populating `jd_profile_json`, and creating `OUTPUT_BUNDLE` records/uploads *(either via scoped DB write access OR by publishing completion payload back to NestJS — pick one clean contract before coding)*.

---

## 6. Conceptual Repository Structure (Future Code Layout)

> *(Not created yet — reference layout for when coding begins.)*

```text
RepoDossier/
├── docs/                           # Product, consumerbase, architecture docs
├── apps/
│   ├── web/                        # Next.js frontend (v1)
│   └── api/                        # Service 1: NestJS REST API, Auth, Billing, SSE, Streams Producer
│       └── src/
│           ├── auth/
│           ├── repos/
│           ├── jds/
│           ├── runs/               # Creates jobs, SSE endpoint, reads Postgres + R2
│           ├── credits/            # Stripe / Razorpay + ledger
│           └── teams/              # Future B2B / Mentor workspaces
├── services/
│   └── engine/                     # Service 2: Python AI + Analysis + PDF Service
│       ├── app/
│       │   ├── main.py             # Internal FastAPI server (PDF preview, health)
│       │   └── worker.py           # Redis Streams async worker entrypoint
│       ├── core/                   # Pure reusable pipeline (can also back a local CLI)
│       │   ├── ingestion/          # Safe clone, filters, secret redaction, pdf_parser.py, md_parser.py
│       │   ├── static_analysis/    # tree-sitter AST, manifests, networkx graph
│       │   ├── schemas/            # Canonical Pydantic models
│       │   ├── agents/             # Cartographer, Decomposer, Roadmap, JD, Alignment, Coach
│       │   ├── verifier/           # Deterministic path, line-range & dependency checker
│       │   ├── llm/                # Provider-agnostic adapter, tier router, cost tracker
│       │   └── renderer/           # Templates -> 00..06.md + Mermaid + ZIP
│       └── cli.py                  # Optional Phase 0 / BYOK local CLI
├── evals/                          # Golden test repos, JDs, path-hallucination & quality checks
├── docker-compose.yml              # web, api (Nest), engine (Python), postgres, redis, minio
└── README.md
```

---

## 7. Security, Privacy & Prompt-Injection Posture

- **Zero code execution:** Never run package managers, build scripts, or tests from cloned repos.
- **Internal network isolation:** The Python Engine's FastAPI port (`/internal/*`) is **never exposed publicly** — only NestJS can reach it over the private network / shared service secret.
- **Anti-SSRF URL validation:** Validate git URLs strictly; block localhost, link-local (`169.254.169.254`), and private RFC-1918 IP ranges.
- **Zip-bomb & resource limits:** Max clone size, max file count, max file bytes, clone timeout, and container CPU/memory limits on the Python worker.
- **Secret redaction before LLM calls:** Ignore `.env` files completely; mask API keys, private keys, JWT secrets, and high-entropy tokens before snippets leave the server.
- **Prompt-injection isolation:** Wrap READMEs, code comments, commit messages, and JD text as **untrusted data** inside explicit delimiters — never as system instructions.
- **Retention tiers:**
  - *Standard:* Delete raw clone immediately after Stage 1; auto-expire generated bundles per tier policy or on user click ("Delete now").
  - *Zero-Retention (Senior / B2B):* No persistent storage of uploaded docs or snapshots beyond the active session; use zero-training API agreements.

---

## 8. Cost, Latency & Scaling Reality Check

| Pipeline Stage | Service | Typical Time | Token Cost | Main Bottleneck & Fix |
| :--- | :--- | :--- | :--- | :--- |
| PDF Preview Extract | Python (sync module) | 0.2–0.8s | Zero | Large scanned PDFs → page cap + OCR only on demand |
| Clone & Filter | Python Worker | 2–10s | Zero | Disk/network spikes → shallow clone + strict caps + tmpfs |
| AST + Graph Index | Python Worker | 1–5s | Zero | Giant monorepos → file-count cap + rank top N central files |
| Agent 1: Cartographer | Python Worker | 4–8s | Low–Med | Prompt bloat → send tree + manifests + top symbols only |
| Agent 2: Modules (parallel) | Python Worker | 10–30s | **Highest** | LLM rate limits → fast cheap model + semaphore + token cap |
| Agent 3: Roadmap | Python Worker | 6–12s | Medium | Context bloat → pass verified module JSON + graph edges only |
| Verifier Gate | Python Worker | <1s | Zero | False flags → normalize relative paths before rejecting |
| Agents 4–6: JD & Q&A | Python Worker | 15–35s | Medium | Fluff JDs → strip boilerplate first; cap questions per tier |
| Render, ZIP & Upload | Python Worker | <1s | Zero | Pure deterministic templates → upload straight to R2/S3 |

---

## 9. Decisions to Confirm Right Before Coding Starts

1. **NestJS DB layer:** **Prisma** or **Drizzle** for PostgreSQL?
2. **NestJS ↔ Python completion contract:** Should Python write results directly to Postgres (shared schema) **or** push a completion event on Redis Streams so **only NestJS writes to Postgres**? *(Tip: "Only NestJS writes to Postgres, Python writes blobs to R2 and emits events on Redis" keeps DB ownership super clean — zero duplicate ORM/models!)*
3. **First 2–3 languages for deep `tree-sitter` support** (recommended: **JS/TS + Python**, then Go/Java).
4. **LLM providers** for the adapter (e.g., Gemini / OpenAI / Anthropic via `LiteLLM`).
5. **Payment gateway priority:** Stripe (global), Razorpay (India), or Lemon Squeezy / Paddle (MoR).
