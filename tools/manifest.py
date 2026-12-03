#!/usr/bin/env python3
"""Write or check manifest.json: every STEP file in the corpus with its SHA-256.

    python3 -I tools/manifest.py            # rewrite manifest.json
    python3 -I tools/manifest.py --check    # fail if manifest.json is out of date

`sha256` is the digest of the bytes on disk; for a gzip-compressed file `sha256_uncompressed`
is the digest of the STEP bytes inside, which is what each set's README records. The other
per-file fields are read from the file itself:

- `schema`: the first FILE_SCHEMA name, as written in the file.
- `assembly_usages`: the number of NEXT_ASSEMBLY_USAGE_OCCURRENCE entities. `kind` is
  "assembly" when there are two or more, otherwise "part". (A file with one usage is a part
  wrapped in a root product.)
- `semantic_pmi`: true when the file has any of the entities listed in SEMANTIC_PMI, that is
  semantic dimensions, datums or geometric tolerances, not only drawn annotations.

The set descriptions and licences are written by hand below, from THIRD_PARTY_NOTICES.md.
"""
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMANTIC_PMI = [
    b"DIMENSIONAL_SIZE(",
    b"DIMENSIONAL_LOCATION(",
    b"DATUM(",
    b"DATUM_FEATURE(",
    b"DATUM_SYSTEM(",
    b"_TOLERANCE(",  # every geometric tolerance entity, simple or complex
    b"SHAPE_DIMENSION_REPRESENTATION(",
]

# set -> (what it is, licence). The directory name is the key.
SETS = {
    "nist": ("NIST MBE PMI test cases, AP203 geometry-only variants", "NIST: no restrictions, acknowledgement requested"),
    "nist_ap242": ("NIST MBE PMI test cases, AP242 with semantic and graphical PMI", "US federal government work, not subject to copyright in the US"),
    "mfcadpp": ("MFCAD++ test-split subset", "CC BY"),
    "mfcadpp_holdout": ("MFCAD++ held-out set", "CC BY"),
    "mfcadpp_regressions": ("MFCAD++ regression cases", "CC BY"),
    "inventory_refusal": ("MFCAD++ invalid or open inputs", "CC BY"),
    "cadgenbench_inputs": ("CADGenBench public editing inputs", "ODC-BY"),
    "cadgenbench": ("Generated CADGenBench submissions", "Apache-2.0"),
    "ttt_inputs": ("Too Tall Toby / build123d sheet-metal hanger", "Apache-2.0"),
    "planex2d_cleanroom": ("Our own models of the planex2d practice-exercise parts, built from the published drawings", "Apache-2.0"),
    "gramel": ("The author's own turned parts", "Apache-2.0"),
    "freecad": ("FreeCAD parts library", "CC-BY-3.0; two files also CC BY-SA 4.0"),
    "build123d": ("build123d documentation example", "Apache-2.0"),
    "occt": ("Open CASCADE Technology sample data", "LGPL-2.1 with the Open CASCADE exception"),
    "text_to_cad": ("STEP exports of text-to-cad's example and assembly models", "MIT"),
    "gramil_assembly": ("Gramil marking gauge assembly", "Open Community License v1 (OCL v1)"),
    "kth": ("Public KTH sample", "none stated at the source"),
    "caxif": ("Public CAx-IF sample", "none stated at the source"),
}
STEP_SUFFIXES = (".step", ".stp", ".step.gz", ".stp.gz")


def describe(path):
    stored = path.read_bytes()
    data = gzip.decompress(stored) if path.name.lower().endswith(".gz") else stored
    schema = re.search(rb"FILE_SCHEMA\s*\(\s*\(\s*'([^']*)'", data)
    usages = data.count(b"NEXT_ASSEMBLY_USAGE_OCCURRENCE(")
    entry = {
        "file": path.relative_to(ROOT).as_posix(),
        "set": path.relative_to(ROOT).parts[0],
        "sha256": hashlib.sha256(stored).hexdigest(),
    }
    if data is not stored:
        entry["sha256_uncompressed"] = hashlib.sha256(data).hexdigest()
    entry.update(
        {
            "bytes": len(stored),
            "schema": " ".join(schema.group(1).decode().split()) if schema else None,
            "kind": "assembly" if usages >= 2 else "part",
            "assembly_usages": usages,
            "semantic_pmi": any(m in data for m in SEMANTIC_PMI),
        }
    )
    return entry


def build():
    files = sorted(
        p
        for p in ROOT.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(ROOT).parts and p.name.lower().endswith(STEP_SUFFIXES)
    )
    entries = [describe(p) for p in files]
    unknown = {e["set"] for e in entries} - SETS.keys()
    if unknown:
        sys.exit(f"sets with no description in tools/manifest.py: {sorted(unknown)}")
    sets = {}
    for name, (what, licence) in sorted(SETS.items()):
        members = [e for e in entries if e["set"] == name]
        if not members:
            sys.exit(f"set {name} has no STEP files")
        sets[name] = {
            "description": what,
            "licence": licence,
            "files": len(members),
            "parts": sum(e["kind"] == "part" for e in members),
            "assemblies": sum(e["kind"] == "assembly" for e in members),
            "semantic_pmi_files": sum(e["semantic_pmi"] for e in members),
        }
    return {"format": "quiddity-corpus-manifest/1", "sets": sets, "files": entries}


def main():
    text = json.dumps(build(), indent=1) + "\n"
    target = ROOT / "manifest.json"
    if "--check" in sys.argv:
        if not target.exists() or target.read_text() != text:
            sys.exit("manifest.json is out of date: run python3 -I tools/manifest.py")
        return
    target.write_text(text)


if __name__ == "__main__":
    main()
