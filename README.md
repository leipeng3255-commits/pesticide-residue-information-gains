# US and European surveys rarely show whether domestic or imported produce has higher pesticide residues

Lei Peng, Xinxin Liu, Jun Chen, Fang Zhao, Xingtao Zhang, Dongjing Zhang, Weiwei Wang, Qingsheng Liu, Rong Li and Jiuliang Xu

This repository contains the derived data and code for comparing average pesticide residues in domestic and imported samples of the same food. The comparisons describe the samples tested, not the safety of different origins.

**Archive:** [Zenodo, all versions](https://doi.org/10.5281/zenodo.25188093). The R program reproduces Figures 1-3 and S1 and Tables 1, 2, S1 and S2. The derived data are unchanged from [v1.1.0](https://doi.org/10.5281/zenodo.25226237).

## Reproduce the figures and tables

From the repository root, with R (tested on 4.6.1), ggplot2 4.0 or later, ragg, svglite and systemfonts:

```bash
python3 verify_sha256.py
Rscript --vanilla draw.R
```

The first command verifies the release files using the Python standard library. The second writes three main figures and one supplementary figure (SVG, PDF, PNG and 600 dpi RGB LZW TIFF), 20 CSV files and session information to `build/paper/`. The R code can also run by itself. See [rendering notes](R_figures.txt) for definitions and [sources](sources.csv) for the exact input paths and hashes. Helvetica Neue was used for the article; font substitutions can change label spacing.

| Article | Survey and evidence | Derived files under `data/` |
|---|---|---|
| Fig. 1, Table 1 | Quantified results, differences in average residues and completeness of the records | `figure1E.csv` |
| Fig. 2a | Withholding one group's reporting limits | `figure1H.csv`, `figure2H.csv` |
| Fig. 2b-d, Tables 2 and S1 | Four UK aubergine comparisons and twelve other vegetable comparisons | `tableS17a_candidates.csv`, `tableS17b_intervals.csv` |
| Fig. 3a | Fourteen residues in fresh blackberries in both US surveys | `PDP2023_baseline_signed_tipping.csv`, `PDP2024_baseline_signed_tipping.csv` |
| Fig. 3b-c, Table S2 | Matched European surveys and all five disagreements | `matched_keys.csv`, `EFSA_trace_dictionary.csv`, `EFSA_labels.csv`, `EFSA2024V2_baseline_signed_tipping.csv`, `tableS15a_efsa_common_support_stress.csv` |
| Fig. S1 | Sample minima, group priority and hypothetical concentration changes | `figure1G.csv`, `figure2H.csv`, `fixed_scenario_summary.csv`, all three `*_baseline_signed_tipping.csv` files |

The original differences are in mg/kg; the paper reports micrograms/kg. Positive differences mean a higher domestic average. Figure 3a shows absolute minimum gaps and indicates origin separately. The ranges in Figures 2 and 3 describe values compatible with measurements and reporting limits, not confidence intervals. Sample counts in Tables S1 and S2 are domestic / imported.

## Sources and earlier versions

[Provenance](PROVENANCE.md) identifies the USDA, EFSA and UK PRiF data sources. The code starts from frozen derived tables, not raw survey records. [Technical notes](Technical_Appendix.md) describe their preparation and additional analyses. AI assistance was used to prepare code and documentation.

For historical work only, install the Python dependencies in `requirements.txt`. `redraw_v110.py` reproduces the four figures and five tables of v1.1.0 in `build/v110/`. `redraw_legacy.py` retains the [v1.0.3 layout](https://doi.org/10.5281/zenodo.25189786). Neither is the current renderer.
