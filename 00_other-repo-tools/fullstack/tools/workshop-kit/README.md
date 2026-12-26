# Project tools kit

**New project:** copy the `tools/` folder that holds this kit into the project's root; it merges with the project's own `tools/` folder and the kit lands at `tools/workshop-kit/`. Nothing to rename.
**Update:** delete the old `tools/workshop-kit/` and copy this one in. The project's own tools in `tools/` stay untouched; only files inside `tools/workshop-kit/` are replaced, so keep nothing of your own there.
**Kit copied before 2.5.813 straight into `tools/`:** delete the old kit parts (`AGENTS.md`, `README.md`, `checklists/`, `sequence/`, `drawdb/`, `master-files/`, `templates/`) from `tools/`, keep `tools/structure/` (it already is the project copy of the folder standard and its checker), then copy this folder in as `tools/workshop-kit/`.

Everything here comes from the Architecture Map: the checklists, structure and work order are generated from its pages. Inside a project, change nothing in this folder; two things are the project's own: its copy of `structure/structure.json` in `tools/structure/structure.json` (the real folder names) and the answers (status, evidence, reason) in your filled checklist copies, kept outside tools/workshop-kit/.

**AI coding agents:** `AGENTS.md` in this folder tells an agent when to open which file, how to tick a checkpoint, where gates stop the work and how small items are grouped. Agents read it only when told to, so add this one line to the project's root `AGENTS.md` (the file your agent tools already read):

```
Before any phase, feature, release or maintenance work, read tools/workshop-kit/AGENTS.md and follow it.
```

Never edit `tools/workshop-kit/AGENTS.md`: it is replaced with the kit. Project rules go in the root `AGENTS.md`, which wins when the two differ. Tools that read another file name (Example: CLAUDE.md, GEMINI.md) point that file to the root `AGENTS.md`; no copy goes inside tools/workshop-kit/.

```
tools/workshop-kit/
├── AGENTS.md                 how an AI coding agent uses this kit (generated, never edited)
├── sequence/                 the order to follow:
│   ├── work-order.json       where to start: every work-order card (map → phase → tab), + work-order.schema.json
│   └── implementation-flow-checklist.json   the implementation flow: 19 steps in order, each with its own checkpoint, + its schema
├── structure/                folder standard: structure.json + structure.schema.json
├── drawdb/                   DrawDB level schemas: conceptual · logical · physical .schema.json, engine-types.json
│                             (types per domain for every DrawDB engine), check_levels.py, examples/ (good + bad)
├── master-files/             schemas for the project's own files: record (header of every document) · build-plan · feature-order ·
│                             stack-register (also the lock record) · decision-matrix · audit-result · decision · sdk-inventory · caches · settings · access · live-parts · conventions · master-index · nodes · arrows · diagrams · icons ·
│                             contracts · end-of-life · formats · retention-and-erasure · scraping-sources .schema.json
├── templates/                copy and fill: audit-result · decision · build-plan · feature-order · stack-register · decision-matrix · scraping-sources
│                             .template.json, each with its schema and size limits in master-files/
└── checklists/               one folder per phase, numbered in map order (02 = Folders, in structure/), each with its own checklist.schema.json
    ├── 01_overview/          2 tab files (overall flow incl. adding a library, app architecture)
    ├── 03_agents/            9 tab files
    ├── 04_requirements/      9 tab files
    ├── 05_design/            12 tab files
    ├── 06_implementation/    13 tab files
    ├── 07_testing/           13 tab files
    ├── 08_review/            7 tab files
    ├── 09_release/           11 tab files
    └── 10_maintenance/       12 tab files
```

This folder is complete on its own: the checklists hold complete checkpoints, no web links. They name the records and folders of your project and the schemas, templates and scripts of this folder. A template passes the schema of the same name in `master-files/`.

Start at `sequence/work-order.json` → `startHere`; each step names its cadence, entry and exit gate.

