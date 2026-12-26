"""Builds 00_other-repo-tools/fullstack/tools/workshop-kit/drawdb/: one JSON Schema per model level (conceptual, logical, physical)
for DrawDB exports, the engine-type table for every DrawDB engine, and good / bad test files.
Engine-neutral: no engine is the choice; the physical schema accepts every DrawDB engine and checks types
against that engine's own DrawDB type list. Source data: drawdb-source.json (read from the DrawDB source).
Ends by running check_levels.py --self-test: good files 0 errors, bad files raise exactly the expected marks."""
import os, json, copy, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.normpath(os.path.join(HERE, "..", "..", "02_workshop-fullstack"))
OUT = os.path.join(WS, "..", "00_other-repo-tools", "fullstack", "tools", "workshop-kit", "drawdb")
SRC = json.load(open(os.path.join(HERE, "drawdb-source.json"), encoding="utf-8"))
ENGINES = SRC["engines"]                     # mysql · postgresql · sqlite · transactsql · oraclesql · mariadb
TYPES = SRC["types"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from map_version import map_version
VER = map_version()  # root version.js
os.makedirs(os.path.join(OUT, "examples"), exist_ok=True)

# ---------------------------------------------------------------- domains (Logical 6.4) and engine types per domain
DOMAINS = ["identifier", "code", "text", "amount", "decimal", "count", "date", "instant", "boolean", "binary", "document"]
DOMAIN_TEXT = {
    "identifier": "surrogate or business key value",
    "code": "short coded value from a fixed list (status, currency code)",
    "text": "free text",
    "amount": "money in integer minor units (ISO 4217 exponent) — exact, never binary float",
    "decimal": "exact decimal such as a rate or percentage — never binary float",
    "count": "whole number",
    "date": "calendar date without time (ISO 8601 date)",
    "instant": "point in time stored in UTC with zone handling (ISO 8601 / RFC 3339)",
    "boolean": "true / false",
    "binary": "bytes (files, hashes)",
    "document": "JSON document — only where Select 8.7 (JSON use rule) allows it",
}
# engine type sets per domain; every type is in that engine's DrawDB type list (checked below)
DT = {
 "postgresql": {"identifier": ["BIGINT", "INTEGER", "UUID"], "code": ["TEXT", "VARCHAR", "CHAR"], "text": ["TEXT", "VARCHAR"],
                "amount": ["BIGINT", "INTEGER", "NUMERIC", "DECIMAL"], "decimal": ["NUMERIC", "DECIMAL"], "count": ["SMALLINT", "INTEGER", "BIGINT"],
                "date": ["DATE"], "instant": ["TIMESTAMPTZ"], "boolean": ["BOOLEAN"], "binary": ["BYTEA"], "document": ["JSONB", "JSON"]},
 "mysql":      {"identifier": ["BIGINT", "INTEGER", "BINARY", "CHAR"], "code": ["VARCHAR", "CHAR"], "text": ["VARCHAR", "TEXT"],
                "amount": ["BIGINT", "INTEGER", "DECIMAL", "NUMERIC"], "decimal": ["DECIMAL", "NUMERIC"], "count": ["TINYINT", "SMALLINT", "MEDIUMINT", "INTEGER", "BIGINT"],
                "date": ["DATE"], "instant": ["TIMESTAMP", "DATETIME"], "boolean": ["BOOLEAN"], "binary": ["VARBINARY", "BLOB"], "document": ["JSON"]},
 "mariadb":    {"identifier": ["BIGINT", "INTEGER", "UUID", "BINARY", "CHAR"], "code": ["VARCHAR", "CHAR"], "text": ["VARCHAR", "TEXT"],
                "amount": ["BIGINT", "INTEGER", "DECIMAL", "NUMERIC"], "decimal": ["DECIMAL", "NUMERIC"], "count": ["TINYINT", "SMALLINT", "MEDIUMINT", "INTEGER", "BIGINT"],
                "date": ["DATE"], "instant": ["TIMESTAMP", "DATETIME"], "boolean": ["BOOLEAN"], "binary": ["VARBINARY", "BLOB"], "document": ["JSON"]},
 "sqlite":     {"identifier": ["INTEGER", "TEXT", "BLOB"], "code": ["TEXT", "VARCHAR"], "text": ["TEXT", "VARCHAR"],
                "amount": ["INTEGER"], "decimal": ["TEXT", "INTEGER"], "count": ["INTEGER"],
                "date": ["DATE", "TEXT"], "instant": ["DATETIME", "TIMESTAMP", "INTEGER"], "boolean": ["BOOLEAN", "INTEGER"], "binary": ["BLOB"], "document": ["TEXT"]},
 "transactsql":{"identifier": ["BIGINT", "INTEGER", "UNIQUEIDENTIFIER"], "code": ["NVARCHAR", "VARCHAR", "NCHAR", "CHAR"], "text": ["NVARCHAR", "VARCHAR"],
                "amount": ["BIGINT", "INTEGER", "DECIMAL", "NUMERIC"], "decimal": ["DECIMAL", "NUMERIC"], "count": ["TINYINT", "SMALLINT", "INTEGER", "BIGINT"],
                "date": ["DATE"], "instant": ["DATETIMEOFFSET"], "boolean": ["BIT"], "binary": ["VARBINARY"], "document": ["JSON", "NVARCHAR"]},
 "oraclesql":  {"identifier": ["NUMBER", "INTEGER", "RAW"], "code": ["VARCHAR2", "NVARCHAR2", "CHAR"], "text": ["VARCHAR2", "NVARCHAR2", "CLOB"],
                "amount": ["NUMBER", "INTEGER"], "decimal": ["NUMBER"], "count": ["NUMBER", "INTEGER"],
                "date": ["DATE"], "instant": ["TIMESTAMP"], "boolean": ["BOOLEAN", "NUMBER"], "binary": ["BLOB", "RAW"], "document": ["JSON"]},
}
NOTES = {
 "sqlite": "No native date or zone type: date stored as ISO 8601 text or DATE affinity; instant stored in UTC (DATETIME text or INTEGER epoch) per the Select UTC lock; decimal stored as exact text or scaled INTEGER — REAL never.",
 "oraclesql": "DrawDB lists TIMESTAMP only: an instant column is stored in UTC per the Select UTC lock.",
 "mysql": "TIMESTAMP is stored in UTC; DATETIME has no zone and is allowed only with the Select UTC lock.",
 "mariadb": "TIMESTAMP is stored in UTC; DATETIME has no zone and is allowed only with the Select UTC lock.",
 "postgresql": "", "transactsql": "",
}
for e, m in DT.items():
    for d, ts in m.items():
        bad = [t for t in ts if t not in TYPES[e]]
        assert not bad, f"{e}.{d}: {bad} not in the DrawDB type list"
    assert set(m) == set(DOMAINS), e
FLOATS = {"FLOAT", "DOUBLE", "REAL", "DOUBLE PRECISION", "MONEY", "SMALLMONEY"}
for e in ENGINES:
    for d in ("amount", "decimal"): assert not FLOATS & set(DT[e][d]), (e, d)

engine_types = {"$schema": "./engine-types.schema.json", "version": VER, "source": SRC["source"],
    "domains": [{"domain": d, "meaning": DOMAIN_TEXT[d]} for d in DOMAINS],
    "engines": {e: {"drawdbTypes": TYPES[e], "typesPerDomain": DT[e], "note": NOTES[e]} for e in ENGINES},
    "generic": {"drawdbTypes": TYPES["generic"]}}

# ---------------------------------------------------------------- DrawDB base schema (transcribed from src/data/schemas.js)
ID = {"type": ["integer", "string"]}
COLOR = {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"}
FIELD = {"type": "object", "required": ["id", "name", "type", "default", "check", "primary", "unique", "increment", "comment"],
         "properties": {"id": ID, "name": {"type": "string"}, "type": {"type": "string"}, "default": {"type": ["string", "number", "boolean"]},
                        "check": {"type": "string"}, "primary": {"type": "boolean"}, "unique": {"type": "boolean"}, "notNull": {"type": "boolean"},
                        "increment": {"type": "boolean"}, "comment": {"type": "string"}, "size": {"type": ["string", "number"]},
                        "values": {"type": "array", "items": {"type": "string"}}}}
INDEX = {"type": "object", "required": ["name", "unique", "fields"],
         "properties": {"name": {"type": "string"}, "unique": {"type": "boolean"}, "fields": {"type": "array", "items": {"type": "string"}}}}
TABLE = {"type": "object", "required": ["id", "name", "x", "y", "fields", "comment", "indices", "color"],
         "properties": {"id": ID, "name": {"type": "string"}, "x": {"type": "number"}, "y": {"type": "number"}, "fields": {"type": "array", "items": {"$ref": "#/$defs/field"}},
                        "comment": {"type": "string"}, "indices": {"type": "array", "items": {"$ref": "#/$defs/index"}},
                        "uniqueConstraints": {"type": "array"}, "color": COLOR}}
REL = {"type": "object", "required": ["startTableId", "startFieldId", "endTableId", "endFieldId", "name", "cardinality", "updateConstraint", "deleteConstraint", "id"],
       "properties": {"id": ID, "name": {"type": "string"}, "startTableId": ID, "startFieldId": ID, "endTableId": ID, "endFieldId": ID,
                      "cardinality": {"enum": ["one_to_one", "one_to_many", "many_to_one"]},
                      "updateConstraint": {"enum": ["No action", "Restrict", "Cascade", "Set null", "Set default"]},
                      "deleteConstraint": {"enum": ["No action", "Restrict", "Cascade", "Set null", "Set default"]},
                      "startParticipation": {"enum": ["mandatory", "optional"]}, "endParticipation": {"enum": ["mandatory", "optional"]}}}
NOTE = {"type": "object", "required": ["id", "x", "y", "title", "content", "color", "height"],
        "properties": {"id": {"type": "integer"}, "title": {"type": "string"}, "content": {"type": "string"}}}
AREA = {"type": "object", "required": ["id", "name", "x", "y", "width", "height", "color"], "properties": {"name": {"type": "string"}}}

def mk(title, level, desc, rules):
    s = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": f"{level}.schema.json", "title": title,
         "description": desc + " Built on the DrawDB export schema (src/data/schemas.js). Each rule carries x-mark = the B mark on the map's bad example and x-checkpoint = the map checkpoint.",
         "x-version": VER, "type": "object", "required": ["title", "tables", "relationships", "notes", "subjectAreas"],
         "properties": {"title": {"type": "string"}, "database": {"type": "string"}, "tables": {"type": "array", "items": {"$ref": "#/$defs/table"}},
                        "relationships": {"type": "array", "items": {"$ref": "#/$defs/relationship"}}, "notes": {"type": "array", "items": {"$ref": "#/$defs/note"}},
                        "subjectAreas": {"type": "array", "items": AREA}, "types": {"type": "array"}, "enums": {"type": "array"}},
         "allOf": rules,
         "$defs": {"field": FIELD, "index": INDEX, "table": TABLE, "relationship": REL, "note": NOTE}}
    return s

def R(mark, cp, desc, schema):
    r = dict(schema); r["x-mark"] = mark; r["x-checkpoint"] = cp; r["description"] = desc; return r
def each_table(s): return {"properties": {"tables": {"items": s}}}
def each_field(s): return each_table({"properties": {"fields": {"items": s}}})
def each_rel(s): return {"properties": {"relationships": {"items": s}}}
def title_rule(level, cp):
    return R("FMT", cp, f"Title = database · {level} · vMAJOR.MINOR.PATCH · YYYY-MM-DD (Select 3.7).",
             {"properties": {"title": {"pattern": f"^.+ · {level} · v[0-9]+\\.[0-9]+\\.[0-9]+ · [0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}$"}}})
LEGEND = R("FMT", "", "At least 1 note whose title starts with Legend (Select 3.5).",
           {"properties": {"notes": {"contains": {"properties": {"title": {"pattern": "^Legend"}}}}}})
AREAS = R("FMT", "", "At least 1 subject area (Select 3.4).", {"properties": {"subjectAreas": {"minItems": 1}}})
GENERIC_DB = {"properties": {"database": {"const": "generic"}}}
VAGUE = "^(?!\\s*$)(?!(?i:has|have|having|related|related to|relates to|link|links|linked to|belongs|belongs to|is|of|rel|relationship)$).+$"
SCREEN = "^(?!.*(?i:screen|page|view|dashboard|report|response|request|dto|form|widget)$)(?!.*(?i:data)$).+$"
TOOL_TABLES = "^(?!(?i:databasechangelog|databasechangeloglock|flyway_schema_history|schema_migrations|schema_version|__efmigrationshistory|knex_migrations|alembic_version|django_migrations|ar_internal_metadata)$).+$"
REPEAT = "^(?!.*[a-z]_?[0-9]+$).+$"
LISTY = "^(?!.*(?i:_list|_csv|_ids|tags|list)$).+$"
DERIVED = "^(?!(?i:total|sum|count|avg|average|lifetime|computed|calc)[_ ])(?!.*[_ ](?i:total|sum|count|avg|average)$).+$"
AUDIT = "^(?!(?i:created_at|updated_at|deleted_at|created_by|updated_by|modified_at|version|row_version|sync_.*|last_synced.*)$).+$"
DOMAIN_RE = "^domain: (" + "|".join(DOMAINS) + ")\\b"
LINK_KINDS = "^((entity|junction|subtype|history|reference|singleton): .+|system: [^;]+; writer: .+)$"

conceptual = mk("Conceptual DrawDB export — level schema", "conceptual",
  "Conceptual model: business entities, one identity field in words per box, verb lines with cardinality and optionality; no types, keys, settings, enums or indexes.", [
  R("B1", "Conceptual 9.1", "Database Generic (or not set — DrawDB's default).", GENERIC_DB),
  title_rule("conceptual", "Conceptual 8.1"),
  R("B2", "Conceptual 9.2", "No surrogate key fields (id, *_id, *Id).", each_field({"properties": {"name": {"pattern": "^(?!(?i:id)$)(?!.*(_id|Id|ID)$).+$"}}})),
  R("B3", "Conceptual 9.3 · 9.3", "Fields are written in words: at least 2 words, no underscore — attribute and column names fail.",
    each_field({"properties": {"name": {"pattern": "^[^_]*\\S\\s+\\S[^_]*$"}}})),
  R("B4", "Conceptual 9.4", "Type and size empty.", each_field({"properties": {"type": {"const": ""}, "size": {"enum": ["", None]}}})),
  R("B5", "Conceptual 9.5", "primary, unique, notNull and increment false.",
    each_field({"properties": {"primary": {"const": False}, "unique": {"const": False}, "notNull": {"const": False}, "increment": {"const": False}}})),
  R("B6", "Conceptual 9.6", "Default and check empty.", each_field({"properties": {"default": {"const": ""}, "check": {"const": ""}}})),
  R("B7", "Conceptual 9.7", "No audit or sync fields.", each_field({"properties": {"name": {"pattern": AUDIT}}})),
  R("B8", "Conceptual 9.8", "No derived-value names (total, count, average …).", each_field({"properties": {"name": {"pattern": DERIVED}}})),
  R("B9", "Conceptual 9.9", "Enums and custom types 0; no status field.",
    {"properties": {"enums": {"maxItems": 0}, "types": {"maxItems": 0}}, **each_field({"properties": {"name": {"pattern": "^(?!(?i:status|state|.*_status|.*_state)$).+$"}}})}),
  R("B10", "Conceptual 9.10", "Delete and update rules left at No action.",
    each_rel({"properties": {"deleteConstraint": {"const": "No action"}, "updateConstraint": {"const": "No action"}}})),
  R("B12", "Conceptual 9.12", "Every line has a verb name that is not vague.", each_rel({"properties": {"name": {"pattern": VAGUE}}})),
  R("B13", "Conceptual 9.13", "No list-shaped fields (tags, *_list, *_ids).", each_field({"properties": {"name": {"pattern": LISTY}}})),
  R("B14", "Conceptual 9.14", "No screen- or message-shaped box names.", each_table({"properties": {"name": {"pattern": SCREEN}}})),
  R("B15", "Conceptual 9.15", "Indexes and unique constraints 0.",
    each_table({"properties": {"indices": {"maxItems": 0}, "uniqueConstraints": {"maxItems": 0}}})),
  R("FMT", "Conceptual 8.5 · 5.16", "Every line sets startParticipation and endParticipation.",
    each_rel({"required": ["startParticipation", "endParticipation"]})),
  R("FMT", "Conceptual 8.2", "Box names are business nouns: start with a capital, no underscore.",
    each_table({"properties": {"name": {"pattern": "^[A-Z][A-Za-z0-9 ]*$"}}})),
  LEGEND, AREAS])

logical = mk("Logical DrawDB export — level schema", "logical",
  "Logical model: tables, keys, foreign keys, delete rules, a domain in every field comment; technology-independent (Generic types only, no indexes).", [
  R("B1", "Logical 12.1", "Database Generic (or not set).", GENERIC_DB),
  title_rule("logical", "Logical 11.1"),
  R("B2", "Logical 12.2", "Types from DrawDB's Generic list only (engine-only types such as SERIAL, JSONB, NVARCHAR, VARCHAR2, TINYINT, MONEY fail).",
    each_field({"properties": {"type": {"enum": [t for t in TYPES["generic"] if t not in ("NUMBER", "VARCHAR2", "NCLOB")]}}})),
  R("B3", "Logical 12.3", "No size 255 by habit.", each_field({"properties": {"size": {"not": {"enum": ["255", 255]}}}})),
  R("B4", "Logical 12.4", "Indexes 0.", each_table({"properties": {"indices": {"maxItems": 0}}})),
  R("B5", "Logical 12.5", "Every table has a primary field.", each_table({"properties": {"fields": {"contains": {"properties": {"primary": {"const": True}}, "required": ["primary"]}}}})),
  R("B9", "Logical 12.9", "No numbered field sets (phone1, phone_2).", each_field({"properties": {"name": {"pattern": REPEAT}}})),
  R("B10", "Logical 12.10", "No list fields; JSON only on domain: document.",
    each_field({"allOf": [{"properties": {"name": {"pattern": LISTY}}},
                          {"if": {"properties": {"type": {"const": "JSON"}}}, "then": {"properties": {"comment": {"pattern": "^domain: document\\b"}}}}]})),
  R("B11", "Logical 12.11", "No derived-value names (a stored total needs its ADR and a domain comment naming it).", each_field({"properties": {"name": {"pattern": DERIVED}}})),
  R("B12", "Logical 12.12", "No entity-attribute-value tables.", each_table({"properties": {"name": {"pattern": "^(?!.*(?i:eav|entity_attribute_value|attribute_value|key_value)).+$"}}})),
  R("B14", "Logical 12.14", "Every field comment starts with domain: and one of the domains.", each_field({"properties": {"comment": {"pattern": DOMAIN_RE}}})),
  R("B15", "Logical 12.15 · 12.2", "Every table comment starts with one of 7 kinds: entity: / junction: / subtype: / history: / reference: / singleton: <Conceptual box or line>, or system: <purpose>; writer: <component> for an app-owned System table.",
    each_table({"properties": {"comment": {"pattern": LINK_KINDS}}})),
  R("B16", "Logical 12.16", "No tables a tool creates (migration history and lock tables); every system: table sits inside the System subject area and only system: tables sit there.", each_table({"properties": {"name": {"pattern": TOOL_TABLES}}})),
  R("FMT", "Logical 6.17", "Table and column names in snake_case.",
    each_table({"properties": {"name": {"pattern": "^[a-z][a-z0-9_]*$"}, "fields": {"items": {"properties": {"name": {"pattern": "^[a-z][a-z0-9_]*$"}}}}}})),
  R("FMT", "Logical 11.6", "Every line has a name.", each_rel({"properties": {"name": {"minLength": 1}}})),
  R("FMT", "Logical 11.8", "notNull set on every field.", each_field({"required": ["notNull"]})),
  LEGEND, AREAS])

SQL_RESERVED = sorted(set("""all alter and any as asc between both by case cast check column constraint create cross current current_date current_time
current_timestamp current_user date day default delete desc distinct drop else end except exists false fetch for foreign from full grant group having
hour in index inner insert intersect interval into is join key leading left like limit minute month natural not null of offset on or order outer
position primary range references right row rows second select session_user set some table then time timestamp to trailing true union unique
update user using value values when where window with year""".split()))
engine_if = [{"if": {"properties": {"database": {"const": e}}, "required": ["database"]},
              "then": each_field({"properties": {"type": {"enum": TYPES[e]}}})} for e in ENGINES]
physical = mk("Physical DrawDB export — level schema", "physical",
  "Physical model: the engine locked in Select 9.1 (any DrawDB engine), engine types from that engine's DrawDB list, named constraints and indexes, the domain kept in every field comment.", [
  R("B1", "Physical 9.1", "Database set to a DrawDB engine (not Generic); every field typed from that engine's DrawDB list.",
    {"required": ["database"], "properties": {"database": {"enum": ENGINES}}, "allOf": engine_if + [each_field({"properties": {"type": {"minLength": 1}}})]}),
  title_rule("physical", "Physical 8.1"),
  R("B3", "Physical 9.3", "No size 255 by habit.", each_field({"properties": {"size": {"not": {"enum": ["255", 255]}}}})),
  R("B8", "Physical 9.8 · 9.4", "Index names ix_ / uq_; line names fk_ (constraint names from the Select rule).",
    {**each_table({"properties": {"indices": {"items": {"properties": {"name": {"pattern": "^(ix|uq)_[a-z0-9_]+$"}}}}}}),
     **each_rel({"properties": {"name": {"pattern": "^fk_[a-z0-9_]+$"}}})}),
  R("B13", "Physical 9.13", "No SQL reserved word (ISO/IEC 9075) as a table or column name.",
    each_table({"properties": {"name": {"not": {"enum": SQL_RESERVED}}, "fields": {"items": {"properties": {"name": {"not": {"enum": SQL_RESERVED}}}}}}})),
  R("B14", "Physical 9.14", "JSON-type columns only on domain: document.",
    each_field({"if": {"properties": {"type": {"enum": ["JSON", "JSONB"]}}}, "then": {"properties": {"comment": {"pattern": "^domain: document\\b"}}}})),
  R("B15", "Physical 9.15", "No tool tables drawn by hand.", each_table({"properties": {"name": {"pattern": TOOL_TABLES}}})),
  R("FMT", "Physical 8.2 · 9.8", "Domain kept in every field comment (copied from Logical) so types can be checked per domain.",
    each_field({"properties": {"comment": {"pattern": DOMAIN_RE}}})),
  R("FMT", "Physical 8.8", "Table comment kept from Logical (entity: / junction: / …).", each_table({"properties": {"comment": {"pattern": LINK_KINDS}}})),
  R("FMT", "Physical 8.3", "notNull set on every field.", each_field({"required": ["notNull"]})),
  R("FMT", "Physical 8.4", "Table and column names in snake_case.",
    each_table({"properties": {"name": {"pattern": "^[a-z][a-z0-9_]*$"}, "fields": {"items": {"properties": {"name": {"pattern": "^[a-z][a-z0-9_]*$"}}}}}})),
  LEGEND, AREAS])

ET_SCHEMA = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": "Engine types per domain for every DrawDB engine", "type": "object",
  "required": ["version", "source", "domains", "engines", "generic"],
  "properties": {"version": {"type": "string"}, "source": {"type": "string"},
    "domains": {"type": "array", "items": {"type": "object", "required": ["domain", "meaning"]}},
    "engines": {"type": "object", "propertyNames": {"enum": ENGINES}, "additionalProperties": {"type": "object", "required": ["drawdbTypes", "typesPerDomain", "note"],
       "properties": {"typesPerDomain": {"type": "object", "propertyNames": {"enum": DOMAINS}, "additionalProperties": {"type": "array", "items": {"type": "string"}}}}}},
    "generic": {"type": "object"}}}

