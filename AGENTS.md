# AGENTS.md — Architecture Flow (Learning Project)

## Purpose

This project teaches industrial IT standards for building web and Android applications.
The agent acts as a teacher: lesson mode with checkpoints, one topic at a time.

## Project rules

1. **Ten phase folders, one home per phase, one shell at root.** Content lives in `Workshop/<phase>/` — exactly ten folders: `overview/`, `folders/`, `design/`, `database/`, `requirements/`, `implementation/`, `testing/`, `review/`, `release/`, `maintenance/`. Nine folders hold exactly one file (`<phase>/<phase>.html`); `design/` holds ten; `database/` holds one. The only HTML outside `Workshop/` is root `layout.html` (the shell).
2. **Version on every change.** The header version inside every phase file and in `layout.html` (e.g. `2.5.228`) bumps on every edit: patch digit for content/position changes. Update all ten phase files' version spans together (layout.html too).
3. **Commit message format:** `v{version} - {what changed}` — version detail plus a bullet list of changes.
   4a. **Direct updates, no plan docs.** Teaching edits go straight into the HTML files — no plan or report documents required for routine content work. If something is wrong, revert that change. The agent is teaching; the file is the lesson.
4. **Tab moves are position-only.** Reordering tabs touches nav button order only. Content edits inside tabs need separate user approval.
5. **Nav lives in the shell only.** `layout.html` owns Row 1 (primary, 9 phases) and Row 2 (secondary). Content files own only third+ rows (docsubnav, specsubnav, contractsubnav, dbsubnav, dbinputsubnav, crumbs). Content files never carry primary or secondary rows. Cross-file links run through the shell iframe.
6. **Shell header centered.** Brand and PRIMARY sit in a centered column (max-width 1100px). SECONDARY uses full shell width so long tab sets stay on one line. Tabs center under their labels — not left-flush.
7. **Hash aliases.** Shell secondary may send `#docs` / `#funspec`. Every content file resolves those to `docs-handoff` / `spec-overview` before `getElementById` (hash + hashchange + message). Without this, Documentation/Feature Spec appear dead.
8. **Shell state on refresh.** `layout.html` saves primary/secondary/section to localStorage + URL hash `#primary/secondary/section`; refresh restores the same view.

## Git workflow (mandatory — do not improvise)

User phrases like “open PR then merge with dev, add tag+suffix, then sync local” mean **exactly this sequence — nothing extra**:

1. **Push** the work branch (`learning`) to origin.
2. **PR:** `learning` → `development` only (`gh pr create --base development --head learning`).
3. **Merge the PR** into `development` (`gh pr merge --merge`).
4. **Tag:** create `v{version}-{kebab-suffix}` **on the merge commit that lands on development** (the new commit after the PR), not on the pre-PR branch tip. Push the tag. Match existing tag style (e.g. `v2.5.245-sysarch-audit-closeout`).
5. **Sync local:** `git fetch`; fast-forward `development` to origin; **fast-forward `learning` to `development`** (`git merge --ff-only development`). Never merge `development` back into `learning` unless the user explicitly asks.

Hard rules:

- **Never** merge `development` → `learning` (or any reverse merge) unless the user says so.
- **Never** invent extra steps (no extra merges, no rebase, no branch delete) beyond the five steps above.
- **Never** force-push unless the user explicitly asks to undo a bad push.
- Before every commit: `foundation-guard` PASS (restore `.fleet/config.json` via git if missing).
- Commit message: `v{version} - {what changed}` plus bullet list.
- After any git mistake: STOP, report what went wrong, wait for the user — do not silently “fix” with more merges.

## Structure

