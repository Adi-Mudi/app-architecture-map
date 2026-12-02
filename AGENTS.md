# AGENTS.md — Architecture Flow (Learning Project)

## Purpose

This project teaches industrial IT standards for building web and Android applications.
The agent acts as a teacher: lesson mode with checkpoints, one topic at a time.

## Project rules

1. **Ten phase folders, one home per phase, no HTML outside them.** Content lives in `Workshop/<phase>/` — exactly ten folders: `overview/`, `folders/`, `design/`, `database/`, `requirements/`, `implementation/`, `testing/`, `review/`, `release/`, `maintenance/`. Nine folders hold exactly one file (`<phase>/<phase>.html`). `design/` holds ten files — one per Design secondary tab: `overview.html`, `frontend.html`, `contract.html`, `backend.html`, `sysarch.html`, `secdesign.html`, `intdesign.html`, `depdesign.html`, `nfdesign.html`, `obsdesign.html`. `database/` holds `database.html` — all Database sections in one file (Input Gate + Path A + Path B live inside it). Total = 19 HTML files. Never create HTML outside these folders. Cross-file navigation = the primary row (`href="../<phase>/<phase>.html"`); secondary rows either open sibling files (Design) or switch sections inside the phase file (all others).
2. **Version on every change.** The header version inside every phase file (e.g. `2.5.70`) bumps on every edit: patch digit for content/position changes. Update all ten files' version spans together.
3. **Commit message format:** `v{version} - {what changed}` — version detail plus a bullet list of changes.
4a. **Direct updates, no plan docs.** Teaching edits go straight into the HTML files — no plan or report documents required for routine content work. If something is wrong, revert that change. The agent is teaching; the file is the lesson.
4. **Tab moves are position-only.** Reordering tabs touches nav button order only. Content edits inside tabs need separate user approval.
5. **Nav = primary row (9 links) + secondary rows.** Primary row in EVERY file: Overview, Folders, Design, Requirements, Implementation, Testing, Review, Release, Maintenance — nine links. **Database is NOT a primary link** — it belongs under Design (reached: Design → Design's secondary row → Database). Design's secondary row (Detail): Overview · Front End · Contract · Database · Back End · System Architecture · Security Design · Integration Design · Deployment Design · Non-functional Design · Observability Design — cross-file links to `design/*.html` and `database/database.html`. Every other phase file has its own secondary row (first button "Overview" shows the phase landing card; the rest switch sections inside that file). `requirements.html` has a third row (Handoff, Handoff Checklist, Domain Model, Traceability, Glossary, Issues & Gate, User Docs) shown when a `docs-*` section is active. Each detail tab has exactly one phase file home.
6. **One home per artifact.** Content lives in exactly one tab; other tabs link by pointer, never copy. Checklist definitions live once; instances carry only their filled records.

## Structure

```
Workshop/
├── overview/overview.html            ├── requirements/requirements.html
├── folders/folders.html              ├── implementation/implementation.html
├── design/                           ├── testing/testing.html
│   ├── overview.html                 ├── review/review.html
│   ├── frontend.html                 ├── release/release.html
│   ├── contract.html                 └── maintenance/maintenance.html
│   ├── backend.html
│   ├── sysarch.html                  (10 folders · 19 HTML files total)
│   ├── secdesign.html
│   ├── intdesign.html                Design = 10 files (one per secondary tab)
│   ├── depdesign.html                Database = 1 file (all sections inside)
│   ├── nfdesign.html                 other 8 = 1 file each
│   └── obsdesign.html
└── database/database.html
```

- `.IDE_Plans/` — drafts, plans, reports (born-JSON per global rules)
- Branches: `development` (integration), `learning` (active study work)

## Canonical sequence (the one methodology)

**Name:** upfront design + iterative delivery — RUP/DAD mapping: Inception → Elaboration → Construction → Transition (also called Water-Scrum-Fall / stage-gate + iterative). Not pure waterfall, not pure agile. Source: OpenStax/Pressman SDLC, Thoughtworks Iteration 0, Disciplined Agile, ISO 29119, stage-gate.

```
1. INITIAL REQUIREMENTS (once)     — what/for whom, scope, scale, legal, stakeholders
2. FOUNDATIONS (once, derived)     — Security · Test Plan · NFR · Interface · Constraints · Glossary
3. COMPLETE ALL DESIGN (once)      — FE ✓ → Contract ✓ → DB ✓ → BE ✓ (each locked; RUP = Elaboration)
4. HANDOFF (once)                  — Feature Inventory → Component Inventory → Feature-Comp Map
5. FEATURE LOOP (per feature):
   a. Feature Spec (inputs = designs + inventories + foundations)
   b. Handoff Checklist → spec APPROVED
   c. Issue → Build: Contract → DB → BE → FE
   d. Test → Review → Commit
   e. Update RTM → Verified → next feature ↺
6. PER RELEASE                     — User Docs → Staging → Go/No-Go → Deploy → Watch
7. MAINTENANCE                     — Monitor · Incidents · Patches · Backups
```

- Design iteration happens INSIDE step 3, never inside step 5.
- Animated copy lives in `Workshop/overview.html` (Overall Flow card).
- When the user asks "what is the sequence", answer from this block — do not invent variants.

## Checkpoint convention

- A **checkpoint** is a numbered question (e.g. D5, NF1, IN3) the agent asks after a lesson to verify understanding.
- The agent must label it clearly: `Checkpoint <ID>:` then the question, then the expected answer shape (e.g. "2 lines", "one word", "name 2 rules").
- The user answers in their own words. The agent scores the answer against industrial practice: what was right, what was wrong, what was mixed up — then gives the model answer in one short block.
- Checkpoints are never graded as pass/fail marks in the document; they are conversation-only.
- When a checkpoint reveals a document gap, the agent proposes an upgrade and waits for approval before editing.
- **Self-contained tabs:** every tab carries ALL details needed to complete it (flowchart, path-specific checks, shared checks, gate). Duplicate shared checklists across sibling tabs instead of making the reader navigate back. Duplication is preferred over cross-navigation or references. Each section = one complete unit.
- **Checklist numbering format:** every checklist item uses `group.item` decimal numbering — `1.1, 1.2, 2.1, 3.4…`. No letter prefixes (`C1.1`, `L1.1`, `T1.P1` are retired). Group titles use plain numbers (`1 · Controller`). Freeze gate continues the sequence as the last group.

## Teaching protocol

- One tab or one question per round
- Score answers against real industrial practice
- Mark gaps as checkpoints; never rewrite confirmed content silently
- Research industry practice first when asked "is this the standard?", present comparison tables, then propose upgrades for approval

## Session retrospective

**Went good**
- Two-level tabs (Level 1 select → Level 2 checklist → freeze) and decimal numbering — user approved, reused everywhere.
- Self-contained path pages (duplicate shared checks) — user rule, now in project rules.
- Database split to `database.html` + agy verify 4/4 — clean separation.
- Chart-first rule: every tab opens with a flow before detail.

**Went wrong**
- Stacked content on one page when user wanted separate clickable tabs — ask before merging checklists.
- Child tabs placed beside parent row instead of under it — force full-width rows.
- Editing shared tabs (Inputs/Path A) repeatedly caused rework — apply the self-contained rule first time.
- Letter IDs (C1, L1) and cross-references ("ties to X") — user banned both; decimal IDs only, zero references.

## Progress summary (format details)

Update this block whenever a phase/tab completes. Format per row: `tab — status — structure/counts — version`.

**Document format:** 19 HTML files in `Workshop/` across 10 phase folders (design split into 10 files, database keeps all sections in one file); every built tab follows: Output Files card → at-a-glance box → title cards → 3 levels (subgroups A/B/C… + colored group panels + numbered checkpoints) → lock/process box. Checkpoint IDs are prefixed per tab (HC, DM, RTM, GL, UD, SEC, BE, NF, OB, DP, ID, SA).

| Area | Status | Structure | Built at |
|---|---|---|---|
| File split (9 phase files) | ✅ done | original single HTML removed; cross-file nav + per-file sub-navs; all60 sections, div-balanced | v2.5.70 |
| Design · Front End | ✅ complete | 3 levels, A–F groups, Design Lock | v2.5.14–31 |
| Design · Contract | ✅ complete | subgroups A–D, SKL.1–6, L1.1–13 | v2.5.33–36 |
| Design · Database | ✅ complete | 3 levels, Q1–10, Schema Lock | v2.5.37–42 |
| Design · Back End | ✅ complete | 3 levels BE1–BE3, panels A–D | v2.5.40–42 |
| Design · System Architecture | ✅ complete | C4 levels SA1–3, Architecture Lock | v2.5.43 |
| Design · Security | ✅ complete | SEC1–3, Security Lock | v2.5.44 |
| Design · Integration | ✅ complete | ID1–3, Integration Lock | v2.5.45 |
| Design · Deployment | ✅ complete | DP1–3, Deployment Lock | v2.5.48 |
| Design · Non-functional | ✅ complete | NF1–3, NFR Lock | v2.5.49 |
| Design · Observability | ✅ complete | OB1–3, Observability Lock | v2.5.50 |
| Requirements · Documentation | ✅ complete | Handoff + 3 inventory tabs, DM.1–23, RTM.1–2, GL.1–10, issues+gate, UD.1–6, elicitation + priority added | v2.5.51–81 |
| Requirements · Security | ✅ complete | 9 topics + SEC.1–13 (ASVS, sessions, abuse, approval) | v2.5.65 |
| Requirements · Test Plan | ✅ complete | objectives, deliverables, TPL.1–13 (ISO 29119-3) | v2.5.66–77 |
| Requirements · type tabs | ✅ complete | FR merged into Feature Spec; NFR (NR1–3), Interface (IR1–3), Constraints (DC1–3) + locks | v2.5.67–80 |
| Methodology (final sequence) | ✅ recorded | AGENTS canonical sequence + animated Overview flow | v2.5.82–83 |
| Implementation / Testing / Review / Release / Maintenance phases | ⚠️ original content, not yet audited vs industry | — | pre-history |
| Generic cleanup | ✅ done | bond-app details removed, scraper genericized | v2.5.47 |
