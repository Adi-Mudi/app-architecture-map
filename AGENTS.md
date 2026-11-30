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