# ---------------------------------------------------------------- example files (generic shop) — good passes, bad raises the marks
n = [0]
def nid(): n[0] += 1; return f"x{n[0]}"
def fld(name, type="", **k):
    f = {"id": nid(), "name": name, "type": type, "default": "", "check": "", "primary": False, "unique": False, "notNull": False, "increment": False, "comment": ""}
    f.update(k); return f
def tbl(name, fields, comment="", indices=None, x=0):
    return {"id": nid(), "name": name, "x": x, "y": 0, "fields": fields, "comment": comment, "indices": indices or [], "color": "#175e7a"}
def rel(name, s, sf, e, ef, card="many_to_one", sp="mandatory", ep="optional", dele="No action", upd="No action"):
    return {"id": nid(), "name": name, "startTableId": s["id"], "startFieldId": sf["id"], "endTableId": e["id"], "endFieldId": ef["id"],
            "cardinality": card, "startParticipation": sp, "endParticipation": ep, "updateConstraint": upd, "deleteConstraint": dele}
def doc(title, tables, rels, db=None, legend="Legend", enums=None, areas=None):
    d = {"title": title, "tables": tables, "relationships": rels,
         "notes": [{"id": 0, "x": 0, "y": 900, "title": f"{legend} · v1.0.0", "content": "Crow's foot; Order contains Product is many-to-many (resolved in Logical).", "color": "#fcf7ac", "height": 88}],
         "subjectAreas": [{"id": 0, "name": "Sales", "x": 0, "y": 0, "width": 900, "height": 600, "color": "#175e7a"}] + (areas or []), "types": [], "enums": enums or []}
    if db: d["database"] = db
    return d

