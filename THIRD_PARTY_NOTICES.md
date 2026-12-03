# Third-party notices

The test corpora in this repository were split out of the Python implementation's `tests/corpus` (pzfreo/quiddity-python, then named pzfreo/quiddity; history kept) so that the Rust quiddity (then quiddity-rust) and specify-core can pin them independently of it. These notices are carried over from the Python implementation's THIRD_PARTY_NOTICES.md.

## Vendored test corpora

Most of the STEP models in this repository are third-party geometry redistributed here so
that this project's tests run against parts it did not author. They are **not** part of the
sdist and the wheel packages only `src/quiddity` — and they carry their own terms,
which the Apache-2.0 licence of this project does not alter.

`gramel` is one exception: it is the author's own part, under this project's own licence, and needs
no third-party notice. It is vendored for the same reason the others are — the two third-party
corpora are milled prismatic parts and contain no turned geometry at all, so the turned
families had no real part behind them.

### Generated CADGenBench submissions (`cadgenbench`)

These are another exception: two generated build123d outputs from the author's Apache-2.0
CADGenBench harness, included under this project's Apache-2.0 licence. They are not copies
of benchmark reference drawings or third-party reference STEP models. The directory README
records the submission identities and SHA-256 hashes. They are excluded from published
packages along with the rest of `tests/corpus`.

### CADGenBench public editing inputs (`cadgenbench_inputs`)

- Source: <https://huggingface.co/datasets/HuggingAI4Engineering/cadgenbench-data>
- Licence: Open Data Commons Attribution (ODC-BY)
- Attribution: CADGenBench by HuggingAI4Engineering; underlying CAD geometry sourced from Mecado
- Files: unmodified `202/input.step` (gzip compressed), `203/input.step`, `207/input.step`,
  and `241/input.step`.
  The directory README records SHA-256 hashes of the original STEP bytes. No held-out
  ground-truth geometry is included.

### NIST MBE PMI test cases (`nist`)

- Source: <https://www.nist.gov/ctl/mbe-pmi-validation-and-conformance-testing-project/mbe-pmi-0>
- Files: ten of the eleven AP203 geometry-only variants — `ctc_01`–`ctc_05` and `ftc_06`–`ftc_10`.
  `ftc_11` is not vendored because no test reads it.
- Terms: NIST states the models "can be used without any restrictions" and requests
  acknowledgement, which this notice provides. NIST further states that such use "does not
  imply a recommendation or endorsement by NIST".

### MFCAD++ (`mfcadpp`)

- Source: <https://doi.org/10.17034/d1fec5a0-8c10-4630-b02e-b92dc81df823>
- Licence: Creative Commons Attribution (**CC BY** — the source record states no version)
- Modifications: none. The files are byte-identical to the upstream distribution.
- Copyright: Queen's University Belfast and the dataset's authors
- Contents: a forty-model subset of the *test* split; `mfcadpp/MANIFEST.json`
  records the rule that selected it

As CC BY requires, the dataset is attributed to its authors and its paper cited:

> Colligan AR, Robinson TR, Nolan DC, Hua Y, Cao W. *Hierarchical CADNet: Learning from B-Reps
> for Machining Feature Recognition.* Computer-Aided Design, 147:103226, 2022.

### Too Tall Toby / build123d sheet-metal hanger (`ttt_inputs`)

- Source: <https://build123d.readthedocs.io/en/latest/tttt.html>, 23-02-02 SM Hanger.
- Reference implementation: Gumyr, copyright 2023, Apache License 2.0.
- Drawing: Too Tall Toby, provided to the build123d tutorials.
- Modification: geometry-only STEP export generated with build123d 0.11.0 for this regression.

### MFCAD++ subsets (`mfcadpp_holdout`, `mfcadpp_regressions`, `inventory_refusal`)

Further MFCAD++ models, identified by their dataset file numbers. They are under the same CC BY terms and attribution as `mfcadpp` above. `mfcadpp_holdout` is a held-out set, `mfcadpp_regressions` holds regression cases (its MANIFEST.json records why each is included), and `inventory_refusal` holds invalid or open inputs (gzip-compressed).

### The author's own parts (`gramel`)

Paul Fremantle's own models, under the Apache-2.0 licence of the quiddity projects.

## Sets added from dw-examples and public samples

