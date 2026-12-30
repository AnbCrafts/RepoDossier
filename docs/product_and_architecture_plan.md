# Repo-to-Roadmap & Interview Prep: Refined Blueprint

> **Core Thesis:** Don't build a generic "chat with your repo" tool or a chatty autonomous agent swarm. Build a **deterministic-first, structured AI pipeline** that turns any codebase (or project `.md`) into two evidence-grounded outputs:
> 1. **A verified architectural onboarding pack** (functional modules, tech stack, dependency-ordered reading roadmap).
> 2. **An optional JD-aligned interview prep pack** (concept-level gap analysis, code-grounded questions, and a targeted prep guide).

---

## 1. Refining the Idea

Right now, your idea blends two distinct user needs. Separating them into **two clean operating modes** powered by one shared analysis engine makes the product far sharper and easier to build:

| Mode | Trigger | Core Question Answered | Primary Outputs |
| :--- | :--- | :--- | :--- |
| **Mode A — Understand & Onboard** | Repo (or `.md`) only — JD skipped | *"How does this project actually work, and in what exact order should I read it?"* | Project Analysis `.md`, Functional Modules Catalog `.md`, Reading Roadmap `.md`, Architecture Diagram |
| **Mode B — Interview Alignment** | Repo (or `.md`) + JD (text / `.txt` / `.pdf`) | *"How do I defend this project for THIS specific role, and what gaps should I prepare for?"* | Everything in Mode A **+** JD Alignment Matrix `.md`, Code-Grounded Question Bank `.md`, Interview Prep Guide `.md` |

### Key Refinements to Make It Stand Out
- **Anchor every claim in real code evidence.** Anyone can paste a JD into ChatGPT and get generic interview questions. The magic is *repo-specific grilling*: pointing at `auth/jwt.ts` and explaining *"You don't rotate refresh tokens here — expect a Senior Backend interviewer to probe session revocation."*
- **Separate Facts from Inferences.** Static code shows *what* exists, not *why* you chose it or *what you personally wrote*. Label outputs clearly: **Observed in code** vs. **Inferred trade-off** vs. **Unknown (confirm before interview)**.
- **Add an optional 20-second context intake** before Mode B runs:
  - *Your contribution:* Solo project / Whole team / Specific modules
  - *Target stage:* Recruiter screen / Deep technical / System design
  - *Goal:* Defend what's built / Identify how to upgrade it to fit the JD
- **Canonical JSON first, Markdown last.** Agents should exchange **strictly typed JSON objects**, never raw free-form Markdown. A pure template renderer converts verified JSON into crisp `.md` files at the end. This eliminates formatting drift and lets the web UI render interactive views from the exact same data.

---

## 2. Bottlenecks & Concrete Fixes

These are the 10 real failure modes that break AI codebase pipelines — and the exact fixes for each.

