"""Size tiers for features and small items, written once here and carried by tools/workshop-kit/sequence/work-order.json and implementation-flow-checklist.json."""
import os, json

SIZE_TIERS = {
    "rule": "Every issue carries 1 size tier before work starts. All tiers run the same 7 build steps and the same pull request checks; a step with nothing to change is n/a with 1 line of reason. An item that grows past its tier is re-tiered on the issue before the next commit.",
    "tiers": [
        {"tier": "S", "limit": "≤ 1 working day with 0 new screens, 0 contract changes, 0 schema changes and 0 new settings or permissions", "path": "Issue and pull request; the acceptance criterion and test name stand on the issue and in the traceability matrix row; 0 spec files"},
        {"tier": "M", "limit": "≤ 5 working days, 1 slice, with ≤ 1 contract change set on an existing screen or operation", "path": "Short spec with 4 sections (goal, acceptance criteria with IDs, test list, impact list), then the feature loop"},
        {"tier": "L", "limit": "Everything above tier M, and every item with a tier L trigger whatever its size", "path": "Full spec with 13 sections, locks reopened where the change touches them, then the feature loop"},
    ],
    "tierLTriggers": ["a new screen", "a new API operation", "a new table", "a new permission", "a new kind of personal data", "a payment step", "a security control"],
    "grouping": [
        "Tier S and M items of one area sit under 1 parent issue",
        "A parent issue holds ≤ the child limit recorded on it (Example: 10) and is planned to finish in 1 iteration",
        "Each child has its own issue, pull request, tests and traceability matrix row",
        "Independent children may be built at the same time after an independence check; children that depend on each other or share a part are built in order, and shared parts merge first",
        "Children merge one at a time, each updated to the latest main and tested again; 1 pull request holds 1 child",
        "Each child brings its own unit, integration and contract tests in its own isolated pipeline; after the last child merges, the combined integration, end-to-end and regression tests pass with the flag on",
        "Children that form one user-visible change stay behind 1 flag until the last child is merged, then ship in the same release",
        "The release change list names every child of each parent issue in the release",
    ],
    "checkpoints": [
        {"file": "checklists/01_overview/01_overall-flow.json", "subtab": "06_adding-a-feature-later", "ids": ["1.8", "1.9", "1.10", "1.11", "1.12", "1.13", "1.14", "1.15", "1.16"]},
        {"file": "checklists/04_requirements/08_feature-spec.json", "subtab": "01_overview", "ids": ["2.2", "2.6", "2.7", "2.8", "2.9", "2.10", "2.11", "2.12", "2.13", "2.14", "2.15", "2.16", "2.17", "2.18", "2.19", "2.20", "2.21", "2.22", "2.23", "2.24"]},
        {"file": "checklists/04_requirements/09_handoff-checklist.json", "subtab": "01_handoff-checklist", "ids": ["6.15", "6.16", "6.17", "6.18", "6.19", "6.20", "6.21"]},
        {"file": "checklists/06_implementation/06_build-order.json", "subtab": "01_vertical-slice", "ids": ["3.11", "3.12", "3.13", "3.14", "3.15", "3.16", "3.17", "3.18", "3.19", "3.20", "3.21", "3.22", "3.23", "3.24", "3.25", "3.26", "3.27", "3.28", "3.29", "3.30", "3.31", "3.32", "3.33", "3.34", "3.35", "3.36", "3.37", "3.38", "3.39", "3.40", "3.41", "3.42", "3.43", "3.44", "3.45", "3.46", "3.47", "3.48", "3.49", "3.50", "3.51", "3.52", "3.53", "3.54", "3.55", "3.56", "3.57", "3.58", "3.59", "3.60", "3.61", "3.62", "3.63", "3.64", "3.65", "3.66", "3.67", "3.68", "3.69", "3.70", "3.71", "4.1", "4.8", "4.9", "4.10", "4.11", "4.12", "4.13", "4.14", "4.15", "4.16", "4.17", "4.18", "4.19", "4.20", "4.21", "4.22", "4.23", "4.24"]},
        {"file": "checklists/06_implementation/06_build-order.json", "subtab": "02_seven-steps", "ids": ["4.8", "4.9", "4.10"]},
    ],
}

T = {"type": "string", "minLength": 1}
SCHEMA = {"description": "Size tiers S, M and L: limits, paths, tier L triggers, grouping of small items under 1 parent issue, and the checkpoints that hold them.",
          "type": "object", "additionalProperties": False, "required": ["rule", "tiers", "tierLTriggers", "grouping", "checkpoints"],
          "properties": {"rule": T,
                         "tiers": {"type": "array", "minItems": 3, "maxItems": 3, "items": {"type": "object", "additionalProperties": False, "required": ["tier", "limit", "path"], "properties": {"tier": {"enum": ["S", "M", "L"]}, "limit": T, "path": T}}},
                         "tierLTriggers": {"type": "array", "minItems": 1, "items": T},
                         "grouping": {"type": "array", "minItems": 1, "items": T},
                         "checkpoints": {"type": "array", "minItems": 1, "items": {"type": "object", "additionalProperties": False, "required": ["file", "subtab", "ids"], "properties": {"file": {"type": "string", "pattern": "^checklists/[0-9]{2}_[a-z-]+/[0-9]{2}_[a-z-]+\\.json$"}, "subtab": T, "ids": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": "^[0-9]+\\.[0-9]+$"}}}}}}}


def checked(kit):
    for ref in SIZE_TIERS["checkpoints"]:
        d = json.load(open(os.path.join(kit, ref["file"]), encoding="utf-8"))
        sub = [s for s in d["subtabs"] if s["subtab"] == ref["subtab"]]
        assert sub, f"size tiers: no subtab {ref['subtab']} in {ref['file']}"
        have = {c["id"] for lv in sub[0]["levels"] for g in lv["groups"] for c in g["checkpoints"]}
        missing = [i for i in ref["ids"] if i not in have]
        assert not missing, f"size tiers: {ref['file']}#{ref['subtab']} has no checkpoint {missing}"
    return SIZE_TIERS