While building, follow `sequence/implementation-flow-checklist.json`: implement one step → pass its checkpoint → start the next step.

- Start at step 1, checkpoint 1.1; the numbers run in file order from 1.1 to 20.8.
- Every feature or small item gets size tier S, M or L before work starts (`sizeTiers` in both sequence files): tier S and M items of one area are children of 1 parent issue; independent children may be built at the same time after an independence check, shared parts merge first, children merge one at a time and are tested together after the last merge; children of one user-visible change are released together.
- Stage `once`: steps 1–6, before the first feature. Stage `feature` is the loop: steps 7–18 for one feature, then back to step 7 with the next feature. Stage `release`: step 19, after every feature of the release has passed step 18.
- A step starts when every step in `startsAfter` has passed. A `fail` is fixed inside the same step and checked again.
- `everyPullRequest` (group 20) is checked before every merge.
- Keep one filled copy for the project and one per feature (set `feature` to its ID) in that feature's evidence folder.
- Every checkpoint is complete in this file: ID, title, pass condition, standard.

**Output format:** every record a project writes is a `.json` file. The rule stands in every checklist (`outputRule`) and the schemas hold it as a fixed text. A record named without a file type means `.json`. Evidence that names a Markdown record is refused; Markdown is only for platform files (README, CHANGELOG, agent rule files and the like).

**No extra documents:** write only the records a checkpoint names. Every other checkpoint is answered in the checklist itself: status plus one line of evidence, 300 characters at most (the schemas refuse longer text).

**Audits:** copy `templates/audit-result.template.json` to `docs/reviews/[gate]/audit-result.json`. One file per step, at most 2 rounds, no other report. After round 2 only Critical and Major findings are fixed; Minor findings become issues.

In the project:

1. Copy the folder in, then pin the map version: set `tailoredFrom` to the copied `checklistVersion`.
   `checklistVersion` is the Architecture Map version (Example: 2.5.485); kits copied before 2.5.485 all say 1.0.0, so compare their checkpoints instead.
2. Fill `status` (open · pass · fail · n/a), `evidence`, `reason`, `checkedOn` and `checkedBy` per checkpoint.
3. Validate every file on every pull request: a checklist against the schema in its folder, a record against the schema of its name in `master-files/`, or against `master-files/record.schema.json` when it has no schema of its own; a phase gate passes with 0 `open` and 0 `fail`.

4. Write the project's master files to match the schemas in `master-files/`: `docs/planning/master-index.json`, `design/architecture/nodes.json`, `design/architecture/arrows.json`, `design/architecture/diagrams.json`, `design/frontend/icons.json`. A schema checks one file at a time; unique IDs and links between files are checked by the project's own pipeline script (Implementation › Foundation › Pipeline & Environments 3.16).

DrawDB diagrams (design/db/erd/), on every pull request that changes them — engine-neutral, the engine is read from the file:

```
python3 tools/workshop-kit/drawdb/check_levels.py conceptual design/db/erd/conceptual.json --glossary <glossary export>
python3 tools/workshop-kit/drawdb/check_levels.py logical    design/db/erd/logical.json  --against design/db/erd/conceptual.json --glossary <glossary export>
python3 tools/workshop-kit/drawdb/check_levels.py physical   design/db/erd/physical.json --against design/db/erd/logical.json --technical <technical columns>
python3 tools/workshop-kit/drawdb/check_levels.py --self-test
```

Each level is drawn in two passes in the same file: add `--pass outline` for pass 1 (Conceptual outline · Logical key-based · Physical transformation, tagged v0.N.0); pass 2 (default `--pass full`) ends at v1.0.0.

The schemas run in any JSON Schema 2020-12 validator; `check_levels.py` needs Python 3 + the `jsonschema` package and adds the checks a schema cannot express. Each finding carries the B mark of the bad example on the map page.

All ten phases have their JSON files.
