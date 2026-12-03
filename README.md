# quiddity-corpus

STEP test corpora shared by [quiddity](https://github.com/pzfreo/quiddity) and [specify-core](https://github.com/pzfreo/specify-core). Consumers pin a commit of this repository and check the files' digests: quiddity's `tests/fixtures/corpus.json` and `tests/corpus_files.rs`.

These files were split out of the Python implementation's `tests/corpus` ([pzfreo/quiddity-python](https://github.com/pzfreo/quiddity-python), then named pzfreo/quiddity), with history kept, when it was retired in favour of the Rust one. Their content is identical to `tests/corpus` at its commit `6d544e0`, the revision the Rust repository's CI (then quiddity-rust) pinned.

`nist_ap242`, `freecad`, `build123d`, `occt`, `text_to_cad` and `gramil_assembly` are the STEP inputs of [dw-examples](https://github.com/pzfreo/dw-examples), copied unmodified with their licences and READMEs. The `freecad` and `text_to_cad` READMEs lose only their references to dw-examples' drawings; the `nist_ap242` README is rewritten for the corpus and adds the CTC-01…05 hashes; `kth` and `caxif` are two public samples. `gramil_assembly` is the author's own gramil assembly, which is under a different licence from the author's `gramel` parts. Draftwright and the editor use the corpus too, but nothing in them points at it yet.

| Directory | What it is | Parts / assemblies | AP, edition | Semantic PMI | Licence |
|---|---|---|---|---|---|
| `nist` | NIST MBE PMI test cases, AP203 geometry-only variants | 10 / 0 | AP203 | no | NIST: no restrictions |
| `nist_ap242` | NIST MBE PMI test cases in AP242 with PMI (CTC-01…05, FTC-06…08, 10, 11, STC-06…10) | 15 / 0 | AP242, editions 1 to 4 | yes, all 15 | US federal government work |
| `mfcadpp` | MFCAD++ test-split subset | 40 / 0 | AP214 | no | CC BY |
| `mfcadpp_holdout` | MFCAD++ held-out set | 33 / 0 | AP214 | no | CC BY |
| `mfcadpp_regressions` | MFCAD++ regression cases | 1 / 0 | AP214 | no | CC BY |
| `inventory_refusal` | MFCAD++ invalid or open inputs (gzip) | 2 / 0 | AP214 | no | CC BY |
| `cadgenbench_inputs` | CADGenBench public editing inputs | 8 / 0 | AP214 | no | ODC-BY |
| `cadgenbench` | Generated CADGenBench submissions | 2 / 0 | AP214 | no | Apache-2.0 |
| `ttt_inputs` | Too Tall Toby / build123d sheet-metal hanger | 1 / 0 | AP214 | no | Apache-2.0 reference |
| `gramel` | The author's own turned parts | 3 / 0 | AP214 | no | Apache-2.0 |
| `planex2d_cleanroom` | Our own models of the 31 planex2d 3D practice-exercise parts, with their build123d scripts (see its README) | 33 / 0 | AP214 | no | Apache-2.0; the planex2d exercises are credited |
| `freecad` | FreeCAD parts library | 16 / 2 | AP214 | no | CC-BY-3.0; two files also CC BY-SA 4.0 |
| `build123d` | build123d documentation example | 1 / 0 | AP214 | no | Apache-2.0 |
| `occt` | Open CASCADE Technology sample data | 1 / 0 | AP214 | no | LGPL-2.1 with the Open CASCADE exception |
| `text_to_cad` | STEP exports of text-to-cad's example and assembly models | 8 / 2 | AP214 | no | MIT |
| `gramil_assembly` | Gramil marking gauge assembly | 0 / 1 | AP214 | no | Open Community License v1, which restricts commercial use |
| `kth` | Public KTH sample | 0 / 1 | AP242 (schema name without a version id) | yes | none stated at the source |
| `caxif` | Public CAx-IF sample | 1 / 0 | AP242, edition 3 | yes | none stated at the source |

"Assembly" means two or more `NEXT_ASSEMBLY_USAGE_OCCURRENCE` entities; "semantic PMI" means semantic
dimensions, datums or geometric tolerances are present, not only drawn annotations. Both are read
from the files by [`tools/manifest.py`](tools/manifest.py).

[`manifest.json`](manifest.json) lists every STEP file with its SHA-256, size, schema and those two
readings, and each set's licence. `python3 -I tools/manifest.py --check` fails if it is out of
date. It is separate from the `corpus.json` that quiddity keeps: a consumer that checks the files
on disk against its own list must add the new files to that list when it moves its pin.

Each set carries its own terms, and not all of them are permissive: the `gramil_assembly` terms restrict commercial use, `freecad` has two CC BY-SA 4.0 files, `occt` is LGPL, `planex2d_cleanroom` is our own work modelled from the planex2d drawings, none of which is included, and `kth` and `caxif` are public downloads with no licence stated. Check the set before reusing a file outside testing. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Nothing here is part of any published package.
