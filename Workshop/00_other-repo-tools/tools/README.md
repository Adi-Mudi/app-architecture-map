# Project tools kit

**New project:** copy this one `tools/` folder into the project's root. Nothing to rename.
**Project that already has `tools/`:** do not paste over it, filled results would be lost. Run the updater (step 4).

Everything here is generated from the Architecture Map pages — never edit it in this repository.

```
tools/
├── update_kit.py             updates a project's existing tools/ folder and keeps its results
├── kit-manifest.json         kit version + fingerprint of every kit file, so edited files are recognised
├── work-order.json           where to start: every work-order card (map → phase → tab), + work-order.schema.json
├── structure/                folder standard: structure.json + structure.schema.json
├── drawdb/                   DrawDB level schemas: conceptual · logical · physical .schema.json, engine-types.json
│                             (types per domain for every DrawDB engine), check_levels.py, examples/ (good + bad)
└── checklists/               one folder per phase, each with its own checklist.schema.json
    ├── overview/             2 tab files (overall flow incl. adding a library, app architecture)
    ├── agents/               9 tab files
    ├── requirements/         9 tab files
    ├── design/               12 tab files
    ├── implementation/       13 tab files
    ├── testing/              13 tab files
    ├── review/               7 tab files
    ├── release/              11 tab files
    └── maintenance/          11 tab files
```

Start at `work-order.json` → `startHere`; each step names its cadence, entry and exit gate.

In the project:

1. Copy the folder in once, then pin the map version: set `tailoredFrom` to the copied `checklistVersion`.
   `checklistVersion` is the Architecture Map version (Example: 2.5.485); kits copied before 2.5.485 all say 1.0.0, so compare their checkpoints instead.
2. Fill `status` (open · pass · fail · n/a), `evidence`, `reason`, `checkedOn` and `checkedBy` per checkpoint.
3. Validate every file against the schema in its folder on every pull request; a phase gate passes with 0 `open` and 0 `fail`.
4. To upgrade an existing project, run the updater from the new kit. The first command only shows the changes:

   ```
   python3 <new kit>/tools/update_kit.py <project>/tools
   python3 <new kit>/tools/update_kit.py <project>/tools --apply
   ```

   Results stay with their checkpoint; a changed pass condition sets it back to `open`. Files edited in the project are kept and listed;
   take the kit version of one with `--replace <file>`. Results without a place are saved in `update-report-<version>.json`. Nothing is deleted.

DrawDB diagrams (design/db/erd/), on every pull request that changes them — engine-neutral, the engine is read from the file:

```
python3 tools/drawdb/check_levels.py conceptual design/db/erd/conceptual.json --glossary <glossary export>
python3 tools/drawdb/check_levels.py logical    design/db/erd/logical.json  --against design/db/erd/conceptual.json --glossary <glossary export>
python3 tools/drawdb/check_levels.py physical   design/db/erd/physical.json --against design/db/erd/logical.json --technical <technical columns>
python3 tools/drawdb/check_levels.py --self-test
```

Each level is drawn in two passes in the same file: add `--pass outline` for pass 1 (Conceptual outline · Logical key-based · Physical transformation, tagged v0.N.0); pass 2 (default `--pass full`) ends at v1.0.0.

The schemas run in any JSON Schema 2020-12 validator; `check_levels.py` needs Python 3 + the `jsonschema` package and adds the checks a schema cannot express. Each finding carries the B mark of the bad example on the map page.

Rebuild in this repository: `python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py all`
All ten phases have their JSON files.