These sets are unmodified copies of the STEP inputs of [dw-examples](https://github.com/pzfreo/dw-examples)
(`nist_ap242`, `freecad`, `build123d`, `occt`, `text_to_cad`, `gramil_assembly`) and two public
samples (`kth`, `caxif`). Each directory's README records where its files come from, with the
commit and SHA-256 where the source gives them; [`manifest.json`](manifest.json) lists every file
with its SHA-256. The licence texts that dw-examples carries for these sets are copied into their
directories.

### NIST MBE PMI test cases in AP242 (`nist_ap242`)

- Source: <https://www.nist.gov/ctl/mbe-pmi-validation-and-conformance-testing-project/mbe-pmi-0>.
  The FTC and STC files come from `NIST-PMI-STEP-Files.zip` in <https://github.com/usnistgov/SFA>,
  commit `0e8d700`.
- Files: CTC-01 to CTC-05, FTC-06, 07, 08, 10 and 11, STC-06 to STC-10, as received, unmodified.
- Terms: works of the U.S. federal government, not subject to copyright in the United States.
  NIST requests acknowledgement, which this notice provides, and states that use "does not imply
  a recommendation or endorsement by NIST".

### FreeCAD parts library (`freecad`)

- Source: <https://github.com/FreeCAD/FreeCAD-library>, commit `f5ca01c`. Only the file names are changed.
- Licence: Creative Commons Attribution 3.0 Unported (CC-BY-3.0), text in `freecad/LICENSE-CC-BY-3.0.txt`.
  Each part is copyright its own author, named in `freecad/README.md`.
- `gantry-plate.step` and `vslot-20x20-100.step` incorporate OpenBuilds designs and are also under
  CC BY-SA 4.0 (`freecad/gantry-plate.LICENSE`).

### build123d (`build123d`)

- Source: `docs/topology_selection/examples/nema-17-bracket.step` in <https://github.com/gumyr/build123d>, commit `742a3dc`.
- Licence: Apache License 2.0, copyright the build123d contributors; text in `build123d/LICENSE`.

### Open CASCADE Technology (`occt`)

- Source: `data/step/linkrods.step` in <https://github.com/Open-Cascade-SAS/OCCT>, commit `7fd5997`.
- Licence: GNU LGPL 2.1 with the Open CASCADE exception, copyright Open CASCADE SAS; texts in
  `occt/LICENSE_LGPL_21.txt` and `occt/OCCT_LGPL_EXCEPTION.txt`.

### text-to-cad (`text_to_cad`)

- Source: models of <https://github.com/earthtojake/text-to-cad>, as they stand on the branch of
  its pull request #674 (commit `85d8fdb`). text-to-cad publishes Python models, so these STEP
  files are exports made with build123d 0.13.0, not original files.
- Licence: MIT, copyright Thompson Labs LLC; text in `text_to_cad/LICENSE`.

### Gramil marking gauge assembly (`gramil_assembly`)

- Source: Paul Fremantle's <https://github.com/pzfreo/gramil>; the same export as
  draftwright's `tests/fixtures/assembly/gramil.step.gz`.
- Licence: Open Community License v1 (OCL v1), text in `gramil_assembly/LICENSE`. **It
  restricts commercial use and bars automated data mining; it is not an open-source licence.** It
  is kept as the author's choice for this file, unlike the Apache-2.0 `gramel` parts above.

### KTH sample (`kth`) and CAx-IF sample (`caxif`)

- `kth`: a public sample from KTH, downloaded from STEP Tools' page for the 2012 STEP-NC
  meeting in Stockholm, <https://downloads.steptools.com/stds/stepnc/2012_stockholm/>.
- `caxif`: a public sample from the CAx Implementor Forum, listed under "Sample Files" on
  <https://www.mbx-if.org/home/?p=194>; only the STEP file is included.
- Terms: neither source states a licence. The files are included unmodified as public samples and
  are not relicensed by this repository.

## Our models of the planex2d exercise parts (`planex2d_cleanroom`)

- Our own work, under this project's Apache-2.0 licence (`planex2d_cleanroom/LICENSE`): 31 parts
  modelled in build123d, with their scripts and STEP files.
- Credit: modelled from the published drawings of the 3D practice exercises of planex2d
  (<https://planex2d.org>), copyright 2026 Sebastian Hirnschall. Each part's exercise is named
  and linked in `planex2d_cleanroom/README.md`.
- Terms of the source: planex2d's notices (<https://planex2d.org/docs/core/notices.html>) put the
  exercises' text, drawings, figures, solution code and model files under CC BY-NC-SA 4.0, and state
  that "the parts the exercises describe ... are not covered by this license" and that you are free
  to make your own drawings and exercises of the same or similar parts.
- What this set contains: no planex2d drawing, solution code, STEP or DXF file, and no text from an
  exercise page. The drawings were read as the specification; no planex2d solution code, STEP or DXF
  file was used. The volumes and centres of mass in the set are computed from our own files; the
  figures published for the exercises are not reproduced.