# conceptual good
cu = fld("customer identity — one per email"); ci = tbl("Customer", [cu])
oi = fld("order identity — one per order number"); ol = fld("placed by customer"); oo = tbl("Order", [oi, ol])
pi = fld("product identity — one per catalogue code"); pp = tbl("Product", [pi])
si = fld("shop settings identity — one per shop"); ss = tbl("ShopSettings", [si])
C_GOOD = doc("shop · conceptual · v1.0.0 · 2026-12-09", [ci, oo, pp, ss], [rel("places", oo, ol, ci, cu)])
# conceptual bad (one item per mark)
b_id = fld("id", "BIGINT", primary=True); b_mail = fld("email", "VARCHAR", size=255, notNull=True)
cb = tbl("Customer", [b_id, b_mail, fld("country of residence", default="IN"), fld("created_at"), fld("total_spent"), fld("status"), fld("tags")],
         indices=[{"name": "ix_customer_email", "unique": True, "fields": ["email"]}])
ob = tbl("Order", [fld("order identity — one per order number"), fld("customer link")])
pb = tbl("Product", [fld("product identity — one per catalogue code"), fld("order link")])
op = tbl("OrderProduct", [fld("order link"), fld("product link")])
db_ = tbl("DashboardData", [fld("dashboard identity — one per user")])
C_BAD = doc("shop conceptual diagram", [cb, ob, pb, op, db_],
            [rel("has", ob, ob["fields"][1], cb, b_id, dele="Cascade"), rel("lists", op, op["fields"][0], ob, ob["fields"][0]),
             rel("is listed in", op, op["fields"][1], pb, pb["fields"][0])], db="postgresql", enums=[{"name": "customer_status", "values": ["active"]}])

