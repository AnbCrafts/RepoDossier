# Consumer Base & Free vs. Paid Service Matrix

> **Purpose:** Define *who* this platform serves, how each user type differs in need and willingness to pay, and exactly which services belong in **Free** vs. **Paid** at every category and level — without over-complicating the core engine.

> [!NOTE]
> **One Engine, Multiple Hats:** Every segment below uses the exact same core pipeline (Repo/MD Analysis → Modules → Roadmap → Optional JD Alignment & Q&A). What changes across tiers is **depth, repo limits, privacy, perspective (candidate vs. interviewer), multi-repo scope, and workflow features.**
>
> Pricing numbers shown below are **illustrative ranges** to validate with real users, not final prices.

---

## Quick Map of Consumer Categories

| # | Category | Primary Mode | Usage Pattern | Buying Model | Rollout Priority |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Job-Seeking Developers** | Mode B (Repo + JD) | Episodic (during job hunt) | One-time Sprint Pack / Credits | **P0 — Launch First** |
| **2** | **Codebase Explorers & Onboarding Devs** | Mode A (Repo only) | Recurring (every new repo) | Monthly Pro / Per-Repo Pass | **P1 — Build Alongside** |
| **3** | **Hiring Managers & Technical Interviewers** | Mode B (Flipped perspective) | Continuous while hiring | B2B Team / Per-Candidate Credits | **P2 — High-Revenue Expansion** |
| **4** | **Colleges, Bootcamps & Career Coaches** | Mode A + B (Bulk) | Seasonal / Cohort-based | Cohort / Seat Licensing | **P2/P3 — Distribution Channel** |
| **5** | **Self-Learners & Hackathon Builders** | Mode A (mostly) | Occasional / Burst | Free + Light Credit Add-on | **P1 — Organic Growth Funnel** |

---

## Category 1: Job-Seeking Developers *(Beachhead — P0)*

People preparing for technical, project-deep-dive, or system-design interviews using their own projects.

### Level 1A: Students, Freshers & Bootcamp Grads (0–1 yr)
- **Context:** College capstone, tutorial-extended, or hackathon repos. Often unsure how their code actually hangs together or what a real interviewer cares about.
- **Core Goal:** *"Help me explain my project confidently and pass my first technical round."*
- **Free Services:**
  - Analyze **1–2 public GitHub repos/month** (small/medium size limit, e.g., up to ~100 source files) or **1 project `.md` file**.
  - Mode A core output: `00_executive_brief.md` + simplified project summary + top-level module list + basic reading order.
  - Mode B preview: **1 JD comparison/month** (pasted text or `.txt`), showing high-level skill alignment + **5–8 foundational interview questions** (architecture & warm-up tier).
  - View results in browser + basic Markdown download (watermarked footer).
- **Paid Services (*Student / Fresher Sprint Pack*, e.g., one-time \$5–\$9 for 30 days):**
  - Higher limits (e.g., 5–10 repos, larger file limits, **private GitHub repos** via read-only OAuth).
  - **JD PDF upload** + unlimited (or generous, e.g., 15–20) JD comparisons against analyzed repos.
  - Full question bank (Warm-up + Code Deep-Dive + basic Trade-offs) with **exact file/line citations** and structured **answer skeletons**.
  - **Gap Bridge Guide:** plain-English explanations connecting missing JD concepts to what they *did* build.
  - Clean, unwatermarked full `.md` bundle + ZIP export (Obsidian/Notion ready).

### Level 1B: Early-to-Mid Developers (1–5 yrs) & Career Switchers
- **Context:** Real production or serious side projects; applying across roles (e.g., Frontend → Full-stack, Node → Python/Go). Time-poor and sensitive to generic fluff.
- **Core Goal:** *"Show me where an interviewer will poke holes, how to translate my stack to this JD, and what to revise in 2 hours."*
- **Free Services:**
  - Same core public-repo sandbox (1–2 public repos/month, 1 pasted JD comparison preview).
  - High-level gap summary ("Direct Match / Partial / Missing" counts) + sample deep-dive questions from 1 module.