| # | Bottleneck | Why It Hurts | Concrete Fix |
| :--- | :--- | :--- | :--- |
| **1** | **Context window overload & token explosion** | Dumping an entire repo into an LLM fails on medium/large repos, misses cross-file links, and destroys unit economics. | Run a **deterministic pre-processor** first: shallow clone (`--depth 1`), ignore lockfiles/build/vendor/binary files, parse manifests (`package.json`, `pyproject.toml`, `go.mod`, `Dockerfile`), extract AST symbols (`tree-sitter`) + import graph, and rank central files. Feed LLMs **summaries + graph metadata + targeted snippets**, never raw dumps. |
| **2** | **Hallucinated files, APIs & tech stacks** | LLMs invent plausible paths (`src/services/auth.ts`) or claim Redis is used because it appeared in a comment or unused dependency. | Maintain a ground-truth `repo_inventory.json` (real paths, line counts, verified deps). Run a **deterministic verification gate** after analysis that validates every cited file path, symbol, and library against the inventory; strip, flag, or retry mismatches. Require `path:Lstart-Lend` citations. |
| **3** | **Multi-agent over-engineering ("telephone game")** | Letting 6–8 autonomous agents chat freely multiplies cost 5–10×, compounds errors at each handoff, and turns a 45-second job into a flaky 6-minute run. | Use a **structured DAG workflow**, not autonomous agent chat. Do parsing, graphing, PDF extraction, and verification in plain code. Use LLMs only at bounded judgment steps with **strict JSON schemas** (structured outputs) and parallel map-reduce for modules. |
| **4** | **Folder-based instead of functional modules** | Naive analyzers group by `controllers/`, `models/`, `utils/` — useless for understanding how features work or knowing where to start reading. | Cluster around **vertical slices** using entry-point detection (routes, CLI commands, pages) + import graph tracing (`route → controller → service → DB`). Build the reading roadmap in **topological dependency order**: Bootstrap/Config → Core Data Model → Primary User Flow → External Integrations → Infra/Deploy. |
| **5** | **Input asymmetry (full repo vs. `.md` file)** | A single `.md` project doc lacks file paths, dependencies, and real code. Running the same analyzer either leaves blank sections or fabricates code details. | Define one unified `ProjectProfile` schema with a `source_fidelity` field (`repo` \| `markdown_only`). For `.md` inputs, skip AST/graph stages, turn off file-level citation checks, and shift the Interview Coach toward **architecture probing & "missing detail" questions**. |
| **6** | **Noisy JD parsing (PDFs & HR fluff)** | Multi-column PDFs scramble text; JDs mix real engineering needs with boilerplate and inflated buzzwords ("10 yrs FastAPI"). | Use layout-aware PDF extraction (`pymupdf` / `pdfplumber`, OCR fallback only for scanned PDFs) and show extracted text for quick user confirmation. Add a **JD Normalizer** that strips HR fluff and outputs structured `must_haves`, `nice_to_haves`, `seniority`, `domain_signals`, and `core_responsibilities`. |
| **7** | **Keyword-only matching & ownership blind spots** | Saying "Repo uses Express, JD wants FastAPI → mismatch" misses transferable concepts (REST, auth, async I/O). Grilling a user on code a teammate wrote feels broken. | Match on **underlying engineering concepts**, not just library names, using 4 buckets: `Direct Match`, `Transferable`, `Partial`, `Missing`. For git repos, optionally parse `git log --author` to weight modules the user actually wrote. |
| **8** | **Security, secrets & prompt injection** | Untrusted repos can contain leaked `.env` secrets, prompt injections in `README.md` or comments, or malicious install scripts. | **Never execute repo code** (100% static analysis). Redact secrets via regex/entropy scanning before sending snippets to LLMs. Wrap repo text in strict data delimiters so instructions inside code/docs are ignored. Enforce clone size limits, timeouts, and URL validation (anti-SSRF). |
| **9** | **Output overload ("wall of Markdown")** | Dumping 5 massive `.md` files overwhelms users — nobody reads a 4,000-line AI report the night before an interview. | Use **progressive disclosure**: lead with a 1-page Executive Brief + visual Mermaid diagram + "Top 5 Things to Know First." Keep deep-dive `.md` files in clean downloadable tabs/ZIP bundles rather than one giant document. |
| **10** | **No evaluation loop** | Prompt tweaks silently degrade module accuracy, reading order, or citation integrity with no way to notice. | Create a golden eval set (6–10 diverse repos + 5 varied JDs + 1 `.md`-only case). Track automated metrics: **0% invalid file paths**, schema pass rate, entry-point coverage, token cost/run, and latency — plus a rubric check for roadmap & question quality. |

---

## 3. Pipeline Architecture

Think of this as **4 stages**: deterministic ingestion → bounded specialist LLM steps → deterministic verification → deterministic export.

```mermaid
flowchart TD
    subgraph In["Stage 0: Input & Validation"]
        I1["Repo URL / ZIP / Local Path"]
        I2["Project .md File"]
        I3["Optional JD (Text / .txt / .pdf)"]
        I4["Optional User Context (Role / Round)"]
    end

    subgraph Pre["Stage 1: Deterministic Pre-Processing (No LLM)"]
        P1["Safe Shallow Clone & Filters"]
        P2["Secret Redactor & Size Guards"]
        P3["Manifest, AST (tree-sitter) & Import Graph"]
        P4["Ground-Truth repo_inventory.json"]
        P5["Layout-Aware JD Text Extractor"]
    end

    subgraph Core["Stage 2A: Core Analysis Pipeline (JSON State)"]
        A1["Agent 1: Repo Cartographer\n(Stack, Architecture, Entry Points)"]
        A2["Agent 2: Module Decomposer\n(Parallel Vertical-Slice Analysis)"]
        A3["Agent 3: Roadmap Architect\n(Topological Reading Order & Flows)"]
        V1["Deterministic Verifier Gate\n(Check paths, deps, symbols)"]
    end

    subgraph JD["Stage 2B: Conditional JD Pipeline (Skipped if no JD)"]
        A4["Agent 4: JD Analyst\n(Normalized Skills & Seniority)"]
        A5["Agent 5: Alignment Strategist\n(Concept-Level Match & Gap Matrix)"]
        A6["Agent 6: Interview Coach\n(Tiered Questions + Prep Guide)"]
    end

    subgraph Out["Stage 3: Deterministic Export"]
        O1["Markdown Template Renderer\n(01..06 .md Bundle + Mermaid)"]
        O2["Interactive Web View & ZIP Download"]
    end

    I1 --> P1 --> P2 --> P3 --> P4
    I2 --> A1
    P4 --> A1 --> A2 --> A3 --> V1
    V1 -->|"Retry/Flag bad refs"| A2
    V1 --> O1
    I3 --> P5 --> A4
    I4 --> A5
    V1 --> A5
    A4 --> A5 --> A6 --> O1
    O1 --> O2
```