# logical good
def L(name, type, dom, **k): return fld(name, type, comment=f"domain: {dom}", **k)
lc_id = L("customer_id", "BIGINT", "identifier", primary=True, notNull=True)
lc = tbl("customer", [lc_id, L("email", "TEXT", "text", unique=True, notNull=True), L("full_name", "TEXT", "text", notNull=True)], "entity: Customer")
lo_id = L("sales_order_id", "BIGINT", "identifier", primary=True, notNull=True); lo_cu = L("customer_id", "BIGINT", "identifier", notNull=True)
lo = tbl("sales_order", [lo_id, L("order_number", "TEXT", "code", unique=True, notNull=True), lo_cu, L("placed_at", "TIMESTAMP", "instant", notNull=True),
                         L("status", "TEXT", "code", notNull=True, check="status IN ('placed','shipped','closed')")], "entity: Order")
lp_id = L("product_id", "BIGINT", "identifier", primary=True, notNull=True)
lp = tbl("product", [lp_id, L("catalogue_code", "TEXT", "code", unique=True, notNull=True), L("product_name", "TEXT", "text", notNull=True)], "entity: Product")
ll_o = L("sales_order_id", "BIGINT", "identifier", primary=True, notNull=True); ll_p = L("product_id", "BIGINT", "identifier", primary=True, notNull=True)
ll = tbl("order_line", [ll_o, ll_p, L("quantity", "INT", "count", notNull=True, check="quantity > 0"), L("unit_price_minor", "BIGINT", "amount", notNull=True)],
         "junction: Order contains Product")
