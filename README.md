# Architecture Flow

Teaching project for industrial IT standards (web + Android). See `AGENTS.md` for full project rules.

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
