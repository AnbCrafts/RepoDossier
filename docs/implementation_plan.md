# RepoDossier — Implementation Plan, Learning Split & Progress Tracker

> **Schedule:** **3 hrs/day × 6 days/week = 18 hrs/week** *(1 buffer/rest day/week alongside your full-time job)*  
> **Target Timeline:** **12 weeks (~185 focused hours + ~30 hrs buffer)** to launch **RepoDossier v1**  
> **Living Document:** We update completion `%`, checkboxes, and the **Session Log** after every milestone!  
> **Companion docs:** [architecture_and_tech_stack.md](file:///D:/Anubhaw/Projects/RepoDossier/docs/architecture_and_tech_stack.md) · [ai_llm_and_pipeline.md](file:///D:/Anubhaw/Projects/RepoDossier/docs/ai_llm_and_pipeline.md) · [architectural_rules.md](file:///D:/Anubhaw/Projects/RepoDossier/docs/architectural_rules.md) · [issues_and_safeguards.md](file:///D:/Anubhaw/Projects/RepoDossier/docs/issues_and_safeguards.md) · [testing_and_eval_strategy.md](file:///D:/Anubhaw/Projects/RepoDossier/docs/testing_and_eval_strategy.md)

---

## 1. Overall Progress Dashboard

**Overall Completion:** `14%` (`[█░░░░░░░░░]`) — *M0 Complete! M1 at `80%` (`ast_extractor` DONE!).*

| Module | Name | Est. Hours | Target Week | Status | Completion |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **M0** | Foundation, Structure & Shared Contracts | 10 hrs | Week 1 | `Done` | `100%` |
| **M1** | Safe Ingestion, Static Indexer & PDF Parser (`ai/core/`) | 20 hrs | Weeks 1–2 | `In Progress` | `80%` |
| **M2** | LLM Adapter, Prompts & Mode A Pipeline (`ai/core/`) | 28 hrs | Weeks 3–4 | `Not Started` | `0%` |
| **M3** | Mode B (JD/Interview) & Golden Evals *(Phase 0 Done)* | 20 hrs | Week 5 | `Not Started` | `0%` |
| **M4** | Python Engine Service Wrapper (`ai/app/` — FastAPI + Redis Worker) | 15 hrs | Week 6 | `Not Started` | `0%` |
| **M5** | NestJS API Backend (`server/`), Prisma/Supabase & Auth | 28 hrs | Weeks 7–8 | `Not Started` | `0%` |
| **M6** | Async Orchestration, SSE Replay & Credit Ledger | 18 hrs | Week 9 | `Not Started` | `0%` |
| **M7** | Next.js 16 Web UI (`client/` — Progressive Disclosure Dashboard) | 28 hrs | Weeks 10–11 | `Not Started` | `0%` |
| **M8** | Payments, Hardening, Tests, Deploy & Launch | 18 hrs | Week 12 | `Not Started` | `0%` |
| **Total** | **RepoDossier v1 (Full Working Product)** | **185 hrs** | **~10–12 wks** | — | **`5%`** |

---

## 2. How We Split the Work (Protect Your Learning!)

To build **fast** *without* turning you into a passenger copy-pasting code you don't understand:

| Tag | Owner | What Goes Here |
| :--- | :--- | :--- |
| **`[YOU]`** | **You build (I guide/review)** | Core business logic, graph/AST flow, prompt design, state machines, credit transactions, Redis Streams wiring, debugging root causes, architectural choices. |
| **`[AI]`** | **I build (you inspect)** | Repetitive boilerplate, DTO/schema stubs after you agree on fields, sample test-fixture repos, Tailwind/CSS layout polish, Jinja2 templates, Docker Compose drafts, doc updates. |
| **`[BOTH]`** | **Pair build** | Tricky integrations (NestJS ↔ Python Streams, SSE reconnect replay, Verifier Gate, payment webhooks, security tests, eval analysis). |

**The 60-Second Interview Rule:** Before marking any module `100%`, you should be able to explain **how it works and why it's designed that way** in 60 seconds without reading the code. If not, we pause and unpack it!

---

## 3. Sustainable Daily 3-Hour Block (Alongside a Full-Time Job)

Working after a full day job breaks down when you waste the first 45 minutes deciding what to do. Stick to this rhythm:

| Time | Focus |
| :--- | :--- |
| **0:00 – 0:15** | Open last Session Log line, pick **1 tiny concrete goal** for today (no multi-tasking). |
| **0:15 – 2:20** | Deep build time (`[YOU]` logic first while brain is freshest; `[AI]` scaffolding/unblocking). |
| **2:20 – 2:50** | Test what you built, run checks, fix obvious bugs. |
| **2:50 – 3:00** | Commit working checkpoint + jot 1 line in Session Log (`Done / Next / Stuck`). |

*Rule:* Keep **1 day/week completely off** (or light catch-up only). Consistency over 12 weeks beats burning out in Week 3.

---

## 4. Detailed Modules & Milestones

### M0 — Foundation, Structure & Shared Contracts
- **Goal:** Clean monorepo layout, env files, core deps installed, and shared contracts locked between TS (`server/`) and Python (`ai/`).
- **Hours:** `10 hrs` (Week 1) · **Completion:** `100%`
- **Tasks:**
  - [x] `[YOU]` Finalize picks: **Prisma** (Supabase Postgres), **Next.js 16**, **NestJS 12 (Vitest)**, **Gemini API** (via `LiteLLM`), Tier-1 langs (**JS/TS + Python**).
  - [x] `[AI]` Create root `.gitignore` + `.env` / `.env.example` files across `server/`, `ai/`, `client/` (verified gitignored).
  - [x] `[AI]` Scaffold clean internal folder structure across `ai/`, `server/`, `client/`, `contracts/`, and `test/` (43 dirs).
  - [x] `[AI]` Author 4 shared JSON Schemas in `contracts/` (`job_request`, `stage_event`, `job_result`, `report`) + `README.md`.
  - [x] `[YOU]` Install all remaining `ai/` pipeline packages (`94` locked lines in `ai/requirements.txt` — `tree-sitter 0.27`, `tree-sitter-language-pack 2.3`, `networkx 3.7`, `pathspec 1.1`, `pymupdf 2.3`, `mistune 3.4`, `litellm 1.116`, `tenacity`, `jinja2`, `structlog`, `boto3`, `jsonschema`, `pytest`, `respx`, `ruff`). **All Python 3.14 wheels installed cleanly!**
  - [x] `[YOU]` Commit moved `docs/`, `.gitignore`, `contracts/`, and scaffolded `ai/`, `server/`, `client/`, `test/` to GitHub `main`.
  - [ ] `[BOTH]` *(Deferred to M4)* Add `docker-compose.yml` for local Redis + MinIO (Postgres is already hosted on Supabase!).
- **Milestone 0 Done When:** `ai/` deps install cleanly, M0 is committed to GitHub, and shared JSON Schemas exist in `contracts/`.

---

### M1 — Safe Ingestion, Static Repo Indexer & PDF Parser (`services/engine/core/`)
- **Goal:** Turn any public GitHub URL, `.md` file, or JD PDF into clean, secret-free, structured ground-truth data — **zero LLM calls yet!**
- **Hours:** `20 hrs` (Weeks 1–2) · **Completion:** `80%`
- **Tasks:**
  - [x] `[AI]` Define canonical `ai/core/schemas/inventory.py` Pydantic models (`FileEntry`, `Dependency`, `SymbolInfo`, `ImportEdge`, `MarkdownSection`, `RepoInventory`).
  - [x] `[YOU]` Build safe shallow `git clone` (`shell=False`, `--depth 1`, `--no-recurse-submodules`, size/timeout caps, `try...finally` cleanup) + anti-SSRF URL validator (`repo_fetcher.py`) + 18 attack/reliability unit tests passing!
  - [x] `[YOU]` Implement `.gitignore`-aware filter (`pathspec`) + hard ignores (lockfiles, binaries, `node_modules`, large files) + file line numbering helper (`file_filter.py`) + unit tests passing!
  - [x] `[YOU]` Build secret redactor (drop `.env*`, mask regex + high-entropy keys → `[REDACTED_SECRET]`) (`secret_redactor.py`) + unit tests passing!
  - [x] `[BOTH]` Write manifest parsers (`package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Dockerfile`) + unit tests passing!
  - [x] `[YOU]` Integrate `tree-sitter` (JS/TS + Python) extracting symbols/imports/routes + graceful fallback for unsupported langs (`ast_extractor.py`) + unit tests passing!
  - [ ] `[YOU]` Build `networkx` directed import graph, central-file ranking, cycle detection & topological ordering hint.
  - [x] `[AI]` Add `ingestion/pdf_parser.py` (`PyMuPDF`, `is_scanned_warning`, edge stripping, caps) + `ingestion/md_parser.py` (`mistune` AST splitter) + unit tests (`test_doc_parsers.py`).
  - [ ] `[AI]` Create tiny unit-test fixture repos (TS, Python, secret-leak repo, Zip-Slip test) + `pytest` suite (`U1–U4`, `U8`, `S2–S3`).
  - [ ] `[YOU]` Wire thin `cli.py inspect <repo-or-md>` outputting `repo_inventory.json`.
- **Milestone 1 Done When:** `cli.py inspect` runs on 3 real GitHub repos + 1 multi-column PDF JD and outputs accurate, secret-free `repo_inventory.json` & clean extracted JD text (with temp clone deleted!).

---

### M2 — LLM Adapter, Prompts & Mode A Pipeline (`services/engine/core/`)
- **Goal:** Complete the core codebase-analysis brain (Skip JD mode) with strict JSON outputs and **0% hallucinated paths**.
- **Hours:** `28 hrs` (Weeks 3–4) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[YOU]` Design canonical Pydantic schemas (`ArchitectureSummary`, `ModuleAnalysis`, `Roadmap`, `VerifiedProject`).
  - [ ] `[BOTH]` Build provider-agnostic `llm/` adapter (`LiteLLM`/SDKs), 2-tier model config (`LLM_FAST_MODEL`, `LLM_STRONG_MODEL`), retries (`tenacity`), timeout, semaphore, token & USD cost logger.
  - [ ] `[YOU]` Implement token budgeter + AST skeleton compressor (large files → imports + signatures + key handlers).
  - [ ] `[YOU]` Write versioned prompt files (`prompts/v1/`): Cartographer, Module Decomposer, Roadmap Architect (with `<untrusted_data>` injection framing!).
  - [ ] `[YOU]` Wire Stage 5 Cartographer + **Sanity Gate** (fallback to `networkx` clusters if <70% valid paths).
  - [ ] `[YOU]` Wire Stage 6 parallel Module Decomposer (`asyncio.wait_for` + `return_exceptions=True` for partial failure!).
  - [ ] `[YOU]` Wire Stage 7 Roadmap Architect (dependency-ordered learning path + flow traces).
  - [ ] `[YOU]` Build **Stage 8 Deterministic Verifier Gate** (checks paths, line bounds, declared deps; max 1 retry!).
  - [ ] `[AI]` Build deterministic Mermaid generator (from graph JSON) + Jinja2 templates rendering `00_executive_brief.md` → `03_learning_roadmap.md` + `report.json`.
  - [ ] `[AI]` Write mocked LLM fault unit tests (`U5–U7`, `U9`, `T1–T2`, `T5–T8`, `F1–F2`).
- **Milestone 2 Done When:** Running `cli.py analyze <repo>` produces a crisp, verified `00..03.md` dossier + valid Mermaid diagram with **0 invalid file paths** and logged token cost!

---

### M3 — Mode B (JD Alignment, Q&A) & Golden Eval Suite *(Phase 0 Complete!)*
- **Goal:** Complete JD comparison & interview prep, verify quality across diverse real repos, and **gut-check with real humans before writing web UI!**
- **Hours:** `20 hrs` (Week 5) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[YOU]` Define Pydantic schemas (`JDProfile`, `AlignmentMatrix`, `InterviewPack`, `PrepGuide`) with `evidence_type` (`observed | inferred | missing_in_source`).
  - [ ] `[YOU]` Implement Stage 9 JD Analyst (strips fluff, extracts underlying engineering concepts & seniority).
  - [ ] `[YOU]` Implement Stage 10 Alignment Strategist (`Direct | Transferable | Partial | Missing` + citations) — supports `perspective: candidate | interviewer` config flag!
  - [ ] `[YOU]` Implement Stage 11 Interview Coach (4 tiers grounded in real code) + time-boxed Prep Guide + `markdown_only` honesty rules.
  - [ ] `[AI]` Build Jinja2 templates for `04_jd_alignment.md`, `05_interview_questions.md`, `06_prep_guide.md` + ZIP packager.
  - [ ] `[BOTH]` Assemble `evals/golden_set/` (6 diverse repos + 1 `.md`-only + 4 JDs) + automated eval script (`A1–A12`: 0% bad paths, schema validity, Mermaid validity, cost/run report).
  - [ ] `[YOU]` Run real evals, refine weak prompts, record real USD cost per Small/Med/Large repo!
  - [ ] `[YOU]` **Validation Checkpoint:** Share dossiers on 3 real repos with 2–3 friends/devs — collect blunt feedback before starting M4.
- **Milestone 3 Done When:** **Phase 0 is 100% real.** CLI produces verified `00..06.md` bundles for both repos and `.md` inputs, cost per run is measured, and real users confirm the output beats casual ChatGPT prompting!

---

### M4 — Python Engine Service Wrapper (FastAPI + Redis Streams Worker)
- **Goal:** Wrap pure `core/` inside the internal Python Engine microservice (no business logic, no Postgres writes!).
- **Hours:** `15 hrs` (Week 6) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[YOU]` Build internal FastAPI server (`app/main.py`): `/health` + `POST /internal/pdf/extract` protected by HMAC/internal shared secret.
  - [ ] `[YOU]` Build `app/worker.py`: consumes `runs:jobs` via **Redis Streams** (`XREADGROUP`), `XAUTOCLAIM` recovery, `max_delivery_count = 2` → `runs:dlq`.
  - [ ] `[YOU]` Implement R2/MinIO uploader (predictable key layout from `architectural_rules.md`) + **Mode A snapshot checkpointing** right after Stage 8.
  - [ ] `[YOU]` Publish live `stage_event` updates (`Redis Pub/Sub`) + `completed`/`failed` result events + startup `/tmp/repodossier/` janitor.
  - [ ] `[AI]` Write `services/engine/Dockerfile` (non-root user, resource-aware) + integration tests (`C2`, `C8`, `F4–F5`).
- **Milestone 4 Done When:** Dropping a `job_request` JSON onto Redis runs the entire pipeline end-to-end, emits live stage events, uploads `dossier.zip` to MinIO, and cleans `/tmp` cleanly!

---

### M5 — NestJS Product API, PostgreSQL Schema & Auth
- **Goal:** Build Service 1 — clean SaaS backend owning **100% of PostgreSQL** (`JSONB`), Auth, Uploads, and Security Guards.
- **Hours:** `28 hrs` (Weeks 7–8) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[AI]` Scaffold NestJS modular structure (`auth`, `users`, `repos`, `jds`, `runs`, `credits`, `storage`, `common`) + Pino logger w/ secret redaction.
  - [ ] `[YOU]` Design & migrate PostgreSQL schema (Prisma/Drizzle): `users`, `repo_sources`, `project_snapshots`, `jd_documents`, `analysis_runs`, `output_bundles`, `credit_ledger`, `feedback`.
  - [ ] `[YOU]` Implement Auth (GitHub OAuth + email/Google) + JWT/session guards + **IDOR ownership guards** on every resource.
  - [ ] `[YOU]` Build `repos/` & `jds/` upload/validation endpoints (anti-SSRF URL validation, PDF size/page limits, R2 upload, sync proxy call to Python `/internal/pdf/extract`).
  - [ ] `[AI]` Add DTO validation (`Zod` / `class-validator`), rate limiting (`Throttler` + Redis), global exception filter, and `run_id` correlation middleware.
  - [ ] `[AI]` Write NestJS unit & security tests (`U10`, `S1`, `S7`).
- **Milestone 5 Done When:** Authenticated users can validate repos, upload PDF JDs & see editable text preview, and every endpoint enforces auth, limits, and clean errors.

---

### M6 — Async Orchestration, SSE Streaming & Credit Ledger
- **Goal:** Connect NestJS ↔ Redis Streams ↔ Python securely with atomic credits, crash recovery, and live reconnectable progress!
- **Hours:** `18 hrs` (Week 9) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[YOU]` Implement `analysis_run` strict one-way state machine + duplicate-submit **idempotency lock** (double-click returns same `run_id`).
  - [ ] `[YOU]` Build **Reserve → Commit / Auto-Refund** atomic credit ledger (Postgres transaction + negative-balance guard).
  - [ ] `[YOU]` Build **snapshot cache lookup** (`repo_url + commit_sha + pipeline_version`): cache hit skips Mode A and dispatches Mode B directly!
  - [ ] `[BOTH]` Implement NestJS Redis consumer handling `completed`/`failed` events (single DB writer!) + updating `PROJECT_SNAPSHOT` & `OUTPUT_BUNDLE`.
  - [ ] `[YOU]` Build **SSE Gateway** (`GET /runs/:id/events`): replays current state from Postgres/Redis first, streams Pub/Sub live updates, sends 15s `: ping` heartbeats.
  - [ ] `[YOU]` Add orphan sweeper cron (auto-fails stuck jobs past TTL & refunds credits) + presigned R2 download URLs + **"Delete Run / Delete Data"** endpoint.
  - [ ] `[AI]` Integration tests (`C3–C5`, `C7`, `P7`).
- **Milestone 6 Done When:** Entire backend works seamlessly via API client — including killing the Python worker mid-run and verifying auto-refund + refresh replay!

---

### M7 — Next.js Web UI (Progressive Disclosure Dashboard)
- **Goal:** A crisp, calm, developer-trusted frontend that feels **10× simpler and cleaner** than pasting into ChatGPT.
- **Hours:** `28 hrs` (Weeks 10–11) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[AI]` Scaffold Next.js App Router + Tailwind + `shadcn/ui` shell + typed API client + Auth session hook.
  - [ ] `[YOU]` Build **New Dossier Flow**: Repo URL / `.md` upload → optional JD (paste / `.txt` / `.pdf` + editable preview) → *"Skip JD"* toggle → quick context toggles (Solo/Team, Round).
  - [ ] `[YOU]` Build **Live SSE Progress Screen**: real checklist (*Cloning → Indexing → Modules 3/6 → Verifying → Done*), clean error/refund state, auto-reconnect on refresh.
  - [ ] `[BOTH]` Build **Tabbed Dossier Explorer**:
    - Overview (`00_executive_brief.md` + interactive strict-mode Mermaid diagram + *"Top 5 Things to Know First"*)
    - Modules (`02_modules_catalog.md` cards + citations + `observed/inferred` badges)
    - Reading Roadmap (`03_learning_roadmap.md` step checklist)
    - JD Match (`04_jd_alignment.md` honest counts — no fake `%`!)
    - Interview Q&A & Prep (`05` + `06` collapsible tiers + citations)
  - [ ] `[AI]` Safe Markdown rendering (`react-markdown` + `rehype-sanitize` + `shiki`) + strict Mermaid (`securityLevel: 'strict'` + fallback table on error).
  - [ ] `[AI]` Dashboard History page, ZIP download button, **Delete Run** confirmation, 👍/👎 feedback widget, mobile/responsive polish, clear privacy reassurance copy.
- **Milestone 7 Done When:** A new user signs in, runs Mode A and Mode B from start to finish in the browser, refreshes mid-run without losing state, and downloads the full `.md` ZIP cleanly!

---

### M8 — Payments, Security Hardening, Load Testing & v1 Launch
- **Goal:** Turn the working app into a safe, revenue-ready, publicly deployed **RepoDossier v1**!
- **Hours:** `18 hrs` (Week 12) · **Completion:** `0%`
- **Tasks:**
  - [ ] `[YOU]` Integrate Stripe / Razorpay checkout for **Student / Pro Sprint Packs** + **Free vs. Paid gating** (watermark, limits, PDF JD) + **idempotent webhook** (`UNIQUE payment_event_id`).
  - [ ] `[AI]` Write `Playwright` E2E flows (`E1–E7`) + security attack checks (`S1–S9`, `gitleaks`, `bandit`, `npm audit`, `pip-audit`).
  - [ ] `[BOTH]` Run `k6` baseline load & SSE fan-out checks (`P1–P3`, `P5`, `P7`) + worker 50-job soak check (`P6`).
  - [ ] `[YOU]` Set R2 bucket lifecycle TTL rules, global daily LLM spend circuit breaker, **paid no-training LLM API keys**, and structured monitoring/alerts.
  - [ ] `[YOU]` Deploy: Next.js → **Vercel**; NestJS + Python Engine + Postgres + Redis → **Railway / Fly.io / Render** (Python on private internal network only!).
  - [ ] `[YOU]` **Launch Week:** Run the **1-Week Validation Script** from [why_repodossier_wins.md](file:///D:/Anubhaw/Projects/RepoDossier/docs/why_repodossier_wins.md) with **10 job-seekers + 2–3 interviewers**!
- **Milestone 8 Done When:** **RepoDossier v1 is LIVE in production**, handles real paid/free runs safely, deletes clones & honors refunds, and real users are testing it!

---

## 5. How We Update This File Together

After every meaningful session or milestone:
1. Flip finished checkboxes `[ ]` → `[x]`.
2. Recalculate each module's `%` (`completed tasks / total tasks`, rounded to nearest 5%) and **Overall Completion %**.
3. Update status: `Not Started` → `In Progress` → `Blocked` → `Done`.
4. Add a concise line to the **Session Log** below.

---

## 6. Session Log

| Date | Module | Hours | What Shipped / Learned | Next Session Goal |
| :--- | :---: | :---: | :--- | :--- |
| 2026-12-30 | Plan | — | All planning docs moved to `docs/`; created `implementation_plan.md` | Start **M0**: lock picks, init services, scaffold layout |
| 2026-12-30 | M0 | — | Initialized `client/` (Next 16), `server/` (Nest 12 + Prisma), `ai/` (venv + FastAPI); root `.gitignore`; `.env`/`.env.example`; scaffolded 43 folders; created 4 `contracts/*.schema.json` files | `[YOU]` install remaining `ai/` packages + commit M0 |
| 2026-12-30 | M0 | — | Installed all `ai/` pipeline deps (`94` locked in `requirements.txt`, Python 3.14 wheels clean!); reviewed `contracts/` + `ajv`/`jsonschema` | `[YOU]` commit & push M0 → start **M1** |
| 2026-12-30 | M0 → M1 | — | M0 committed! Added `folder_structure_guide.md`, `schemas/inventory.py`, `ingestion/pdf_parser.py`, `ingestion/md_parser.py`, and `tests/test_doc_parsers.py` | `[YOU]` build `repo_fetcher.py` (safe `git clone` + anti-SSRF) & `file_filter.py` |
| 2026-12-31 | M1 | — | Typed `ingestion/repo_fetcher.py` (fixed 4 import typos during review), added `test_repo_fetcher.py` (**24/24 pytest passing**) | `[YOU]` type `secret_redactor.py` & `file_filter.py` |
| 2026-12-31 | M1 | — | Typed `ingestion/secret_redactor.py` (**zero typos!**), added `test_secret_redactor.py` | `[YOU]` type `file_filter.py` → finish `ingestion/`! |
| 2026-12-31 | M1 | — | Completed `ingestion/file_filter.py` + `test_file_filter.py` (**entire `ingestion/` package DONE!**) | `[BOTH]` build `static_analysis/manifest_parser.py` |
| 2027-01-01 | M1 | — | Pushed ingestion layer; reviewed `manifest_parser.py` (**zero typos!**) + added `test_manifest_parser.py` | `[YOU]` type `ast_extractor.py` (`tree-sitter`) & `graph_builder.py` (`networkx`) |
| 2027-01-01 | M1 | — | Completed `static_analysis/ast_extractor.py` (`tree-sitter`) + `test_ast_extractor.py` | `[YOU]` type `graph_builder.py` (`networkx`) + wire `cli.py inspect`! |
