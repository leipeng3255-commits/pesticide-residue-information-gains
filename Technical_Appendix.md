# Technical Appendix: Computational Pipeline, Solver Verification & Analysis Chronology

This document records the complete engineering and computational verification details deliberately separated from the journal manuscript and Electronic Supplementary Information (ESI) of *"Quantifying information gains from reporting limits and sample origins in public pesticide-residue monitoring data"*.

---

## 1. Raw Data Provenance & Exact Filtering Rules

* **USDA Pesticide Data Program (PDP, 2021–2024):** Plant-food archives downloaded on 28 September 2026 (`https://www.ams.usda.gov/datasets/pdp/pdpdata`). Year-specific data dictionaries governed measurement units (standardised to `mg kg^-1`) and analytical qualifiers. PDP 2021 was used solely for an earlier-year replay confirming that the 10% feasibility-screening saturation pattern held under a distinct annual commodity mix.
  * Origin mapping: Native PDP origin codes partitioned domestic vs. imported records; remaining codes retained unknown-origin status.
  * BQL sensitivity (`BQL-0`, `BQL-1`, `BQL-2`, `BQL-1R`, `BQL-2R`): Applied to 1,026 PDP 2024 BQL records (`1,008 Q` + `18 QV`). All 1,026 records carried a numeric pesticide–commodity LOD; rounding sensitivity added 1 unit of the last displayed decimal place to the nominal LOQ (`2 × published half-LOQ`).
* **EFSA Annex VIII Occurrence Releases (2023 & 2024 Version 2):** Restricted to the vegetable matrix subtree (`MATRIX = P02`). Provider MD5/SHA-256 checksums and archived raw-file hashes were verified prior to aggregation.
  * Origin mapping: Domestic required `declared origin country == sampling country`; imported required two distinct recognised country codes.
  * Deduplication: Exact duplicate analytical payloads were collapsed; conflicting concentration payloads for identical sample keys contributed one unresolved observation. Native sum and partial-sum residue-definition codes were preserved without recomputation.
  * Missing-limit source tracing: All 493 selected EFSA keys with blank numeric LOD and LOQ fields were traced back to unique public occurrence rows; 373 Austrian keys linked to a shared method identifier citing a usual `0.01 mg kg^-1` limit with matrix/analyte exceptions (Schwarz et al., BMSGPK/AGES).
* **UK PRiF Annual Datasets (2018 revised, 2021, 2024):** Evaluated fresh-vegetable units (2018 UK broccoli, 2021 GB aubergine & broccoli, 2024 GB aubergine, broccoli & sweet pepper). Three internally inconsistent summary cells were excluded from optimisation constraints (none belonged to any of the 16 admitted comparisons).

---

## 2. Retrospective Masking, Random Seeds & Tie-Breaking

* **Deterministic Hash Masking:** A deterministic `SHA-256` rule selected one origin group per maskable comparison and removed its censoring upper limits. Domestic-first (`origin1_first`) and imported-first (`origin2_first`) masking completed 9 release–masking scenarios.
* **Feasibility Screen:** Let $L$ be the hidden group's visible lower bound and $[A, B]$ the opposite group's visible interval. Under visible indeterminacy, restoring missing limits can resolve a strict direction only if $L < A$.
* **Random Benchmarks & Tie Averaging:**
  * Coarse budgets (`0%, 10%, 25%, 50%, 75%, 100%` of $M$, floored to integer bundles) benchmarked feasible-first policies against **100 seeded random orderings**.
  * Fine budgets evaluated every integer step $k = 1, \dots, F$ within the feasible set. Equal-scoring historical ties were averaged uniformly across tied blocks to separate ranking performance from arbitrary hash tie-breaking.
  * Leave-one-group-out deletions evaluated **6,207 overlapping deletions** (removing one commodity–form, residue definition, or EFSA sampling country at a time), retaining original historical scores and support tiers; subsets with $C = 0$ were treated as undefined.

---

## 3. UK Mixed-Integer Linear Optimisation & Independent Verification

* **Solver Specification:** Mixed-integer linear optimisation used **SciPy 1.16.3** (`scipy.optimize.milp`), requiring optimal termination status and **zero reported relative optimality gap** for every objective across all 5 concentration-widening levels ($r \in \{0, 0.05, 0.10, 0.20, 0.50\}$).
* **Exact Rational & Invariance Checks:** Across all **160 UK interval endpoints** (16 admitted comparisons × 5 widening levels × 2 bounds), a separate same-team implementation reread raw source spreadsheets, verified binary certificate feasibility and exact rational arithmetic (`fractions.Fraction`), and confirmed numerical invariance under reversed variable ordering and alternative scaling (including the exact rational zero-crossing threshold $r = 121/10{,}933 \approx 1.11\%$ for 2021 aubergine chlorate).
* **Summary-Only Reanalysis:** Because initial quality-control admission checks consulted individual sample (`BNA`) sheets, candidate admission and model construction were re-executed retrospectively strictly from public summaries alone, reproducing all 16 admitted comparisons and all 80 interval–scenario sets identically (`reviewed/interval_rechecked.csv`).
* **Independent Aggregate Reconstruction:** Separate implementations reconstructed all PDP known-origin aggregates and all 36,382 EFSA 2024 V2 comparison identifiers, interval endpoints, and directional classifications directly from immutable raw archives.

---

## 4. Analysis Chronology & Figure Rendering Pipeline

* **Chronology:** The primary release audit preceded the feasibility-screening, fine-budget integer sweep, UK audited-summary comparator, and symmetric concentration-widening extensions; dated internal amendments record each extension and source check.
* **Checksum Verification:** `verify_sha256.py` validates all 93 packaged frozen input files and scripts against `SHA256_MANIFEST.csv` prior to figure generation. All 80+ derived CSV/JSON data inputs remain 100% byte-for-byte identical to the frozen analysis outputs.
* **Graphics Export:** Figures are generated in Python with Matplotlib using Arial (with Liberation Sans / DejaVu Sans fallback on Linux), saved as editable SVG (`svg.fonttype = 'none'`), EPS, PDF (`pdf.fonttype = 42`), and 600 dpi RGB LZW-compressed TIFF via Pillow (`PIL.Image`).

## 5. Exact Provider Codes & High-Precision Highlighted Endpoints

* **PDP fresh blackberries deletion:** Provider commodity–form code `BK|FR` (removing `BK|FR` in PDP 2024 random-side masking shifts the prior-year-matched difference from `+7.34` to `+1.02` percentage points and the unrestricted difference from `−4.07` to `−19.32` percentage points).
* **UK individual sample worksheets:** Provider-labelled `BNA` sheets in UK PRiF annual ODS files.
* **Highlighted UK endpoints (6-decimal precision, rounded to 4 decimals in main text):**
  * 2021 GB aubergine chlorate (ID 1): detailed summary `[−0.002651, 0.016019]` mg kg⁻¹; origin-linked `[0.000975, 0.016019]` mg kg⁻¹; exact zero-crossing widening $r = 121/10{,}933 \approx 1.11\%$.
  * 2024 GB broccoli spirotetramat (partial sum, ID 13): detailed summary `[0.001227, 0.018287]` mg kg⁻¹.
