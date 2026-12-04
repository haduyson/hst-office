# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Validate the authored JSON contract using only the standard library."""
import re
import unicodedata
from collections import Counter
from pathlib import Path
from .odf import BASE, EXT, read_json
from .official import OFFICIAL_COUNTS


def validate(value, schema, document, path="$"):
    if "$ref" in schema:
        schema = document["$defs"][schema["$ref"].split("/")[-1]]
    if "oneOf" in schema:
        matches = 0
        for choice in schema["oneOf"]:
            try:
                validate(value, choice, document, path)
                matches += 1
            except ValueError:
                pass
        if matches != 1:
            raise ValueError(f"{path}: must match exactly one template schema")
        return
    def require(condition, message):
        if not condition:
            raise ValueError(f"{path}: {message}")
    types = {"object": dict, "array": list, "string": str, "integer": int}
    if "type" in schema:
        require(type(value) is types[schema["type"]], "wrong type")
    if "const" in schema:
        require(value == schema["const"], "unexpected constant")
    if "enum" in schema:
        require(value in schema["enum"], "unsupported value")
    if isinstance(value, str):
        require(unicodedata.normalize("NFC", value) == value, "text must be NFC")
        require("\ufffd" not in value, "replacement character in text")
        require(len(value) >= schema.get("minLength", 0), "text too short")
        require(len(value) <= schema.get("maxLength", len(value)), "text too long")
        require(re.search(schema.get("pattern", ""), value) is not None, "pattern mismatch")
    if isinstance(value, list):
        require(schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", len(value)), "array length")
        for i, item in enumerate(value):
            validate(item, schema.get("items", {}), document, f"{path}[{i}]")
    if isinstance(value, dict):
        require(set(schema.get("required", [])) <= value.keys(), "missing required property")
        for key, item in value.items():
            child = schema.get("properties", {}).get(key)
            if child is None:
                child = next((s for p, s in schema.get("patternProperties", {}).items() if re.search(p, key)), None)
            require(child is not None or schema.get("additionalProperties", True), "unknown property " + key)
            if child is not None:
                validate(item, child, document, path + "." + key)


def safe_formula(formula):
    expression = re.sub(r'"[^"]*"', '""', formula)
    address = r"\.\$?[A-L]\$?(?:[1-9][0-9]*|\{row\})"
    expression = re.sub(r"\[" + address + r"(?::" + address + r")?\]", "0", expression)
    expression = re.sub(r"\b(?:SUM|IF)\b", "", expression)
    if re.search(r'[^0-9\s.+*/();<>=,"-]', expression) or any(c in formula for c in ["http:", "https:", "file:", "|", "\\"]):
        raise ValueError("Unsupported or external formula: " + formula)


FOLDERS = {"writer", "sheets", "slides", "qppl", "dang", "van-thu"}
EXPECTED_COUNTS = {"writer": 68, "sheets": 11, "slides": 5}


def load(path=BASE / "templates/catalog.json"):
    path = Path(path)
    catalog = read_json(path)
    schema = read_json(BASE / "templates/schema.json")
    validate(catalog, schema, schema)
    entries = catalog["templates"]
    if Counter(e["module"] for e in entries) != EXPECTED_COUNTS:
        raise ValueError("Catalog must contain %s templates" % EXPECTED_COUNTS)
    if len({e["id"] for e in entries}) != len(entries):
        raise ValueError("Template IDs must be unique")
    sources = {}
    for entry in entries:
        module, ident = entry["module"], entry["id"]
        folder = entry["source"].split("/")[0]
        expected = {"source": f"{folder}/{ident}.json", "output": f"{folder}/{ident}.{EXT[module]}",
                    "preview": f"previews/{ident}.svg"}
        if folder not in FOLDERS or any(entry[k] != v for k, v in expected.items()):
            raise ValueError("Noncanonical catalog path: " + ident)
        source = read_json(path.parent / entry["source"])
        validate(source, schema, schema)
        if source["id"] != ident or source["module"] != module:
            raise ValueError("Source identity does not match catalog")
        if module == "writer" and source["documentType"] != ident:
            raise ValueError("Writer document type does not match ID")
        if module == "sheets" and source.get("kind") != "register":
            for formula in list(source["totals"].values()) + [c["formula"] for c in source["columns"] if "formula" in c]:
                safe_formula(formula)
        if module == "slides" and {s["layout"] for s in source["slides"]} != {"title", "content", "section", "table", "chart"}:
            raise ValueError("Slides must provide every reusable layout")
        sources[ident] = source
    official(catalog, path)
    return catalog, sources


def official(catalog, path=BASE / "templates/catalog.json"):
    """The forms converted from documents a state agency issued (scripts/templates/official.py): canonical paths,
    one known group of the same application per entry, the committed file present."""
    groups = {g["folder"]: g["module"] for g in catalog.get("officialGroups", [])}
    entries = catalog.get("official", [])
    if len(groups) != len(catalog.get("officialGroups", [])) or set(groups) & FOLDERS:
        raise ValueError("Official group folders must be unique and differ from the HST folders")
    if Counter(e["module"] for e in entries) != OFFICIAL_COUNTS:
        raise ValueError("Official list must contain %s templates" % OFFICIAL_COUNTS)
    idents = [e["id"] for e in catalog["templates"]] + [e["id"] for e in entries]
    if len(set(idents)) != len(idents):
        raise ValueError("Template IDs must be unique")
    for entry in entries:
        ident, module, group = entry["id"], entry["module"], entry["group"]
        expected = {"source": f"bhxh/{ident}.{EXT[module]}", "output": f"{group}/{ident}.{EXT[module]}",
                    "preview": f"previews/{ident}.svg"}
        if groups.get(group) != module or any(entry[k] != v for k, v in expected.items()):
            raise ValueError("Noncanonical official entry: " + ident)
        if not (Path(path).parent / entry["source"]).is_file():
            raise ValueError("Missing official template file: " + entry["source"])
    if set(groups) != {e["group"] for e in entries}:
        raise ValueError("Every official group needs templates")
    return entries