- **Paid Services (*Job-Hunt Pro Pack*, e.g., one-time \$15–\$25 for 30 days or credit bundle):**
  - Private repos + larger/multi-service repos + commit-SHA caching (re-run new JDs cheaply).
  - **Concept-level transferable mapping** (e.g., mapping Express middleware/JWT patterns to FastAPI/OAuth expectations).
  - **Git author / contribution filtering:** focus interview prep specifically on modules *the user actually wrote* (essential for team repos).
  - Full tiered Q&A including **Scaling, Failure Modes, Debugging & Security Probes** grounded in real files.
  - **Time-boxed Prep Guide** (e.g., "2-hour crash plan" vs. "3-day deep prep") prioritized by JD importance.
  - **Multi-repo → 1 JD selector *(v2)*:** compare 3–5 portfolio repos and rank which project best proves each JD requirement.
  - **Interactive Mock Interviewer *(v2)*:** live Q&A grilling against your actual repo files with feedback.

### Level 1C: Senior / Staff Engineers (5+ yrs) & System-Design Focused
- **Context:** Usually interviewing on architecture, trade-offs, reliability, and leadership impact rather than basic syntax. Often bring **`.md` architecture docs / case studies** because real work code is proprietary!
- **Core Goal:** *"Stress-test my architecture story and uncover blind spots before a staff/principal loop."*
- **Free Services:**
  - 1 `.md` architecture/case-study analysis or 1 public repo overview.
  - Sample trade-off questions + basic JD alignment snapshot.
- **Paid Services (*Senior / Architecture Pack*, e.g., \$25–\$39 one-time or credits):**
  - Deep `.md`-native **Architecture Probing Mode** (detects unstated assumptions: eviction, idempotency, failure recovery, SLA/SLOs, data consistency).
  - Trade-off & ADR-style prep sheet (*"Decision → Alternative rejected → Failure mode → What you'd change at 100× scale"*).
  - **Zero-retention / privacy mode** (immediate deletion post-run, no persistence) or BYOK/local CLI option for sensitive docs.
  - Tailored **STAR / behavioral hooks** mapped to JD seniority signals.

---

## Category 2: Codebase Explorers & Onboarding Devs *(Recurring — P1)*

Users who **skip the JD completely** and want fast, reliable mastery of how a codebase works.

### Level 2A: Open-Source Contributors & Curious Learners
- **Context:** Wanting to make a first PR or study how a famous open-source repo is architected.
- **Core Goal:** *"Tell me where to start reading and which files own Feature X."*
- **Free Services:**
  - Analyze public OSS repos (standard size cap, cached popular repos free to browse).
  - Full `00_executive_brief.md` + high-level architecture diagram + basic module list.
  - Starter reading path (first 5–8 files to open).