ls = tbl("shop_settings", [L("shop_settings_id", "TEXT", "code", primary=True, notNull=True, check="shop_settings_id = 'shop'"),
                           L("currency_code", "TEXT", "code", notNull=True)], "singleton: ShopSettings")
lj = tbl("job_run", [L("job_run_id", "BIGINT", "identifier", primary=True, notNull=True), L("job_name", "TEXT", "code", notNull=True),
                     L("started_at", "TIMESTAMP", "instant", notNull=True)], "system: one row per scheduled job run; writer: job scheduler", x=1100)
lsy = tbl("sync_cursor", [L("sync_cursor_id", "TEXT", "code", primary=True, notNull=True, check="sync_cursor_id = 'app'"),
                         L("synced_at", "TIMESTAMP", "instant", notNull=True)], "system: last successful sync point (1 row); writer: sync job", x=1100)
lsy["y"] = 400
lj["y"] = 100; lj["uniqueConstraints"] = [{"name": "job_run_job_name_started_at", "fields": ["job_name", "started_at"]}]
L_GOOD = doc("shop · logical · v1.0.0 · 2026-12-09", [lc, lo, lp, ll, ls, lj, lsy],
             [rel("places", lo, lo_cu, lc, lc_id, dele="Restrict"), rel("contains", ll, ll_o, lo, lo_id, dele="Cascade"),
              rel("is ordered in", ll, ll_p, lp, lp_id, dele="Restrict")], areas=[{"id": 1, "name": "D · System (app operation)", "x": 1000, "y": 0, "width": 600, "height": 600, "color": "#6b7280"}])
