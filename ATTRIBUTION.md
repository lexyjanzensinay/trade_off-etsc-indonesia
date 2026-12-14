# Attribution and implementation differences

## Source projects

| Source | Role in this study |
|---|---|
| [JakubBilski/CALIMERA](https://github.com/JakubBilski/CALIMERA) · [Bilski and Jastrzębska, 2023](https://doi.org/10.1016/j.ipm.2023.103465) | Original cost-aware stopping method and reference implementation. The historical TLKM archive holds results from the exploratory experiment. |
| [ML-EDM/ML-EDM](https://github.com/ML-EDM/ML-EDM) | Research hub for early decision making. It points readers to the toolkit below. |
| [ML-EDM/ml_edm](https://github.com/ML-EDM/ml_edm) · Renault et al., *ml_edm package: a Python toolkit for Machine Learning based Early Decision Making* (2024) | The ECEC and TEASER trigger definitions informed the implementations in run.py. The toolkit is distinct from the survey in reference [3]. |

## Implementation map

- **CALIMERA.** The function `policy` fits backward kernel ridge regressions. In `fold`, each checkpoint uses multivariate MiniRocket, ridge classification and a separate chronological block for logistic calibration. The study fixes the ridge penalty at 10. The supplied upstream example uses RidgeClassifierCV.
- **[ECEC](https://doi.org/10.1109/ACCESS.2019.2929644).** The reference module is `src/ml_edm/trigger/_ecec.py`. Our implementation combines class-conditional frequencies over successive predictions and selects among nine thresholds by validation loss.
- **[TEASER](https://doi.org/10.1007/s10618-020-00690-z).** The reference module is `src/ml_edm/trigger/_teaser.py`. Our one-class SVM uses a fixed scale rule and validation chooses one to five consecutive accepted predictions of the same class.
- **[ECTS](https://doi.org/10.1007/s10115-011-0400-x).** The function `ects` uses nearest-neighbour stability and pure clusters on six checkpoints. No early decisions are made for singletons.

The study team evaluated these adaptations using a common delay weight, matched target dates and rolling splits for seven Indonesian stocks. The [protocol](METHODS.md) documents the separate historical audit and the limitations of the archived predictions. [References](REFERENCES.md) preserves the manuscript numbering. [CITATION.cff](CITATION.cff) credits the study software.

## Source records and reuse

The supplied ml_edm archive records `93ffd9380dc80b30f258e833ad847aa2bdb0559b` in its ZIP comment. This is archive metadata. The supplied CALIMERA bundle has no commit identifier and includes a local TLKM notebook. We do not attribute that notebook to the upstream developers.

The supplied ml_edm LICENSE contains only `TODO`. The supplied CALIMERA folder contains no license file. These observations concern the inspected snapshots. Consult the maintainers for permissions before redistributing upstream code. This package excludes the upstream source archives and provides no license on their behalf.

## Dependencies and data

The runner uses [sktime](https://github.com/sktime/sktime) for [MiniRocket](https://doi.org/10.1145/3447548.3467231) and [scikit-learn](https://github.com/scikit-learn/scikit-learn) for estimators and preprocessing. [Requirements](requirements.txt) lists the study environment. Daily quotes come from [Yahoo Finance](https://finance.yahoo.com/quote/TLKM.JK/history/). Raw market files are excluded. The input hashes in [inputs.csv](inputs.csv) refer to the cleaned rolling-study series.
