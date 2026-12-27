# Architecture Flow

Teaching project for industrial IT standards (web + Android). See `AGENTS.md` for full project rules.

## Open the map

Every page is a JSON file; `index.html` draws it. A browser does not let a page opened from disk read JSON, so start a web server in this folder and open it:

```
python3 -m http.server 8000
```

then `http://localhost:8000/`.

## Checkpoint ID standard (industrial)

Checkpoint IDs are **sequential in document order**.

| Rule | Example |
|---|---|
| Strictly ascending in the rendered checklist | `1, 2, 3, 4…` — never `1, 2, 13, 14` |
| No jumps after upgrades — renumber the tab on insert | reassign `1..max` top-to-bottom, fix cross-refs |
| Exit/freeze **gate is last** | highest number in the final level/group |
| Flat prefixes | `BE2.1..67`, `AU.1..60`, `IN.1..66`, `ERR.1..64`, `OUT.1..60` |
| Group style (`X.Y`) | groups ascending; within group `Y = 1..n` no gaps |

Violations are audit **HIGH** findings (display order broken for learners).

## Design tabs (frozen)

11 secondary tabs, order fixed in `02_workshop-fullstack/menu.json`:

1. Overview
2. Front End
3. Contract
4. Database
5. Back End
6. System Architecture
7. Security Design
8. Integration Design
9. Deployment Design
10. Non-functional Design
11. Observability Design

No add/remove/rename without fresh approval. Level count per tab is not fixed. Checkpoint IDs are sequential in document order; exit lock/gate is last.