# logical bad
bl_id = fld("id", "SERIAL", primary=True, notNull=True)
bc = tbl("customer", [bl_id, fld("email", "VARCHAR", size=255, notNull=True, comment="domain: text"), fld("phone1", "TEXT", notNull=False, comment="domain: text"),
                      fld("phone2", "TEXT", notNull=False, comment="domain: text"), fld("tags", "JSONB", notNull=False, comment="domain: text"),
                      fld("cust_nm", "TEXT", notNull=True, comment="domain: text"), fld("lifetime_total", "BIGINT", notNull=True, comment="domain: amount"),
                      fld("note_text", "TEXT", notNull=False, comment="")],
         "entity: Customer", indices=[{"name": "ix_customer_email", "unique": False, "fields": ["email"]}])
bo = tbl("sales_order", [fld("customer_id", "BIGINT", notNull=True, comment="domain: identifier")], "entity: Order")
be = tbl("entity_attribute_value", [fld("eav_id", "BIGINT", primary=True, notNull=True, comment="domain: identifier")], "entity: Setting")
bt = tbl("databasechangelog", [fld("change_id", "TEXT", primary=True, notNull=True, comment="domain: code")], "reference: tool")
bs = tbl("app_settings_blob", [fld("app_settings_blob_id", "BIGINT", primary=True, notNull=True, comment="domain: identifier")], "")
bj = tbl("sync_state", [fld("sync_state_id", "BIGINT", primary=True, notNull=True, comment="domain: identifier")], "system: last sync point per device; writer: sync job")
L_BAD = doc("shop logical diagram", [bc, bo, be, bt, bs, bj], [], db="postgresql")

