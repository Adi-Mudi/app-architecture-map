# Project tools kit

Copy this whole folder into a project's root and rename it `tools/`.
Everything here is generated from the Architecture Map pages — never edit it in this repository.

```
00_other-repo-tools/          → becomes tools/ in the project
├── work-order.json           where to start: every work-order card (map → phase → tab), + work-order.schema.json
├── structure/                folder standard: structure.json + structure.schema.json
└── checklists/               one folder per phase, each with its own checklist.schema.json
    ├── agents/               9 tab files
    ├── requirements/         9 tab files
    ├── design/               12 tab files
    ├── implementation/       13 tab files
    └── testing/              13 tab files
```

Start at `work-order.json` → `startHere`; each step names its cadence, entry and exit gate.

In the project:

1. Copy the folder in once, then pin the map version: set `tailoredFrom` to the copied `checklistVersion`.
2. Fill `status` (open · pass · fail · n/a), `evidence`, `reason`, `checkedOn` and `checkedBy` per checkpoint.
3. Validate every file against the schema in its folder on every pull request; a phase gate passes with 0 `open` and 0 `fail`.
4. To upgrade, compare the project copy with the new kit and carry the filled fields across; never overwrite them.

Rebuild in this repository: `python3 Workshop/00_workshop-tools/html-to-json-converter/html_to_json.py all`
Review, Release and Maintenance checklists are added when those phases are audited.