### Specialist Stage Responsibilities & Model Tiering

Using **different model sizes per stage** keeps latency low and unit costs small (cents per repo instead of dollars):

| Stage | LLM? | Responsibility | Output Artifact (JSON) | Recommended Tier |
| :--- | :--- | :--- | :--- | :--- |
| **Ingestion & Indexing** | No | Clone, ignore noise, redact secrets, parse manifests/AST/imports, extract JD PDF | `repo_inventory.json`, `raw_jd.txt` | Plain code |
| **Agent 1: Cartographer** | Yes | Identify architecture pattern, confirmed vs. optional tech stack, runtime entry points, key flows | `architecture_summary.json` | Strong / Mid |
| **Agent 2: Module Decomposer** | Yes (parallel) | Analyze each vertical-slice module: purpose, files, stack, key symbols, internal/external deps, risks | `modules[].json` | Fast / Cheap |
| **Agent 3: Roadmap Architect** | Yes | Sequence modules & files into optimal reading order, write step-by-step flow walkthroughs & "gotchas" | `roadmap.json` | Strong reasoning |
| **Verifier Gate** | No | Verify every cited file path, line range, and dependency exists in `repo_inventory.json` | `verified_project.json` | Plain code |
| **Agent 4: JD Analyst** | Yes | Strip boilerplate; extract `must_have`, `nice_to_have`, `seniority`, `responsibilities`, `domain` | `jd_profile.json` | Fast / Cheap |
| **Agent 5: Alignment Strategist** | Yes | Map `verified_project.json` ↔ `jd_profile.json` by **concepts**, score fit, isolate gaps & framing angles | `alignment_matrix.json` | Strong reasoning |
| **Agent 6: Interview Coach** | Yes | Generate tiered Q&A (Architecture → Code Deep-Dive → Trade-offs/Scale → Gap Bridge) + focused study plan | `interview_pack.json` | Strong reasoning |
| **Renderer & Exporter** | No | Render Markdown files, Mermaid diagrams, and UI JSON deterministically | `*.md` bundle + `report.json` | Plain code |

> [!TIP]
> **Cache by `(repo_commit_sha, prompt_version)`** for Mode A! If a user tests **5 different JDs** against the same GitHub repo, you only analyze the repo **once** and re-run only the cheap Stage 2B branch.

---

## 4. Concrete Output Bundle

Every generated file has one clear job and links back to the others:

```text
output-bundle/
├── 00_executive_brief.md       # 1-page TL;DR, architecture diagram, top 5 takeaways
├── 01_project_analysis.md      # Full stack, architecture pattern, data flow, strengths/risks
├── 02_modules_catalog.md       # Functional modules: purpose, files, tech used, dependencies
├── 03_learning_roadmap.md      # Ordered reading path ("Start here → Next → Edge cases")
├── 04_jd_alignment.md          # [Mode B] Direct / Transferable / Partial / Missing matrix
├── 05_interview_questions.md   # [Mode B] Tiered Q&A referencing exact files + answer skeletons
├── 06_prep_guide.md            # [Mode B] Time-boxed study plan + how to bridge JD gaps
└── report.json                 # Structured backing data for UI, re-exports, and integrations
```

### Question Tiers (What Makes `05_interview_questions.md` Genuinely Useful)
1. **Pitch & Architecture (Warm-up):** *"Walk me through this project in 90 seconds and why you split it into these services."*
2. **Code Deep-Dive (Evidence-backed):** *"In `path/to/file`, you chose X over Y. What happens if Z fails?"*
3. **Scaling & Trade-offs (Senior signal):** *"Which module becomes the bottleneck at 10× load, and what's your first fix?"*
4. **JD Gap Bridge (Role-specific):** *"This role asks for Kafka, which isn't here — explain how your current async pattern maps to event-driven design."*

---

## 5. Recommended Tech Stack (Pragmatic & Fast to Ship)