def physical_from(logical, engine):
    d = copy.deepcopy(logical); d["database"] = engine; d["title"] = d["title"].replace("logical", "physical")
    for t in d["tables"]:
        for f in t["fields"]:
            f["type"] = DT[engine][f["comment"].split()[1]][0]
    names = {t["id"]: t for t in d["tables"]}
    for r in d["relationships"]:
        child, parent = names[r["startTableId"]], names[r["endTableId"]]
        r["name"] = f"fk_{child['name']}_{parent['name']}"
        fk = next(f for f in child["fields"] if f["id"] == r["startFieldId"])
        if not any(i["fields"][:1] == [fk["name"]] for i in child["indices"]) and child["fields"][0]["id"] != fk["id"]:
            child["indices"].append({"name": f"ix_{child['name']}_{fk['name']}", "unique": False, "fields": [fk["name"]]})
    for t in d["tables"]:
        for f in t["fields"]:
            if f["unique"] and not f["primary"]:
                t["indices"].append({"name": f"uq_{t['name']}_{f['name']}", "unique": True, "fields": [f["name"]]})
    return d
P_GOOD = {e: physical_from(L_GOOD, e) for e in ENGINES}
def key_based(logical):
    d = copy.deepcopy(logical); d["title"] = d["title"].replace("v1.0.0", "v0.1.0")
    links = {r["startFieldId"] for r in d["relationships"]}
    for t in d["tables"]: t["fields"] = [f for f in t["fields"] if f["primary"] or f["unique"] or f["id"] in links]
    return d
L_OUTLINE = key_based(L_GOOD)
def transformation(physical):
    d = copy.deepcopy(physical); d["title"] = d["title"].replace("v1.0.0", "v0.1.0")
    for t in d["tables"]: t["indices"] = [i for i in t["indices"] if not i["name"].startswith("ix_")]
    return d
