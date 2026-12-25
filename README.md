# Accuracy–earliness trade-offs in Indonesian stocks

[Indonesian guide](PANDUAN.md) · [Methods and data dictionary](METHODS.md) · [Explore results](Explore.ipynb) · [References](REFERENCES.md)

How much of a 60-session window does a classifier need to predict whether the next closing price will decline? This repository compares early decisions on **TLKM, BBCA, ANTM, ASII, ICBP, KLBF and UNTR**. It accompanies the IJCDS study *Accuracy–Earliness Trade-Offs in Calibrated Early Time Series Classifier* by Lexy Janzen Sinay, Adhitya Ronnie Effendie and Gunardi.

The exploratory TLKM.JK sweep (Section 4-B) used sktime 0.40.1. The seven-stock comparison (Section 4-D) used sktime 0.36.0. See the [experimental protocol](METHODS.md#historical-tlkm-audit) for the two environments.

## Original software and research sources

- [CALIMERA by Jakub Bilski](https://github.com/JakubBilski/CALIMERA) accompanies the [method of Bilski and Jastrzębska](https://doi.org/10.1016/j.ipm.2023.103465). Our rolling experiment implements an adapted stopping policy.
- [ML-EDM research hub](https://github.com/ML-EDM/ML-EDM) collects research materials. The separate [ml_edm Python toolkit](https://github.com/ML-EDM/ml_edm) provided implementation references for ECEC and TEASER.

See [Attribution and implementation differences](ATTRIBUTION.md) for the original methods, the source snapshots and how the study adapts them. Neither upstream repository is installed by the runner.

## Results at a glance

Across 3,507 targets in 21 stock-year folds, CALIMERA used 21.42 sessions on average. Its loss was close to the fixed midpoint policy. The majority rule had the lowest loss but missed every decline. The relative value of earlier decisions depends on the error cost and the cost of waiting.

| Policy | Accuracy ↑ | Window used ↓ | Loss ↓ |
|---|---:|---:|---:|
| Majority | 0.5298 | 0.1667 | 0.4869 |
| TEASER | 0.4933 | 0.2548 | 0.5322 |
| ECEC | 0.5078 | 0.4314 | 0.5353 |
| Fixed | 0.5147 | 0.5000 | 0.5353 |
| CALIMERA | 0.4990 | 0.3570 | 0.5367 |
| Raw | 0.5021 | 0.5726 | 0.5551 |
| Full | 0.5096 | 1.0000 | 0.5904 |
| ECTS | 0.4990 | 0.9958 | 0.6006 |

Each target receives equal weight. Loss equals the error rate plus 0.10 times the mean fraction of the window used. These scores measure classification decisions, not trading returns. The test periods cover 2024, 2025 and part of 2026.

![Accuracy and loss versus fraction observed for the ten fixed penalties](output/front.png)

[Stock-year comparisons](output/tables/panel.csv) · [Calibration scores](output/tables/calibration.csv) · [Reliability diagrams](output/reliability.png) · [Stopping times](output/times.png) · [Uncertainty intervals](output/intervals.csv)

## Reproduce offline

Use a clean 64-bit Python 3.9 environment. The reference run used 3.9.13 on Windows. From the repository root, run these commands with the environment active.

~~~sh
python -m pip install -r requirements.txt
python reproduce.py verify
python reproduce.py rebuild
~~~

- **verify** checks the released files, the archived TLKM sweep and refits, the rolling comparison, both frontiers and all 36 calibration estimates.
- **rebuild** starts from four archived CSVs and regenerates summary data, eight presentation tables and three PNG plots. It compares the numerical results and rounded tables with the release. Plot rendering may vary across systems.
- Each invocation creates a separate folder under `runs/`. The runner preserves the released `output/` and caps numerical workers at one. Keep Python assertions enabled.

## Repeat model fitting

**Data access for the rolling study.** The paper describes the Yahoo Finance downloader included in the [version used during proofreading](https://github.com/lexyjanzensinay/trade_off-etsc-indonesia/tree/979963e1cec0fe45213672b0d5cf50d8fce830c6). To respect the provider's access conditions, we replaced automatic downloads with [local input validation](validate_inputs.py). This change affects only how the training data are supplied. The preprocessing, models, evaluation protocol and archived results remain unchanged.

To check the archived results without market data, follow [Reproduce offline](#reproduce-offline). To fit the models again, use `--data` to point to a folder containing 14 Yahoo Finance chart JSON files obtained with permission, two per stock (for example, `TLKM.json` and `TLKM_26.json`). See the [input specifications](METHODS.md). Training stops if required files are missing or the processed data fail the checks below.

~~~sh
python reproduce.py train --data "/path/to/private/quotes"
~~~

The training runner checks all seven input hashes before fitting. If a provider revision changes a hash, use the offline workflow to inspect the original evidence. Private inputs are copied into the local training run. Keep both `data/` and `runs/` out of public archives. The lower-level scripts write in place when called directly.

## Two experiments

| Experiment | Evidence | Scope |
|---|---|---|
| Historical TLKM | [Archived exports](original_TLKM/) | Tables I–III. Exploratory sweep on 485 reused windows. Only the archived results can be audited. |
| Rolling comparison | [Run](run.py) · [Report](report.py) · [Tables](tables.py) | Tables IV–VI and Figures 5–7. Separate chronological calibration, trigger fitting, validation and test blocks. |

The historical training run was unseeded and its prediction files omit stopping times. The rolling comparison uses adaptations of CALIMERA, ECEC, TEASER and ECTS. See [implementation details](METHODS.md) for the differences, metrics and file descriptions.

## Funding

This research was funded by the Indonesia Endowment Fund for Education (LPDP), Ministry of Finance of the Republic of Indonesia.

## Citation and reuse

Use [CITATION.cff](CITATION.cff) for software attribution. Cite the original methods listed in [REFERENCES.md](REFERENCES.md). No raw market data or paper files are included. The authors have not specified a software license for this distribution. Third-party data and software retain their own terms.

## Final vector figures

These standalone plots match the revised IJCDS LaTeX package. The manuscript and LaTeX sources are excluded.

- [Figure 1 — CALIMERA workflow](output/figures/fig01_calimera_workflow.pdf)
- [Figure 2 — TLKM split and label distribution](output/figures/fig02_tlkm_data_split.pdf)
- [Figure 3 — TLKM penalty sweep](output/figures/fig03_tlkm_alpha_sweep.pdf)
- [Figure 4 — TLKM accuracy and speed](output/figures/fig04_tlkm_accuracy_speed_tradeoff.pdf)
- [Figure 5 — Reliability diagrams](output/figures/fig05_reliability_diagrams.pdf)
- [Figure 6 — Decision times](output/figures/fig06_decision_times.pdf)
- [Figure 7 — Pareto frontiers](output/figures/fig07_pareto_frontiers.pdf)

Run `python plot_tlkm.py` after installing the pinned dependencies to draw Figures 3 and 4 from the archived sweep. The script writes to `runs/figures/` and leaves the released files unchanged. See [Methods](METHODS.md#figure-sources) for Figure 2 and private input requirements. Use `python reproduce.py verify` to check the released PDFs against their SHA-256 hashes.
