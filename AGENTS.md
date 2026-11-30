# AGENTS.md — Architecture Flow (Learning Project)

## Purpose

This project teaches industrial IT standards for building web and Android applications.
The agent acts as a teacher: lesson mode with checkpoints, one topic at a time.

## Project rules

1. **One static HTML file only.** All architecture content lives in `Workshop/App_Architecture_Map.html`. Never create a second HTML document (no SDLC_Map.html, no per-topic HTML files).
2. **Version on every change.** The header version inside the HTML (e.g. `2.5.15`) bumps on every edit: patch digit for content/position changes.
3. **Commit message format:** `v{version} - {what changed}` — version detail plus a bullet list of changes.
4. **Tab moves are position-only.** Reordering tabs touches nav button order only. Content edits inside tabs need separate user approval.
5. **Three-level nav.** Primary: Overview, Folders, Design, Requirements, Implementation, Testing, Review, Release, Maintenance. Clicking a phase shows its sub-nav row. Documentation has a third row (Handoff, Handoff Checklist, Domain Model, Traceability, Glossary, Issues & Gate, User Docs). Each detail tab has exactly one phase home.
6. **One home per artifact.** Content lives in exactly one tab; other tabs link by pointer, never copy. Checklist definitions live once; instances carry only their filled records.

## Checkpoint convention

- A **checkpoint** is a numbered question (e.g. D5, NF1, IN3) the agent asks after a lesson to verify understanding.
- The agent must label it clearly: `Checkpoint <ID>:` then the question, then the expected answer shape (e.g. "2 lines", "one word", "name 2 rules").
- The user answers in their own words. The agent scores the answer against industrial practice: what was right, what was wrong, what was mixed up — then gives the model answer in one short block.
- Checkpoints are never graded as pass/fail marks in the document; they are conversation-only.
- When a checkpoint reveals a document gap, the agent proposes an upgrade and waits for approval before editing.

## Teaching protocol

- One tab or one question per round
- Score answers against real industrial practice
- Mark gaps as checkpoints; never rewrite confirmed content silently
- Research industry practice first when asked "is this the standard?", present comparison tables, then propose upgrades for approval

## Progress summary (format details)

Update this block whenever a phase/tab completes. Format per row: `tab — status — structure/counts — version`.

**Document format:** one HTML file; every built tab follows: Output Files card → at-a-glance box → title cards → 3 levels (subgroups A/B/C… + colored group panels + numbered checkpoints) → lock/process box. Checkpoint IDs are prefixed per tab (HC, DM, RTM, GL, UD, SEC, BE, NF, OB, DP, ID, SA).

| Area | Status | Structure | Built at |
|---|---|---|---|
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
| Requirements · Documentation | ✅ complete | 3-level nav; Handoff (156k, 4A §1–13 + 4B), HC.1–13, DM.1–23, RTM.1–2, GL.1–10, issues+gate, UD.1–6 | v2.5.51–64 |
| Requirements · Security | ✅ complete | 9 topics + SEC.1–13 (ASVS, sessions, abuse, approval) | v2.5.65 |
| Requirements · Test Plan | ⚠️ exists, unaudited | 4.8k, 14 items | pre-history |
| Requirements · 4 type tabs | ❌ empty stubs | funcreq, nonfuncreq, intreq, descon | not started |
| Implementation / Testing / Review / Release / Maintenance phases | ⚠️ original content, not yet audited vs industry | — | pre-history |
| Generic cleanup | ✅ done | bond-app details removed, scraper genericized | v2.5.47 |
