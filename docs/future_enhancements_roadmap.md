# RepoDossier — Future Elevations & Post-MVP Roadmap

> **Status:** Post-MVP Planning (build *after* core Auth → Repo/JD Pipeline → Verifier → Output → Payments works smoothly)  
> **Companion docs:** [consumerbase.md](file:///D:/Anubhaw/Projects/RepoDossier/consumerbase.md) · [product_and_architecture_plan.md](file:///D:/Anubhaw/Projects/RepoDossier/product_and_architecture_plan.md) · [architecture_and_tech_stack.md](file:///D:/Anubhaw/Projects/RepoDossier/architecture_and_tech_stack.md) · [ai_llm_and_pipeline.md](file:///D:/Anubhaw/Projects/RepoDossier/ai_llm_and_pipeline.md)  
> **Purpose:** Honestly evaluate your post-MVP ideas (**keep / refine / discard**), add the strongest high-leverage upgrades that compound **RepoDossier's moat**, and sequence them cleanly so you never derail v1.

---

## 1. Honest Verdict on Your Two Ideas

| Your Idea | Verdict | Why & How to Refine It |
| :--- | :--- | :--- |
| **1. Resume enhancement + templates + LaTeX code tailored to JD** | **KEEP (Refined — Narrow Scope)** | **Do NOT build a generic Canva/Overleaf resume builder** (crowded commodity, huge distraction). **DO build "Code-Verified Resume Bullets + Safe `.tex` Export":** RepoDossier is uniquely positioned because it *actually read the code*. Generate honest, evidence-backed project bullets tailored to the JD (with `[INSERT YOUR METRIC]` placeholders instead of fake percentages!), auto-slot the top projects into **1–2 clean, ATS-friendly LaTeX templates** (`.tex` download — zero risky server-side raw LaTeX compilation unless strictly sandboxed with `-no-shell-escape`). |
| **2. Handling multiple repos at once** | **STRONG KEEP (Flagship v2 Feature)** | One of the **highest-value moats** you can build. Real developers rarely satisfy an entire JD with 1 repo. Reuse your cached `PROJECT_SNAPSHOT` per repo, then run **one lightweight Portfolio Aggregator** across 3–5 verified repo summaries — unlocking **Portfolio → 1 JD Ranking** (candidates), **Best-Projects-For-Resume selection** (directly feeds Idea 1!), and later **Multi-Repo Microservice Stitching** (agencies/teams). |

> [!TIP]
> **Notice how Idea 1 + Idea 2 connect into a killer workflow:**  
> *Connect 4 GitHub repos + Upload 1 JD → RepoDossier picks the **2 strongest repos**, generates **verified JD-tailored LaTeX resume bullets**, outputs the **Interview Dossier**, and runs a **Mock Interview** on those exact 2 projects.*  
> That is a cohesive end-to-end story no generic AI resume site or doc generator can copy easily!

---

## 2. Prioritized Elevation Roadmap

```mermaid
flowchart LR
    V1["v1 Live Core\n(Auth, Single Repo/MD,\nJD Mode A/B, Credits)"]
    E1["Wave 1: Candidate Moat\n(Multi-Repo Ranker, Git Author\nWeighting, Verified Resume .tex)"]
    E2["Wave 2: High Engagement\n(Interactive Mock Interviewer,\nGap-Closure Project Plan, Exports)"]
    E3["Wave 3: Recurring & B2B\n(Interviewer Mode, Diff Re-Sync,\nCohort Batch, Shareable Cards)"]
    E4["Wave 4: Ecosystem\n(BYOK CLI, Cross-Repo System\nStitcher, IDE / PR Plugin)"]

    V1 --> E1 --> E2 --> E3 --> E4
```

---

## 3. Wave 1 — Highest-ROI Upgrades *(Months 1–3 Post-Launch)*

All three plug directly into your existing `PROJECT_SNAPSHOT` cache with minimal backend churn.

### 1. Multi-Repo Portfolio → 1 JD Ranker *(Your Idea #2 — Candidate Mode)*
- **What it does:** User connects 2–5 repos + 1 JD. RepoDossier scores coverage *across the portfolio* and answers:
  - *"Lead your interview with **Repo A** and **Repo C** — skip Repo B for this role."*
  - *"Combined coverage: 6 Direct · 2 Transferable · 1 Missing (Kubernetes)."*
- **How it fits our architecture:** Runs normal Mode A once per repo (cached by `commit_sha`), then adds **1 new LLM stage (`PortfolioAggregator`)** reading only the compact `verified_project.json` summaries + `jd_profile.json` — fast and cheap!
- **Monetization:** Unlocked inside **Job-Hunt Pro Pack / Credits** (higher margin than single-repo runs!).

### 2. Code-Verified Resume Bullets & ATS LaTeX Export *(Your Idea #1 — Refined)*
- **What it does:** Generates **2–4 honest, impact-oriented bullets per selected project**, phrased to match the JD's terminology — citing the exact module/feature that justifies each claim. Exports a clean **`.tex` snippet or full 1-page ATS LaTeX template** (Overleaf-ready!).
- **Strict honesty rules:**
  - Never invent fake numbers (*"reduced latency by 45%"*) — insert `[add metric: e.g., req/s or % saved]` instead.
  - Pair every bullet with a tiny internal tooltip/comment showing the verified file backing it (so the candidate can *defend every single line on their resume*!).
- **Security caution:** Ship downloadable `.tex` first (Overleaf-compatible). If you later add live PDF preview, compile inside an isolated container with `pdflatex -no-shell-escape`, memory/CPU/timeout limits, and **never** accept arbitrary raw LaTeX preambles from users.
- **Monetization:** **Do NOT force a standalone monthly subscription** just for resume tweaks (high churn). Bundle as a **Pro Pack / Resume Add-on Credit** (e.g., \$5–\$10 extra or included in Pro Sprint Pack).

### 3. Git Authorship / Contribution Weighting
- **What it does:** For team/group repos (huge for students & mid-level devs), optionally filter/weight modules using `git log --author` commits so RepoDossier prioritizes code **the candidate personally wrote**.
- **Why it matters:** Instantly separates *verified ownership* from embarrassing interview moments (*"Actually my teammate wrote that module..."*).
- **Monetization:** Paid tier feature + core signal for future B2B Interviewer Mode.

---

## 4. Wave 2 — Deeper Value & Habit Loops

### 4. Interactive Mock Interviewer *(Grounded in Repo Code)*
- **What it does:** Multi-turn live interview chat (and voice later!) where the AI acts as the hiring engineer — asking **one question at a time**, drilling deeper on weak answers, citing actual files from `verified_project.json`, and returning a scored **Post-Interview Feedback Sheet**.
- **Architecture note:** Reuses `verified_project.json` + `jd_profile.json` + `alignment_matrix.json`. Uses WebSockets (or streaming POST) + `pgvector` *only* if fetching snippets on huge repos.
- **Monetization:** Credit-based sessions (e.g., 1 mock interview = X credits) — natural repeat usage!

### 5. "Close the Gap" Upgrade Spec *(Actionable Engineering Roadmap)*
- **What it does:** Instead of stopping at *"Missing: caching & rate limiting"*, generates a **concrete 1-weekend upgrade plan tailored to their exact repo**: which module to touch, what files to add, trade-offs to mention, and how to turn the JD gap into a real PR.
- **Why it's killer:** Turns RepoDossier from *passive prep* into *measurable skill & portfolio improvement*.

### 6. High-Value Native Exports
- **VS Code CodeTour (`.tours`)** — opens the reading roadmap *inside* VS Code, clicking file-to-file step by step!
- **Obsidian-linked Markdown Vault** — `[[wikilinks]]` between modules, files, and interview questions.
- **Polished PDF Executive Brief** — clean printable report for interview morning or client meetings (Freelancer/Agency tier).
- **Notion 1-click export** — popular with students & job seekers.

---

## 5. Wave 3 — High-ARPU B2B & Recurring Retention

### 7. Flipped B2B Interviewer & Take-Home Reviewer Mode
- **What it does:** Companies upload a candidate's GitHub URL / take-home repo + JD → get a **5-minute Interviewer Brief**, ownership/originality signals, verified rubric, and *"Strong vs. Weak answer"* cues.
- **Why it matters:** Highest willingness to pay (`consumerbase.md` Category 3) while reusing ~85% of the existing engine!

### 8. Incremental Diff Re-Analysis ("Keep Dossier Fresh")
- **What it does:** GitHub App webhook notices new commits merged to `main` → re-analyzes **only the changed modules** and updates the onboarding roadmap & risks.
- **Why it matters:** Turns RepoDossier into a **recurring monthly subscription** for Category 2 (Onboarding Devs, Agencies, Maintainers)!

### 9. Cohort / Placement Cell Batch Mode
- **What it does:** Bootcamp or university uploads 1 campus-placement JD + 100 student repos → generates individual dossiers + aggregate cohort readiness heatmap (no shaming — highlights common curriculum gaps!).
- **Monetization:** High-ticket per-semester / per-cohort licensing.

### 10. Opt-In Shareable "Verified Repo Dossier" Card *(Viral Growth Loop)*
- **What it does:** Users optionally publish a clean read-only summary page (architecture diagram, stack, module breakdown, verified commit summary) linked in their GitHub `README.md`, LinkedIn, or resume.
- **Bonus:** Zero ad spend — every shared card carries *"Generated with RepoDossier"*. *(Strictly opt-in, public repos only!)*

---

## 6. Wave 4 — Ecosystem & Moat Expansion

### 11. Multi-Repo Cross-Service System Stitcher *(Your Idea #2 — Team/Agency Mode)*
- **What it does:** Ingest `frontend` + `backend` + `worker` + `infra` repos together, match HTTP endpoints / queue topics / shared schemas across repos, and draw **one unified system diagram + cross-repo reading order**.
- **Why Wave 4:** Much harder than Portfolio Ranker — tackle only *after* single-repo + portfolio ranking prove rock solid.

### 12. Open-Core Local BYOK CLI (`repodossier-cli`)
- **What it does:** Free local CLI wrapping `services/engine/core/` with Bring-Your-Own-Key — zero code leaves the developer's machine directly to RepoDossier servers.
- **Why it pays off:** Massive trust boost on Hacker News/Reddit/GitHub → drives enterprise & paid hosted SaaS adoption.

### 13. IDE Extension & GitHub PR Explainer Bot
- Lightweight VS Code / JetBrains panel for Onboarding Mode + optional PR review bot summarizing *which functional module* a PR touches and risk areas.

---

## 7. Ideas to Explicitly *DISCARD* (Protect Your Focus!)

Being disciplined about what **not** to build keeps RepoDossier sharp:

| Idea to Avoid | Why to Discard It |
| :--- | :--- |
| **Generic drag-and-drop resume builder (Canva-style)** | Commodity red ocean; kills engineering focus and adds zero code-grounded moat. Stick strictly to *verified project bullets + 1–2 clean ATS LaTeX templates.* |
| **Compiling arbitrary user-uploaded LaTeX on your servers** | High security risk (RCE via shell-escape / file reads) & heavy TeX Live Docker images. Output `.tex` code safely instead (or heavily sandboxed fixed templates only). |
| **LeetCode / DSA algorithm prep inside RepoDossier** | Completely different product, huge incumbent competition (NeetCode, LeetCode), dilutes your brand. |
| **Auto-apply job spam bot** | Floods recruiters with junk — **destroys brand trust** right when you want to sell B2B Interviewer Mode later! |
| **Autonomous coding agent that edits repos** | Puts you head-to-head with Cursor, Copilot, and Claude Code — wrong fight. |
| **Custom fine-tuned / self-hosted LLM before real scale** | Expensive distraction; your moat is static analysis + verification + product workflow. |

---

## 8. How Your Ideas Map to Monetization

| Feature | Best Packaging | Why It Fits |
| :--- | :--- | :--- |
| Multi-Repo Portfolio → 1 JD | **Job-Hunt Pro Pack** (or multi-credit bundle) | High immediate job-hunt value, episodic demand |
| Code-Verified Resume Bullets + `.tex` | **Included in Pro Pack / small credit add-on** | Natural upsell right after seeing `04_jd_alignment.md`! |
| Git Authorship Filter | **Pro Pack & B2B Interviewer** | Solves real team-repo anxiety |
| Interactive Mock Interviewer | **Credit-based sessions** | Direct variable LLM cost → variable pricing keeps margins safe |
| Incremental Diff Re-Analysis | **Monthly Subscription (Dev Pro / Agency)** | True recurring ongoing value |
| Flipped Interviewer & Batch Mode | **B2B Seat / Cohort License** | Company/school budgets, highest ARPU |