```
layout.html                        ← shell: primary + secondary + iframe (only HTML outside Workshop/)
Workshop/
├── overview/overview.html            ├── requirements/requirements.html
├── folders/folders.html              ├── implementation/implementation.html
├── design/                           ├── testing/testing.html
│   ├── overview.html                 ├── review/review.html
│   ├── frontend.html                 ├── release/release.html
│   ├── contract.html                 └── maintenance/maintenance.html
│   ├── backend.html
│   ├── sysarch.html                  (10 folders · 19 HTML files + root layout.html)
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
- **Checkpoints, not instructions (core rule, 2026-12-06):** tab content is checkpoints only — every how-to step, step card, output-file note or "Gate: … → open X" paragraph is converted into a numbered checkpoint (ID · TITLE + condition + standard). Leads, diagrams, comparison tables and "Standards basis" notes may stay as reference.
- **Checklist numbering format:** every checklist item uses `group.item` decimal numbering — `1.1, 1.2, 2.1, 3.4…`. No letter prefixes (`C1.1`, `L1.1`, `T1.P1` are retired). Group titles use plain numbers (`1 · Controller`). Freeze gate continues the sequence as the last group.
- **Industrial ID rule (mandatory):** checkpoint IDs are **sequential in document order**. Inside each level/group, display order must be strictly ascending with no jumps (never `1, 2, 13, 14` or `16, 17, 3, 4`). The exit/freeze **gate is always the last ID** in the final section (highest number). Flat prefixes (`BE2.*`, `AU.*`, `IN.*`, `ERR.*`, `OUT.*`) number `1..max` top-to-bottom across levels; after any insert, **renumber the tab** so display order = ID order, then update cross-references.
- **Design tabs FROZEN (11):** Overview · Front End · Contract · Database · Back End · System Architecture · Security Design · Integration Design · Deployment Design · Non-functional Design · Observability Design. Order fixed as in `layout.html` Design secondary row. No add/remove/rename/move without fresh user approval. Level count per tab is **not** fixed (industry-driven; may grow or stop). Checkpoint IDs **must** be sequential in document order; exit lock/gate is always last.

- **Security Design subtabs FROZEN (6, 2026-12-05):** Overview · Identity & access · Data & transport · Application & API · DevSecOps & threat model · Security Lock. Order fixed. **Add-only:** never edit existing SEC/LOCK checkpoint content or IDs; new checkpoints append with next free IDs. Exit/lock gate always last. Level count may grow.

- **Integration Design subtabs FROZEN (5, 2026-12-05):** Overview · Foundations · Per integration · Webhooks & events · Integration Lock. Order fixed. **Add-only:** never edit existing ID/LOCK checkpoint content or IDs; new checkpoints append with next free IDs. Exit/lock gate always last. Level count may grow.

- **Deployment Design subtabs FROZEN (7, 2026-12-05):** Overview · Environments & Config Baseline · Build Pipeline & Artifact Integrity · Change Control & Release Governance · Deployment Strategy & Rollout · Rollback, Recovery & Verification · Deployment Lock. Order fixed. Every checkpoint names its industrial standard (register S1–S21 on the Overview subtab: ISO/IEC/IEEE 12207, ISO/IEC 20000-1, ITIL 4, ISO/IEC 27001, NIST SP 800-53 CM/CP, IEEE 828, NIST SSDF, SLSA, NIST SP 800-190, ISO 22301/27031, DORA, Google Play, Twelve-Factor, NIST SP 800-204D, NIST SP 800-34, NIST SP 800-128, Google SRE Workbook, SemVer 2.0.0, NTIA SBOM minimum elements, NIST SP 800-37/800-137, IEEE 1028/ISO 20246/29148). Exit/lock gate always last. Add-only rule: not yet decided.

- **Non-functional Design subtabs FROZEN (7, 2026-12-05):** Overview · Performance & Capacity · Reliability & Availability · Usability & Accessibility · Compatibility, Flexibility & Maintainability · Verification & Enforcement · NFR Lock. Order fixed. Every checkpoint names its industrial standard (register Q1–Q53 on the Overview subtab: ISO/IEC 25010:2023, ISO/IEC 25019, ISO/IEC 25030, ISO/IEC 25023/25040, ISO/IEC/IEEE 29148, ISO/IEC/IEEE 42010, Google SRE, ISO 22301/NIST SP 800-34, ISO/IEC 20000-1 §8.4.3/§8.7.1, ITIL 4, Core Web Vitals, Android vitals, WCAG 2.2/EN 301 549, ISO 9241-11/-110, ISO/IEC 5055, ISO/IEC/IEEE 29119, ISO/IEC 21031, SEI scenarios, ISO/IEC 25012, ISO 9241-210, Android guidance, EAA, W3C i18n/CLDR, RFC 9110, IEEE 828/1028/ISO 20246, OWASP API4, ISO/IEC 25021, RFC 9111, arc42, FinOps, IEEE 1633, IEC 60812, ISO/IEC 27001 A.8.13-14/27031, Kubernetes probes, Chaos Engineering, ISO/IEC 25063/25066/9241-112, WAI-ARIA+APG, W3C COGA, Section 508/VPAT, ISO/IEC 25022/HEART, Nielsen, ISO/IEC 14764, ISO/IEC 19941, DORA, IEEE 1012, WebDX Baseline, fitness functions/ADRs, NIST SSDF, ISO/IEC/IEEE 12207 §6.3, ISO 31000, ISO 21502, Stage-Gate, ISO/IEC 25059). Exit/lock gate always last. Add-only rule: not yet decided.

- **Database Design subtabs FROZEN (11, 2026-12-06):** Overview · Inputs (Path A / Path B) · Select · Conceptual · Logical · Physical · Data Governance & Security · Operations & Resilience · Migrations · Verification · Schema Lock. Order fixed. Register D1–D34 on the Overview subtab (DAMA-DMBOK2, ISO/IEC 27001/27002:2022, GDPR + EDPB 4/2019, ISO/IEC 25012/25024, ISO/IEC 11179, SQL:2011, NIST SP 800-88r2, OWASP DB CS/MASVS, CIS PostgreSQL, PostgreSQL docs, AWS SaaS guidance, Percona/GitLab/Crunchy, Android Room, Fowler parallel change, Squawk, ISO 22301/NIST SP 800-34, IEEE 828/1028/ISO 20246, ISO 3166/4217/639/8601, Google SRE, 42010/12207/ISO 31000/Stage-Gate). Exit/lock gate always last. Add-only rule: not yet decided.

- **Contract Design subtabs FROZEN (12, 2026-12-06):** Overview · Inputs · Stage 0 · Selection · Stage 1 · External API · Stage 2 · Internal Layers · Stage 3 · Inter-service · Stage 4 · Async & Events · Stage 5 · Third-party · Stage 6 · Component · Governance & Evolution (new) · Contract Verification · Contract Lock (new). Order fixed. Register C1–C45 on the Overview subtab (OpenAPI 3.1/3.2, RFC 6901/7396/9111, Google AIP-193/132/151, BCP 47, OWASP File Upload, API governance practice, Android offline-first, AsyncAPI 3.0, Protobuf/buf, GraphQL/Inspector, JSON Schema 2020-12, RFC 9110/9457/9745/8594/9727/3339, IETF Idempotency-Key/RateLimit drafts, ISO 4217, CloudEvents, W3C Trace Context, OWASP API Top 10 2023/ASVS 5.0, OAuth 2.1, Zalando, Google AIP, Azure guidelines, Spectral, oasdiff, Pact, Prism, Schemathesis, schema registry, Arazzo, SemVer, 42010/12207/1028, 29148, threat modeling, ISO 25010, consumer-driven contracts, Android app compatibility, DTCG tokens, AWS QA.NT.7, IEEE 828/EIA-649). Every checkpoint titled + cited. Exit/lock gate always last. Add-only rule: not yet decided.

- **Backend Design subtabs FROZEN (11, 2026-12-06):** Overview · Inputs · Layers · API · Data access & transactions · Async & jobs · Auth & security · Integrations · Errors & logs · Runtime & config · Output & gate. Order fixed. Register B1–B34 on the Overview subtab (IEEE 1016, arc42, Google-style design docs, OWASP Threat Modeling, ISO/IEC/IEEE 42010/12207, Fowler PoEAA, OpenAPI 3.1/AsyncAPI 3.0, RFC 9110/9111/9457/5861, IETF Idempotency-Key draft, OWASP ASVS 5.0/API Top 10 2023/Cheat Sheets, OAuth 2.1/OIDC/NIST SP 800-63B, ISO/IEC 27001:2022, ISO/IEC 25010, ISO/IEC 9075 + PostgreSQL docs, Azure cloud design patterns, microservices.io, AWS caching/Builders' Library, CloudEvents, W3C Trace Context, OpenTelemetry, Google SRE, Twelve-Factor, Kubernetes docs, NIST SSDF/NTIA SBOM, ISO 29148/29119, IEEE 828/1028, GDPR, ITIL 4, SemVer). Every checkpoint titled + cited. Exit/lock gate always last. Add-only rule: not yet decided.

- **Tab structure hierarchy (standard, 2026-12-05):** One Design tab = one HTML file. Structure is nested, always in this order:
  1. **Tab** (file) — optional **frozen subtabs** as separate `section.page` blocks (nav inside `site-header`, switch via `show()`). Examples: System Architecture (6), Security Design (6). Freezing a new subtab list requires user approval first.
  2. **Level / layer card** per subtab — `Level N — …` divider (count not fixed; industry-driven).
  3. **Group panel** inside each level — `A · …`, `B · …` colored panels.
  4. **Checkpoints** inside each group — numbered IDs only (see Industrial ID rule); exit/lock gate is always the last ID of the subtab.
  Pattern: `tab → subtab (optional) → level card → group → checkpoint`.
  Chrome on the tab (and each subtab when present): Output Files → at-a-glance → title cards → levels/groups/checkpoints → exit gate last.
  **Do not conflict:** this hierarchy does not change frozen Design tabs, frozen Security subtabs, decimal/flat ID rules, add-only policy, or “exit last”. When subtabs exist, **IDs stay ascending inside each group**; global ID order across mixed groups follows the approved layer map (re-grouping is move-only — never rewrite checkpoint text).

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
- **Git (corrected):** PR #1 `learning`→`development` merged; tag `v2.5.245-sysarch-audit-closeout` on merge commit `d02a1ad`; both branches FF-synced to origin; tree clean.

**Went wrong**

- Stacked content on one page when user wanted separate clickable tabs — ask before merging checklists.
- Child tabs placed beside parent row instead of under it — force full-width rows.
- Editing shared tabs (Inputs/Path A) repeatedly caused rework — apply the self-contained rule first time.
- Letter IDs (C1, L1) and cross-references ("ties to X") — user banned both; decimal IDs only, zero references.
- **Git (2026-12-05):** merged `development` into `learning` when user only asked PR → merge to dev → tag → FF sync. Wrong. Reverse merge undid with reset + force-push.
- **Git:** tagged the pre-PR tip instead of the new merge commit. User wanted tag on the commit that just landed.
- **Git:** `.fleet/config.json` deleted → `foundation-guard` blocked commits until restored from git.
- Lesson locked in **Git workflow** section above — follow those five steps only.

## Progress summary (format details)

Update this block whenever a phase/tab completes. Format per row: `tab — status — structure/counts — version`.

**Document format:** 19 HTML files in `Workshop/` across 10 phase folders (design split into 10 files, database keeps all sections in one file). Built-tab chrome: Output Files card → at-a-glance box → title cards → **level/layer cards** (subgroups A/B/C… + colored group panels + numbered checkpoints) → lock/process box. Tabs with **frozen subtabs** (System Architecture, Security Design) repeat `level → group → checkpoint` **inside each subtab page**; subtab nav lives in the file header. Checkpoint IDs are prefixed per tab (HC, DM, RTM, GL, UD, SEC, LOCK, BE, NF, OB, DP, ID, SA). Hierarchy rule: see **Tab structure hierarchy** under Checkpoint convention.

| Area                                                             | Status                                           | Structure                                                                                                | Built at    |
| ---------------------------------------------------------------- | ------------------------------------------------ | -------------------------------------------------------------------------------------------------------- | ----------- |
| Shell layout (root `layout.html`)                                | ✅ done                                          | primary 9 + secondary only in shell (primary centered 1100px; secondary full width); iframe loads content; third+ rows stay in pages | v2.5.228    |
| Database inputs (Path A/B)                                   | ✅ done                                          | A: gate 0.1–0.14 (workload/cardinality/keys/PII); B: 2.1–2.22 (typed attrs, cardinality, 4 stakeholders); Inputs tab landing page | v2.5.228    |
| Database Select (checkpoints)                                 | ✅ done                                          | 4 levels, 57 IDs: 1 Naming 1.1–1.18 · 2 Time 2.1–2.9 · 3 Encoding 3.1–3.7 · 4 Data types & values 4.1–4.8 (new) · 5 Global locks 5.1–5.9 · 6 Output 6.1–6.6 gate; new items cite PostgreSQL docs/wiki, ISO/IEC 11179-5, RFC 9562, UAX #15, AWS SaaS Lens, IEEE 1028 | v2.5.281    |
| Database Conceptual (CDM)                                     | ✅ done                                          | 4 levels, 52 IDs: 1 Entities 1.1–1.13 · 2 Relationships 2.1–2.11 · 3 Boundaries 3.1–3.7 · 4 Review 4.1–4.10 · 5 Edge constructs & rules 5.1–5.11 gate; new items cite DAMA-DMBOK2, ISO/IEC 11179-4, Hoberman Scorecard, Barker ER, SQL:2011, DDD, BABOK v3, GDPR | v2.5.281    |
| Database Logical (LDM)                                        | ✅ done                                          | 4 levels, 67 IDs: 1 Tables 1.1–1.11 · 2 Columns 2.1–2.12 · 3 PKs 3.1–3.8 · 4 FKs & rules 4.1–4.16 · 5 Normalization 5.1–5.9 · 6 Output 6.1–6.11 gate; new items cite SQL:2011, ISO/IEC 11179-3, Codd/Fagin, Karwin SQL Antipatterns, AWS SaaS Lens, ISO 27001 | v2.5.282    |
| Database Physical (PDM)                                       | ✅ done                                          | 4 levels, 67 IDs: 1 Types 1.1–1.16 · 2 Constraints 2.1–2.13 · 3 Indexes 3.1–3.15 · 4 Scale 4.1–4.11 · 5 Output 5.1–5.12 gate; new items cite PostgreSQL docs/wiki, Use The Index Luke, GitLab DB guidelines, CIS, OWASP, Android Room | v2.5.282    |
| Database Migrations                                          | ✅ done                                          | 4 levels, 66 IDs: 1 Files 1.1–1.9 · 2 Tool & history 2.1–2.11 · 3 Pipeline 3.1–3.18 · 4 Safe change 4.1–4.19 · 5 Output 5.1–5.9 gate; new items cite Liquibase docs, GitLab migration style guide, pgTAP, ISO 27001 A.8.32, DORA | v2.5.284    |
| Database Verification                                         | ✅ done                                          | 4 levels, 63 IDs: 1 Schema 1.1–1.10 · 2 Apply & data 2.1–2.10 · 3 Recovery 3.1–3.11 · 4 Security 4.1–4.16 · 5 Go/no-go 5.1–5.16 gate; new items cite pgTAP, CIS, pgaudit, OWASP WSTG, GDPR, ISO/IEC/IEEE 29119, IEEE 1012 | v2.5.284    |
| Database Overview journey map                                 | ✅ done                                          | Journey loops Verify→Conceptual; Output Files filled (Mermaid/MD/SQL+tools); plain-English ERD+8 steps | v2.5.228    |
| Backend tabs (frozen)                                         | ✅ superseded by Design · Back End row | OUT L5 upgraded OUT.55–60 (outcomes/record/criteria-first/comms/next-increment/hold-deadline); Output complete OUT.1–60; Backend Design complete | v2.5.228    |
| File split (9 phase files)                                       | ✅ done                                          | original single HTML removed; cross-file nav + per-file sub-navs; all60 sections, div-balanced           | v2.5.70     |
| Design · Front End                                               | ✅ complete                                      | 3 levels, A–F groups, Design Lock                                                                        | v2.5.14–31  |
| Design · Contract                                                | 🔄 deep dive in progress — 6 of 12 subtabs done | 12 subtabs frozen (+Governance & Evolution, +Contract Lock to build); Overview 4 levels 1.1–11.3 (101: inventory/owners/consumers/design-first · output files filled · new 3 description quality (OpenAPI 3.1/3.2 choice, info, servers, audience, descriptions, tags, safe examples) · conventions RFC 3339/ISO 4217/RFC 9457/CloudEvents/Trace Context · security baseline OWASP API1-4 · new 6 error contract (catalog, stable type URI, AIP-193 reason codes, errors[] + JSON Pointer, status matrix, default response, Retry-After, localised messages, no internals, rule→error, async failures, codes never reused) · new 7 interaction patterns (list/pagination/filter, PATCH merge-patch, ETag/If-Match, caching, LRO, batch, files, QUERY, BCP 47) · compatibility+lifecycle RFC 9745/8594/9727 + mobile old-app rule · review: automated entry criteria, risk tiers, exceptions register, health metrics · 17 common contract errors) + register C1–C45; internal-layers contradiction fixed · Inputs 3 levels 1.1–5.6 (61: IN.1–7 → 1.1–1.7 titled+cited, +17 inputs incl. journeys, business rules & failure cases, audience, offline sync, audit, localisation, quotas, org standards · boxes & arrows 2.1–2.15 incl. failure path, latency budget, idempotency, consistency, journey trace · quality + baseline + traceability · 10 common input errors · gate 5.6) · Stage 0 3 levels 1.1–5.3 (48: 11 params titled+cited +6 (client types, real-time, exposure, data class, client release lag, outbound webhooks) · stage rules 2.1–2.12 (+real-time/webhooks→Stage 4, BFF rule, monolith-first, style by consumer, compliance split) · output 3.1–3.9 (+ADR, revisit triggers, owner/order, boundary map) · 7 common selection errors · gate 5.3; fixed gate “1.1–1.8” → 1.1–1.17, duplicate IDs removed) · Stage 1 4 levels 1.1–10.3 (155: 20 decisions + output (OAuth 2.1/PKCE, RFC 9457, OpenAPI 3.1/3.2, audience, BFF, real-time, compatibility, idempotency, PATCH, LRO, toolchain, enforcement point; SP1–SP7 letter IDs removed) · Surface 2.1–2.20 · Data 3.1–3.20 · Errors 4.1–4.21 (problem+json, catalog, errors[] JSON Pointer, 412/428, 413/415, Retry-After, 401/403/404, idempotency errors, upgrade-required) · Security 5.1–5.15 (RFC 8252/9700, audience, API3/5/6, headers, CORS, no sequential IDs) · Limits 6.1–6.13 (IETF RateLimit, payload/page max, key window, query cost, conditional) · Evolution 7.1–7.13 (Deprecation/Sunset, diff blocks merge, min app version) · Proof 8.1–8.17 (Spectral, Prism, generator, Schemathesis, runtime validation, Arazzo, security review) · 12 common API errors · gate 10.3; fixed: custom error shape → RFC 9457, X-RateLimit → IETF RateLimit, idempotency key only on non-idempotent writes) · Stage 2 4 levels 1.1–8.3 (91: 15 decisions incl. error translation, validation split, transaction owner, authz location, DI, ports, type check · Controller 2.1–2.11 · Service 3.1–3.14 (method contract, domain exceptions catalog, not-found rule, side effects after commit, idempotent commands) · Repository 4.1–4.13 (driver error translation, no commit, bounded queries, no lazy load, tenant filter) · Boundaries 5.1–5.14 · Tests 6.1–6.11 (architecture/error-mapping/rollback tests) · 10 common layering errors · gate 8.3; fixed: import-linter added, upward-import wording, traceparent, gate 1.1–1.15, sign-off back-end lead + architect not front end) · Stage 3 4 levels 1.1–8.3 (87: 17 decisions + output incl. RFC 9457 / gRPC status, deadlines, retry budget, circuit breaker, saga+outbox, Pact pending/WIP/record-deployment, bi-directional, discovery · Link 2.1–2.10 · Content 3.1–3.14 · Compatibility 4.1–4.10 (N/N-1, expand-contract, buf/oasdiff, independent deploy) · Tests 5.1–5.11 (provider states, webhooks, failure-mode) · Security & diagnosis 6.1–6.10 (least privilege, mTLS inside, RED per link) · 11 common inter-service errors · gate 8.3; fixed X-Correlation-ID → W3C traceparent, gate 1.1–1.18); Stages 4–6, Verification, Governance, Lock pending | v2.5.300 |
| Design · Database                                                | ✅ deep dive complete — all 11 subtabs, every checkpoint titled + cited | 11 subtabs: Overview · Inputs (Path A/B) · Select · Conceptual · Logical · Physical · Data Governance & Security (1.1–9.6, 56) · Operations & Resilience (1.1–6.4, 48) · Migrations (+3.12, 3.13, 4.14) · Verification · Schema Lock (4 levels, LOCK.1–33, exit last); register D1–D20; all instruction prose converted to checkpoints; Inputs landing page folded into Path A / Path B — each self-contained, 4 levels, 12 groups (A 1.1–12.11 = 88 IDs, B 1.1–12.10 = 85 IDs; shared groups 4–11 identical incl. new 10 Privacy & residency, 11 Quality, metadata & risk); Overview 4 levels (+3 Roles, reviews & decisions, gate 4.2); Select + Conceptual + Logical + Physical upgraded to 4 levels each; Governance +22, Operations +18; Migrations + Verification upgraded to 4 levels; Schema Lock +11 (EIA-649 FCA/PCA, drift, SemVer); DrawDB ERD conventions (Select 6.1–6.12, output → group 7), diagram checks in Conceptual/Logical/Physical/Verification, input coverage tracker (Inputs 11.9–11.13), Lock LOCK.1–32; common-error checkpoints (fan/chasm traps, DrawDB import gaps, abort criteria); DrawDB sync rule (Select 6.13 + redraw/re-sync items in Conceptual, Logical, Physical, Migrations 5.9, Verification 5.18, LOCK.32), field-level coverage (Inputs 11.14–11.15, Logical 2.13, Verification 5.17), side-table rule (Logical 1.12–1.13), diagram-content checks per level; v2.5.288 tightening: all 358 older items titled + cited, money/text/Liquibase contradictions fixed, stale refs fixed, journey SVG 10 stages, register D1–D34 (no “To check”) | v2.5.288 |
| Design · Back End                                                | ✅ deep dive pass 1 — 11 subtabs, every checkpoint titled + cited | 11 subtabs, 952 IDs: Overview 4 levels 1.1–6.2 (47: +design-doc content group, +context/sequence/state/DFD/risk outputs, +stakeholders/review/living-doc, +10 design-error checks) + register B1–B34 · Inputs 4 levels 1.1–7.4 (60: +foundation docs, stakeholders, quality goals, assumptions, audit/tenancy/SLO, capacity, trust boundaries, input-quality group 6) · Layers 6 levels 1.1–11.4 (167: +closed/open layers, sinkhole, layers-vs-slices, shared kernel, composition root, edge mapping, service validation for all doors, no god service/cycles, nested-tx rule, no open-session-in-view, central tenant/soft-delete filters, log once; new Level 6 = 9 enforcement & tests · 10 common layering errors · 11 output & gate; old gate 8.14 → 11.4) · API BE2.1–97 (+30: style guide, audience, inventory, mock, field behaviour, enum evolution, opaque IDs, RFC 3339, large numbers, bulk, unknown-field policy, runtime schema validation, API6 business flows, LRO pattern, conditional GET, chattiness, 8 common-error checks; gate BE2.97) · Data access & transactions 1.1–7.6 (75: +write skew, read-only tx, SKIP LOCKED, advisory locks, ORM SQL review, fetch plans, Little's-law pool sizing, pool metrics, idle-in-tx, failover, serverless; new group 6 = 11 common data-access errors; gate 7.6) · Async & jobs 1.1–9.4 (60: +enqueue after commit, queues by class, job timeouts, uniqueness, payload cap, safe signature changes, ack after success, prefetch sizing, retry-storm guard, lag scaling/alerts; new group 8 = 9 common async errors; gate 9.4) · Auth AU.1–87 (+27: passkeys, recovery design, sign-up abuse, account linking, service identity, exact redirect URI, state/nonce/PKCE, DPoP/mTLS, refresh limits, audience per API, scoped job identity, impersonation, export authz, no enumeration, stuffing defence, re-auth on sensitive changes, OTP limits, 7 common auth errors; gate AU.87) · Integrations IN.1–90 (+24: scoped vendor credentials, one wrapper per vendor, DPA, exit cost, push/pull decision, vendor data untrusted (API10), egress control, every call logged, vendor request IDs, Standard Webhooks headers, raw-body verify, inbound event log, fetch-not-trust, reconcile without replay, receiver reachable, status subscription, sandbox parity; 7 common integration errors; new INT L5 Web scraping sources (+46: probe page/raw-HTML test/network tab/embedded JSON, one browser-like session, response classes, headless Playwright waits/JSON capture/scroll/frames/cleanup, pagination+resume, fetch-parse split, selector priority+fallbacks, fixtures tests, schema+fill-rate, upsert+provenance+run record, same runtime local/server, canary, 200≠success, debug artifacts, 8 common scraping errors); old L5 → INT L6; gate IN.136) · Errors ERR.1–87 (+23: all validation errors at once, retryable flag, async error shape, expected vs unexpected severity, vendor error map, code owner, OWASP security-event vocabulary, minimum security events, full exception internally, allow-listed fields, OTel severity, runtime log level, pseudonymised user IDs, PII scanner, log schema versioned, logging tested, security log review; 6 common logging errors; gate ERR.87) · Runtime & config 1.1–8.4 (60: +config as code, undefined keys fail CI, drift detection, flag debt limit, secret rotation tested, minimal pinned image, non-root read-only FS, memory sized to limit, image scan, preStop delay, shutdown within grace, readiness-false first, no restart storms, runtime metrics; new group 7 = 8 common runtime errors; gate 8.4) · Output OUT.1–76 (+16: all outputs linked, threat model attached, incident-fed checklist, automated evidence, criteria up front, review SLA/tiers, decider+escalation, findings triaged, load test launch+quarterly, dependency dashboard, repeated readiness review, conformance during build, 4 common gate errors; gate OUT.76); all “ties X” cross-refs removed; OUT.15 gate IDs fixed | v2.5.296 |
| Design · System Architecture                                     | 🔄 ongoing — deep dive one-by-one                 | 6 subtabs, 106 IDs — AUDIT CLOSE-OUT (Overview 18 + Context 15 + Containers 19 + Decisions 15 + Quality 20 + Lock 19) after agy 56-STD gap audit; bugs B1-B6 fixed, pillars G1-G5+G7+G11 added, tightenings applied | v2.5.245    |
| Design · Security                                                | ✅ deep dive complete — all 6 subtabs            | SEC0–SEC3 + Lock full industrial; 6 frozen subtabs; exit gates last on every tab | v2.5.255    |
| Design · Integration                                             | ✅ deep dive complete — agy audit close-out       | 5 subtabs; INT-60 mapped; +16 (TLS, PII redact, SSRF, SLO burn-rate, supplier ISO A.5.20-23…); exits ID1.21 / ID2.22 / ID3.23 / LOCK.28 | v2.5.264    |
| Design · Deployment                                              | ✅ deep dive complete — all 7 subtabs | 7 frozen subtabs, 260 IDs: DP0.1–0.22 (2 levels) · DP1.1–1.42 (3 levels) · DP2.1–2.38 (3 levels) · DP3.1–3.38 (2 levels) · DP4.1–4.39 (3 levels) · DP5.1–5.45 (3 levels) · LOCK.1–36 (3 levels); exit gate last in every subtab; register S1–S21 | v2.5.270    |
| Design · Non-functional                                          | ✅ deep dive complete — 2nd pass + standards audit on all 7 subtabs | 7 frozen subtabs, 302 IDs: NF0.1–0.30 (3 levels) · NF1.1–1.38 (4) · NF2.1–2.49 (4) · NF3.1–3.49 (4) · NF4.1–4.43 (4) · NF5.1–5.48 (4) · LOCK.1–45 (4); exit gate last in every subtab; register Q1–Q53; every checkpoint cites a standard | v2.5.277    |
| Design · Observability                                           | ✅ complete                                      | OB1–3, Observability Lock                                                                                | v2.5.50     |
| Requirements · Documentation                                     | ✅ complete                                      | Handoff + 3 inventory tabs, DM.1–23, RTM.1–2, GL.1–10, issues+gate, UD.1–6, elicitation + priority added | v2.5.51–81  |
| Requirements · Security                                          | ✅ complete                                      | 9 topics + SEC.1–13 (ASVS, sessions, abuse, approval)                                                    | v2.5.65     |
| Requirements · Test Plan                                         | ✅ complete                                      | objectives, deliverables, TPL.1–13 (ISO 29119-3)                                                         | v2.5.66–77  |
| Requirements · type tabs                                         | ✅ complete                                      | FR merged into Feature Spec; NFR (NR1–3), Interface (IR1–3), Constraints (DC1–3) + locks                 | v2.5.67–80  |
| Methodology (final sequence)                                     | ✅ recorded                                      | AGENTS canonical sequence + animated Overview flow                                                       | v2.5.82–83  |
| Implementation / Testing / Review / Release / Maintenance phases | ⚠️ original content, not yet audited vs industry | —                                                                                                        | pre-history |
| Generic cleanup                                                  | ✅ done                                          | bond-app details removed, scraper genericized                                                            | v2.5.47     |