- **Pipeline Engine:** Python (`FastAPI` + `pydantic` for strict schemas + async background jobs via `ARQ`/Redis or lightweight task worker). Runs typically take 30–120s, so never block a synchronous HTTP request.
- **Static Analysis:** `tree-sitter` (supports JS/TS, Python, Go, Java, Rust cleanly) + manifest parsers (`tomllib`, `json`, simple regex fallbacks) + `networkx` for dependency graph & topological sorting.
- **Document Parsing:** `pymupdf` (`fitz`) or `pdfplumber` for JD PDFs.
- **Orchestration:** Direct LLM SDK calls with structured outputs + `asyncio.gather` for parallel module analysis. (You can use `LangGraph` if you want checkpointed retries, but **avoid heavy autonomous frameworks** like CrewAI/AutoGen for this — they add opacity without helping a structured DAG.)
- **Frontend (v1):** Next.js / React with SSE (Server-Sent Events) for live step-by-step progress, Mermaid renderer for diagrams, tabbed report viewer, and ZIP / Markdown export.
- **Storage & Infra:** Ephemeral temp dir per clone (auto-deleted immediately after indexing), Postgres/SQLite + object storage for generated bundles.

---

## 6. How It Becomes a Real Product

### Target Audience — Pick ONE Beachhead First

| Segment | Pain Urgency | Retention | Willingness to Pay | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **Job-seeking developers & students** | **Very high** (upcoming interview) | Episodic (during job hunt) | Medium (one-time packs) | **Best beachhead (v1)** — viral sharing & clear ROI |
| **Devs onboarding to repos / OSS** | Medium | High (recurring) | Medium | Natural Mode A expansion |
| **Hiring managers / tech interviewers** | High (save eng time screening) | High | **High (B2B SaaS)** | Best long-term monetization (v2) |

### Why Users Pick This Over ChatGPT / DeepWiki
- **ChatGPT / Claude web:** Manual copy-pasting, misses cross-file relationships, hallucinates paths, no structured reading order.
- **Repo-doc tools (e.g., DeepWiki):** Great for *documentation*, zero awareness of *job descriptions, interview rubrics, or concept gaps*.
- **Your wedge:** *Verified codebase map + concept-level JD matching + role-specific interview preparation* packaged as clean, portable Markdown (works in Obsidian, Notion, GitHub, or browser).

### Monetization Fit
Because job hunting is **episodic**, recurring monthly subscriptions face immediate churn. Match pricing to user behavior:
- **Free Tier:** 1–2 public repos/month (capped file count) to prove value instantly.
- **Interview Sprint Pack (One-time, e.g., \$9–\$19):** 30-day access, private repos, unlimited JD comparisons against analyzed repos, full `.md`/ZIP exports.
- **Open-Core CLI (optional growth engine):** Free local CLI supporting Bring-Your-Own-Key (BYOK) builds massive developer trust and solves privacy concerns; monetize the hosted web app (UI, caching, private OAuth, PDF handling, saved history).
- **B2B Team Tier (v2):** Upload a candidate's repo + your JD → generate a calibrated technical interview rubric for the interviewer panel.

---

## 7. Phased Build Roadmap

| Phase | Timeline | Goal | Scope |
| :--- | :--- | :--- | :--- |
| **Phase 0: Proof & Evals** | Week 1 | Validate output quality before building UI | Python CLI script, local/public repo + pasted JD, support TS/JS & Python manifests, dump `00..06.md`. Build 6-repo golden test set + path verifier. |
| **Phase 1: MVP** | Weeks 2–3 | First end-to-end usable version | Add `.md`-only input, PDF JD parser, optional "Skip JD" toggle, model tiering, secret redaction, basic single-page web UI with live pipeline status & ZIP download. |
| **Phase 2: Real Product (v1)** | Weeks 4–8 | Turn into polished, shareable product | Interactive dashboard (Overview / Modules / Roadmap / JD Match / Prep), Mermaid diagrams, GitHub OAuth for private repos, commit-SHA caching, Interview Sprint Pack checkout. |
| **Phase 3: Moat & Expansion (v2)** | Month 3+ | High-value differentiators | **Multi-repo portfolio → 1 JD** (*"Which project best proves this skill?"*), `git blame`/author weighting, **interactive mock interviewer** grounded in repo code, VS Code CodeTour export, B2B Interviewer Mode. |

---

## 8. Key Decisions to Lock Down Before Coding

1. **First delivery format:** Start with a **CLI tool** (fastest validation + zero UI drag) or a **minimal web app**?
2. **Primary languages for v0:** Pick 2–3 ecosystems first (e.g., JS/TS + Python) so `tree-sitter` and manifest parsers stay rock-solid.
3. **LLM strategy:** Hosted API (pay-per-pack), local/BYOK (zero API liability), or both?
4. **First audience:** Optimize UX copy and outputs primarily for **candidates preparing for interviews** (Mode B default) or **developers understanding unfamiliar repos** (Mode A default)?