# physical bad (engine-neutral marks: each bad value fails for every engine; engine set to the first in the list)
E0 = ENGINES[0]
pb_id = fld("id", "", primary=True, notNull=True, comment="domain: identifier")
pb_cu = fld("customer_id", "BIGINT", notNull=False, comment="domain: identifier")
pbo = tbl("order", [pb_id, fld("total", "FLOAT", notNull=True, comment="domain: amount"), fld("note", "VARCHAR", size=255, notNull=False, comment="domain: text"),
                    fld("ship_date", "TEXT" if "TEXT" in TYPES[E0] else "VARCHAR", notNull=False, comment="domain: date"), pb_cu,
                    fld("extra", "JSON", notNull=False, comment="domain: text"), fld("placed_at", "TIME", notNull=True, comment="domain: instant"), fld("promo_code", "VARCHAR", notNull=False, comment="domain: code")],
          "entity: Order", indices=[{"name": "idx1", "unique": False, "fields": ["note"]}])
pbc = tbl("customer", [fld("customer_id", "CHAR", primary=True, notNull=True, comment="domain: identifier")], "entity: Customer")
pbh = tbl("order_history", [fld("order_history_id", "BIGINT", primary=True, notNull=True, comment="domain: identifier"),
                            fld("order_id", "BIGINT", notNull=True, comment="domain: identifier")], "history: Order")
pbt = tbl("databasechangelog", [fld("change_id", "VARCHAR", primary=True, notNull=True, comment="domain: code")], "reference: tool")
P_BAD = doc("shop physical diagram", [pbo, pbc, pbh, pbt],
            [rel("", pbo, pb_cu, pbc, pbc["fields"][0], dele="Restrict"), rel("fk_order_history_order", pbh, pbh["fields"][1], pbo, pb_id, dele="Cascade")], db=E0)
# the logical file the bad physical is compared with (customer_id required; promo_code absent)
P_BAD_LOGICAL = doc("shop · logical · v1.0.0 · 2026-12-09", [
    tbl("order", [L("id", "BIGINT", "identifier", primary=True, notNull=True), L("total", "BIGINT", "amount", notNull=True), L("note", "TEXT", "text", notNull=False),
                  L("ship_date", "DATE", "date", notNull=False), L("customer_id", "BIGINT", "identifier", notNull=True), L("extra", "TEXT", "text", notNull=False), L("placed_at", "TIMESTAMP", "instant", notNull=True)], "entity: Order"),
    tbl("customer", [L("customer_id", "BIGINT", "identifier", primary=True, notNull=True)], "entity: Customer"),
    tbl("order_history", [L("order_history_id", "BIGINT", "identifier", primary=True, notNull=True), L("order_id", "BIGINT", "identifier", notNull=True)], "history: Order")], [])

EXPECTED = {
  "conceptual.bad.json": ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "B11", "B12", "B13", "B14", "B15"],
  "logical.bad.json": ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B9", "B10", "B11", "B12", "B13", "B14", "B15", "B16"],
  "physical.bad.json": ["B1", "B2", "B3", "B4", "B5", "B6", "B8", "B9", "B10", "B11", "B12", "B13", "B14", "B15"],
}
REVIEW_ONLY = {"conceptual": {},
               "logical": {"B8": "DrawDB lines cannot be many-to-many: an unresolved M:N shows only as a missing junction — reviewed against the Conceptual relationship list"},
               "physical": {"B7": "the query an index serves lives in the index list document — reviewed"}}

def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh: json.dump(obj, fh, indent=2, ensure_ascii=False); fh.write("\n")
import shutil; shutil.copy(os.path.join(HERE, "check_levels.py"), os.path.join(OUT, "check_levels.py"))
dump("conceptual.schema.json", conceptual); dump("logical.schema.json", logical); dump("physical.schema.json", physical)
dump("engine-types.json", engine_types); dump("engine-types.schema.json", ET_SCHEMA)
dump("examples/conceptual.good.json", C_GOOD); dump("examples/conceptual.bad.json", C_BAD)
dump("examples/logical.good.json", L_GOOD); dump("examples/logical.bad.json", L_BAD)
for e in ENGINES: dump(f"examples/physical.good.{e}.json", P_GOOD[e]); dump(f"examples/physical.outline.{e}.json", transformation(P_GOOD[e]))
dump("examples/logical.outline.json", L_OUTLINE)
dump("examples/physical.bad.json", P_BAD); dump("examples/physical.bad.logical.json", P_BAD_LOGICAL)
dump("examples/glossary.json", {"terms": ["Customer", "Order", "Product", "email", "full name", "order number", "catalogue code", "product name", "status",
                                          "placed at", "quantity", "unit price", "sales order", "order line", "ShopSettings", "shop settings", "currency code",
                                          "job run", "job name", "started at", "sync cursor", "synced at"],
                                "abbreviations": {"id": "identifier", "minor": "minor currency unit"}})
dump("examples/expected.json", {"marks": EXPECTED, "reviewOnly": REVIEW_ONLY})
r = subprocess.run([sys.executable, os.path.join(OUT, "check_levels.py"), "--self-test"], capture_output=True, text=True)
print(r.stdout.strip()); print(r.stderr.strip()) if r.stderr.strip() else None
if r.returncode: sys.exit(f"DrawDB kit self-test failed (exit {r.returncode})")