- **Paid Services (*Explorer Monthly*, e.g., \$8–\$12/mo, or micro per-repo credits):**
  - Large repo support (higher file/token budgets).
  - **Full vertical-slice module catalog** (every module's stack, files, symbols, internal/external dependencies).
  - Complete **topological reading roadmap** with step-by-step runtime flow traces (*route → service → DB → response*).
  - **Contribution Starter Map *(v2)*:** suggests lower-risk entry modules, test patterns, and conventions for first PRs.
  - Exportable **VS Code CodeTour (`.tours`)** / Obsidian-linked `.md` graph *(v2)*.

### Level 2B: New-Job Engineers (Joining a Company / Team)
- **Context:** First 30 days on a new codebase; often private repos with strict privacy expectations.
- **Core Goal:** *"Ramp up in days instead of weeks without bothering senior teammates for basic architecture maps."*
- **Free Services:**
  - Try the engine on public sample repos or a redacted `.md` overview (zero risk before connecting work code).
- **Paid Services (*Developer Pro*, e.g., \$15–\$25/mo, or BYOK local CLI):**
  - **Private repo access** (read-only OAuth) or **local/BYOK CLI** so proprietary code stays controlled.
  - Ephemeral processing with clear **no-training & auto-delete** guarantee.
  - Full architecture map, module catalog, risk/debt hotspots, and deep **flow walkthroughs**.
  - **Re-analysis on new commits / branch diff *(v2)*:** keep onboarding docs up to date as the repo evolves.
  - **Personal notes / progress tracking** along the reading roadmap (check off modules understood).

### Level 2C: Freelancers, Consultants & Dev Agencies
- **Context:** Repeatedly inheriting messy client codebases for audits, takeovers, bug fixes, or feature bids.
- **Core Goal:** *"Audit a client repo fast, estimate risk honestly, and hand them a clean technical summary."*
- **Free Services:**
  - 1 small public repo audit / sample report to evaluate output quality.
- **Paid Services (*Agency / Consultant Plan*, e.g., \$49–\$99/mo or per-audit packs):**
  - Unlimited private/ZIP uploads with larger codebase caps.
  - **Technical Handover & Risk Audit Report** (coupling hotspots, missing tests/docs, dependency sprawl, legacy markers).
  - **White-labeled / client-ready exports** (branded Markdown / PDF report without platform watermark).
  - Dedicated workspace history organized by client/project.
  - Priority processing queue & guaranteed retention controls.

---

## Category 3: Hiring Managers & Technical Interviewers *(Highest ARPU — P2)*

**Same pipeline, flipped perspective:** helps companies evaluate candidates instead of helping candidates pass.

### Level 3A: Solo Interviewers & Startup Founders / CTOs
- **Context:** Reviewing 5–20 candidate GitHub links or take-home repos per role with minimal time before each call.
- **Core Goal:** *"In 5 minutes, tell me what this candidate actually built and give me sharp questions to ask."*
- **Free Services:**
  - Try **1–2 candidate repo + JD evaluations/month** (public repos, basic interviewer summary).
  - Basic "What's in this repo" snapshot + 5 sample probing questions.
- **Paid Services (*Interviewer Pack*, e.g., \$29–\$49/mo or \$3–\$5 per candidate repo):**
  - **Interviewer-mode output:** every question includes *"What to listen for (Strong vs. Weak answer signals)"* grounded in exact code lines.
  - **JD-to-Repo Evidence Rubric:** structured scorecard showing verified coverage vs. unverified/missing claims.
  - **Authorship & Originality Signals:** commit history summary (solo vs. forked vs. bulk single-commit upload vs. contributor split).
  - **Take-home assignment reviewer:** check whether the submission actually covers key architectural/edge-case requirements.
  - Clean PDF/Markdown **Interview Brief** to open right next to the video call.

### Level 3B: Engineering Teams & Recruiting Pipelines
- **Context:** Multiple hiring managers, standardized loops, consistent scoring across candidates.
- **Core Goal:** *"Run fair, calibrated, repo-based technical interviews across the whole hiring panel."*
- **Free Services:**
  - Sandbox demo + sample calibrated rubric on a benchmark repo.
- **Paid Services (*Team / B2B Plan*, e.g., \$149–\$399/mo+ depending on seats/volume):**
  - Shared team workspaces, saved JD templates, and role-level calibration presets.
  - Standardized **scorecard exports** + shareable read-only links for interview panels.
  - Bulk candidate repo processing + ATS/GitHub integration hooks *(v2)*.
  - Enterprise privacy controls: **SSO, audit logs, zero-data-retention option, DPA / compliance posture**.

---

## Category 4: Colleges, Bootcamps & Career Coaches *(Distribution — P2/P3)*

Organizations preparing *groups* of developers at scale.

### Level 4A: 1:1 Career Coaches & Independent Mentors
- **Context:** Guiding 5–30 mentees through project reviews and mock interviews.
- **Core Goal:** *"Cut manual repo-reading time so I can spend live session time coaching."*
- **Free Services:**
  - Personal sandbox (same as Level 1A/1B free tier) + 1 mentee demo report.
- **Paid Services (*Mentor Plan*, e.g., \$29–\$59/mo):**
  - Multi-mentee workspace (separate folders per student + target JDs).
  - Both **Candidate View** (share with mentee) and **Coach View** (probing questions + rubric for mock sessions).
  - Editable/commentable `.md` exports and mentor-branded prep packs.

### Level 4B: Coding Bootcamps & University Placement Cells
- **Context:** 50–1,000+ students applying to similar placement drives and JD cohorts.
- **Core Goal:** *"Make sure every student understands their own project and can defend it against real placement JDs."*
- **Free Services:**
  - **Pilot evaluation** on 5–10 sample student repos against 1 target JD before committing.
- **Paid Services (*Cohort / Institutional License*, custom per-seat or per-semester pricing):**
  - Bulk student credit allocation + cohort dashboard (completion/readiness overview — without punishing honest gaps).
  - **Batch JD matching:** upload 1 campus recruiter's JD against an entire cohort's project summaries *(v2)*.
  - Placement workshop templates & white-labeled student prep guides.
  - Dedicated onboarding, billing/invoicing, and admin controls.

---

## Category 5: Self-Learners, Hackathon Builders & Maintainers *(Growth Funnel — P1)*

Lighter adjacent users who naturally discover the platform via shared outputs.

### Level 5A: Hackathon Builders & Project Authors (Documenting Their Own Work)
- **Context:** Just finished a hackathon or side project and need to understand/document it cleanly for judges, READMEs, or demo pitches.
- **Free Services:**
  - Mode A on public repo (small/medium): executive brief, stack list, module summary, and architecture Mermaid diagram (great for READMEs!).
- **Paid Services (*Pay-as-you-go Credits*):**
  - Larger repos, private repos, polished unwatermarked docs, and **Pitch / Judge Q&A mode** (similar to Mode B using hackathon criteria instead of a JD).

---

## Explicitly *NOT* Our Target Consumers (Avoid Distraction)

| Non-Target Group | Why Not |
| :--- | :--- |
| **Developers wanting live code editing / debugging** | Already served better inside IDEs (Cursor, Copilot, etc.). |
| **Candidates focused only on DSA / LeetCode prep** | Our edge is *project, architecture, and JD-fit* interviews — not algorithm drills. |
| **Enterprise devs navigating their own familiar monorepo** | Low urgency to pay for onboarding docs they already live inside. |
| **Non-technical applicants with zero project artifacts** | Pipeline needs real code or a substantive technical `.md` project description to stay evidence-grounded. |

---

## Master Free vs. Paid Guardrail Summary

> [!TIP]
> **Golden rule of the Free Tier:** Give enough *accurate, genuinely useful* output that users trust the tool and share it — **never** cripple accuracy on Free. Paywall on **volume, privacy, depth, perspective, and convenience.**

| Capability | Free Tier | Paid Tiers |
| :--- | :--- | :--- |
| Public repo analysis (Mode A) | Yes (capped count & file size) | High limits / large repos |
| Project `.md` input | Yes (limited count) | Unlimited / deeper architecture probing |
| Private GitHub repos / ZIP uploads | No (or 1-time trial) | Yes (read-only OAuth / ephemeral delete) |
| Local BYOK CLI *(optional open-core)* | Free (user pays own LLM API) | Managed hosted UI, caching & PDFs paid |
| JD comparison (Mode B) | 1 pasted/txt JD preview | PDF upload + generous/unlimited comparisons |
| Module catalog & reading roadmap | Summary + starter order | Full vertical-slice catalog + traced flows |
| Interview questions | Foundational warm-up tier (5–8) | Full tiered bank (Deep-Dive, Scale, Gap Bridge) + file citations & answer skeletons |
| Git author / ownership weighting | No | Yes (Pro / Interviewer) |
| Multi-repo portfolio → 1 JD *(v2)* | No | Yes (Job-Hunt Pro / Team) |
| Interactive Mock Interviewer *(v2)* | 1 short demo | Full sessions (credits / Pro) |
| Interviewer rubric ("what to listen for") | Sample only | Yes (B2B / Mentor) |
| Exports | In-browser + watermarked `.md` | Clean unwatermarked `.md` bundle, ZIP, PDF, white-label (Agency/Team) |
| Privacy & compliance | Standard ephemeral deletion | Zero-retention mode, SSO, audit logs (B2B) |

---

## Recommended Rollout Sequence

1. **Phase 1 (Launch):** Focus messaging & UX almost entirely on **Category 1 (Job-Seeking Devs: 1A + 1B)** with **Category 2A / 5A** naturally benefiting from the free Mode A path.
2. **Phase 2 (Stabilize & Retain):** Add private repos, BYOK/zero-retention, and richer flow walkthroughs to unlock **Category 2B (Onboarding)** and **Category 2C (Freelancers/Agencies)**.
3. **Phase 3 (Scale Revenue):** Launch the flipped **Interviewer Mode** for **Category 3 (Hiring Managers / Teams)** and cohort tooling for **Category 4 (Mentors, Bootcamps & Colleges)**.
