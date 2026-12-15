# Provenance

This document records where the raw inputs to this reproducibility repository came from and how the packaged artifacts relate to them. For the full engineering detail (filtering rules, solver verification, analysis chronology), see `Technical_Appendix.md`.

## Raw Source Archives (not redistributed)

All raw monitoring datasets are public provider archives; they are cited in the manuscript References and are not redistributed here.

| Source | Releases used | Accessed | Provider |
| :--- | :--- | :--- | :--- |
| USDA Pesticide Data Program (PDP) | 2021–2024 plant-food archives | 28 September 2026 | `https://www.ams.usda.gov/datasets/pdp/pdpdata` |
| EFSA Annex VIII pesticide-occurrence releases | 2023 and 2024 Version 2 (vegetable subtree `MATRIX = P02`) | September–October 2026 | EFSA / Zenodo |
| UK PRiF annual datasets | 2018 (revised), 2021, 2024 | September–October 2026 | UK Expert Committee on Pesticide Residues in Food |

Provider checksums (MD5/SHA-256) and archived raw-file hashes were verified before aggregation.

## Frozen Derived Artifacts (packaged here)

* `data/` — frozen derived comparison-level tables produced by the analysis pipeline (denominators, interval endpoints, support/tie records, sensitivity and audit outputs). These are the only analysis inputs the figure-reconstruction scripts read.
* `data/dictionaries/EFSA_labels.csv` — names and definitions for the four food categories and five residues in Table S2, from the [EFSA catalogues](https://github.com/openefsa/efsa-catalogues) MATRIX 7.0 and PARAM 17.6. This dictionary adds labels, not new measurements.
* `draw.R` and `R_figures.txt` — current R renderer and figure-specific data definitions. The historical Python scripts are retained for earlier layouts.
* `SHA256_MANIFEST.csv` — checksums of the release files, excluding the manifest itself. Run `python verify_sha256.py` to check them.
* `Technical_Appendix.md` — computational pipeline, solver verification, and analysis chronology.
* `redraw.py` — verifies the archive and runs `draw.R` for Figures 1-3 and S1 and Tables 1, 2, S1 and S2 under `build/paper/`. `sources.csv` lists the 14 inputs.

## Regeneration Notes

* All derived tables under `data/` are byte-for-byte identical to the frozen analysis outputs; they are inputs, not products, of the packaged scripts.
* `build/` is generated output and is intentionally not packaged or checksummed.
* All 74 files under `data/` are unchanged from v1.1.0, including the EFSA label dictionary and 73 files from v1.0.3. The current paper uses the 2023 and 2024 US surveys and 2024 European vegetable records; prior years in this repository include historical checks.
