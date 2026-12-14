# Pesticide Residue Monitoring Information Gains — Reproducibility Repository

Companion code, frozen derived comparison tables, checksum manifests, and technical documentation for:

> **Quantifying information gains from reporting limits and sample origins in public pesticide-residue monitoring data**
> Lei Peng, Xinxin Liu, Jun Chen, Fang Zhao, Xingtao Zhang, Dongjing Zhang, Weiwei Wang, Qingsheng Liu, Rong Li, and Jiuliang Xu*
> Submitted to *Environmental Science: Processes & Impacts* (Royal Society of Chemistry).

## Purpose & Separation from Journal ESI

In line with best practices for open environmental data science:
* **Journal Manuscript & Electronic Supplementary Information (ESI)** provide the scientific narrative, essential methodological notes, comparison lookup tables (Tables S1–S5), and figures (Fig. 1–4, Fig. S1–S7) designed for smooth reading by reviewers and researchers.
* **This Repository** archives all computational implementation details—filtering rules, random seeds, optimisation solver tolerances, verification checks, analysis chronology (`Technical_Appendix.md`), checksummed inputs (`SHA256_MANIFEST.csv`), and one-command figure-reconstruction scripts (`redraw.py`).

## Quick Reproduction (All 11 Publication Figures)

1. Place this directory's `redraw.py`, `SHA256_MANIFEST.csv`, and `scripts/` inside your local `Portable_Figure_Project/` folder (preserving the frozen `data/` directory).
2. Remove any existing `build/` directory.
3. Run:

```bash
python verify_sha256.py
python redraw.py
```

All 11 publication figures (`Fig1`–`Fig4` and sequentially numbered `FigS1`–`FigS7`) will be generated inside `build/figures/` in editable vector formats (SVG, EPS, PDF) and 600 dpi RGB LZW-compressed TIFF.

## Supplementary Figure Numbering Map

To maintain strictly sequential citation order in *Environmental Science: Processes & Impacts*, `redraw.py` maps internal archived script outputs to final ESI figure numbers as follows:

| Final ESI Figure | Internal Script Source | Content |
| :--- | :--- | :--- |
| `FigS1` | `supplement_s1_s2.py` (S1) | Original unscreened policy rankings (hash masking) |
| `FigS2` | `supplement_s1_s2.py` (S2) | Domestic-first & imported-first coarse budgets |
| `FigS3` | `figure_s5.py` (S5) | Fine-budget integer curves (6 non-hash scenarios) |
| `FigS4` | `supplement_s6_s7.py` (S6) | Historical support composition & group-size sensitivity |
| `FigS5` | `supplement_s3.py` (S3) | UK 2024 Table-a-only detailed sensitivity |
| `FigS6` | `supplement_s6_s7.py` (S7) | Original UK 2024 Table-a-only 9-pair benchmark |
| `FigS7` | `supplement_s4_s5.py` (S4) | PDP & EFSA concentration-widening sensitivity |

## Citation & Archiving

Upon Zenodo deposit, cite the archived release via its permanent DOI (`10.5281/zenodo.25188094`) alongside the *Environmental Science: Processes & Impacts* article.
