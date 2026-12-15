# US and European surveys rarely show whether domestic or imported produce has higher pesticide residues

Lei Peng, Xinxin Liu, Jun Chen, Fang Zhao, Xingtao Zhang, Dongjing Zhang, Weiwei Wang, Qingsheng Liu, Rong Li and Jiuliang Xu

This repository contains the derived data and code for comparing average pesticide residues in domestic and imported samples of the same food. The comparisons describe the samples tested, not the safety of different origins.

**Archive:** [Zenodo, all versions](https://doi.org/10.5281/zenodo.25188093). Version `v1.1.0` corresponds to four main figures, three main tables and two supplementary tables.

## Reproduce the figures and tables

From the repository root, with Python 3.15 and a virtual environment:

```bash
python -m pip install -r requirements.txt
python redraw.py
```

The command checks the file hashes and writes figures (SVG, PDF, PNG and 640 dpi TIFF) and CSV tables to `build/paper/`. Arial was used for the article. Font substitutions can change label spacing. Run `python verify_sha256.py` to check the inputs alone.

| Article | Survey and evidence | Derived files under `data/` |
|---|---|---|
| Fig. 1, Table 1 | US and European comparisons with and without detections | `figure1E.csv` |
| Fig. 2, Table 2 | Fresh blackberries in both US surveys; four residues in Table 2 also distinguish the groups under 50% variation | `PDP2023_baseline_signed_tipping.csv`, `PDP2024_baseline_signed_tipping.csv` |
| Fig. 3, Tables 3 and S1 | Four comparisons in UK aubergines in 2021 and the other twelve UK comparisons | `tableS17b_intervals.csv` |
| Fig. 4, Table S2 | Dimethomorph in Polish lettuce and all five disagreements between European surveys | `EFSA_trace_dictionary.csv`, `EFSA_labels.csv` |

The original differences are in mg/kg; the paper reports micrograms/kg. Positive differences mean a higher domestic average. The ranges describe values compatible with the measurements and reporting limits, not confidence intervals. Table 2 reports absolute minimum gaps and names the group with the higher average. Sample counts in Tables S1 and S2 are domestic / imported.

## Sources and earlier versions

[Provenance](PROVENANCE.md) identifies the USDA, EFSA and UK PRiF data sources. The code starts from frozen derived tables, not raw survey records. [Technical notes](Technical_Appendix.md) describe their preparation and additional analyses. AI assistance was used to prepare code and documentation.

The [previous release](https://doi.org/10.5281/zenodo.25189786) used a different title and figure numbering. Its eleven-figure layout remains available via `redraw_legacy.py` in a clean checkout. Those supplementary figures are not part of the current article.
