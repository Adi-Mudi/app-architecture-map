# AGENTS.md — Architecture Flow (Learning Project)

## Purpose

This project teaches industrial IT standards for building web and Android applications.
The agent acts as a teacher: lesson mode with checkpoints, one topic at a time.

## Project rules

1. **One static HTML file only.** All architecture content lives in `Workshop/App_Architecture_Map.html`. Never create a second HTML document (no SDLC_Map.html, no per-topic HTML files).
2. **Version on every change.** The header version inside the HTML (e.g. `2.5.15`) bumps on every edit: patch digit for content/position changes.
3. **Commit message format:** `v{version} - {what changed}` — version detail plus a bullet list of changes.
4. **Tab moves are position-only.** Reordering tabs touches nav button order only. Content edits inside tabs need separate user approval.
5. **Two-level nav (primary → sub-nav).** Primary: Overview, Folders, Design, Requirements, Implementation, Testing, Review, Release, Maintenance. Clicking a phase shows its detail tabs in the sub-nav row. Each detail tab has exactly one phase home: Design → Front End, Contract, Database, Back End; Requirements → Documentation, Security, Test Plan; Implementation → Stack, Foundation, Build Order, Contract Build, DB Build, BE Build, FE Build; Testing → Testing & Logging, CI/CD; Review → (empty, gate to add); Release → Environments, Deployment, Env Setup, Deploy; Maintenance → Monitoring, Monitor Setup.

## Structure

- `Workshop/App_Architecture_Map.html` — the single source of architecture content
- `.IDE_Plans/` — drafts, plans, reports (born-JSON per global rules)
- Branches: `development` (integration), `learning` (active study work)

## Teaching protocol

- One tab or one question per round
- Score answers against real industrial practice
- Mark gaps as checkpoints; never rewrite confirmed content silently
