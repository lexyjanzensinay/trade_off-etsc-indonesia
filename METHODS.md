# Experimental protocol

## Historical TLKM audit

The exploratory TLKM.JK sweep in Section 4-B used sktime 0.40.1 and scikit-learn 1.4.2. Its 485 test targets span 3 January 2024 through 19 January 2026. The rolling comparison in Section 4-D used sktime 0.36.0 and scikit-learn 1.4.2. Keep the versions in `requirements.txt` for the rolling comparison and offline checks.

Run python original_TLKM/audit.py to check the original ranking and both confusion matrices against the stored outputs in Tables I to III. The original sweep reused the evaluation segment. The audit reproduces its reported classification statistics from archived predictions. File numbers 7 and 6 are matched to penalties by confusion matrix. Both refit archives (files 7 and 6) contain only Datetime, y_true and y_pred. Neither records individual stopping times, so the mean fraction used and delay costs cannot be reconstructed from these files. The stage names exploratory_sweep and exploratory_refit identify reuse of the same 485 episodes. The archived file names alone do not identify alpha. The original training run was unseeded.

## Figure sources

Figure 1 is a static workflow diagram. For Figures 3 and 4, run `python plot_tlkm.py` with Python 3.9 and the pinned packages. The layout was checked with Arial on Windows. Other fonts may affect spacing. The script checks label bounds and overlaps. It reads the 20 archived sweep rows, independently checks the distinct non-dominated coordinates and preserves the published representative when points coincide. The two highlighted penalties rank first and second by original cost proxy. The penalty 0.1274 achieved the same accuracy as 0.0026 with a smaller used fraction. Neither refit archive supplies stopping times.

Figure 2 requires private inputs. Run this from the repository root with the original local files:

```sh
python plot_tlkm.py --windows data/windows --prices data/TLKM.csv
```

Supply one train and one test CSV matching `*train_windows*.csv` and `*test_windows*.csv` with Datetime, Label and Close_T0 through Close_T59, plus the TLKM calendar with Date. The historical reconstruction joins overlapping windows and uses the calendar for the leading dates. The final closes are reconstructed as the last training close multiplied by 3720/3780 and a test close of 3620. These conventions apply only to the archived figure. The script checks label direction for 2,118 training and 485 test windows and checks the two 60-bin histograms. Keep private inputs out of version control.

Figures 5–7 correspond to the rolling analysis in Section 4-D. The offline rebuild produces PNGs via report.py. The released vector files are preserved separately in output/figures.

## Seven-stock rolling comparison

For test year Y, fit starts in 2015 and ends in Y minus four. Calibration, trigger fitting and validation use the next three years separately. Test blocks are 2024, 2025 and a partial 2026. All windows and labels remain within one block. Later folds can use completed past years. There are 21 stock-period evaluations and 3,507 held-out targets. The last block starts after the old TLKM notebook ended. No past notebook result is used as a fitted model or a target metric.

The adapted CALIMERA implementation uses one MiniRocket and ridge classifier per checkpoint, logistic calibration, backward kernel ridge regressions, ten penalties and validation loss at 0.10. The raw ablation shares the calibrated penalty. ECEC and TEASER use the shared prefix labels and minimize the same validation loss over separate parameter grids. ECTS uses its own 1NN representation. All learned early decisions fall back to day 60. The majority baseline is charged for day 10. Processing all prefixes in a batch is an offline convenience. An action at a checkpoint depends only on scores up to that checkpoint.

The target is 1 for a non-decrease in the closing price between sessions 60 and 61 and 0 for a decline. With a stop at session t, the used fraction is t/60. For each stock and year, choose the first minimum validation loss on the ascending grid 0, 0.005, 0.01, 0.025, 0.05, 0.10, 0.20, 0.40, 0.80, 1.60. The evaluation weight stays at 0.10. The ten fixed-penalty series are for retrospective comparisons only.

## Files and evidence

| File under output | Purpose |
|---|---|
| splits.csv | Input dates, first target, counts and positive labels for 105 blocks |
| tuning.csv | Validation loss and selection flags by issuer, fold and candidate |
| predictions.csv | Target, action and stop for eight policies and ten sweep points |
| probabilities.csv | Matched raw and calibrated forecasts for all six checkpoints |
| folds.csv, years.csv, summary.csv | Stock-period, year and pooled results |
| times.csv, confusions.csv | Counts by stop and by class pair |
| bins.csv, calibration.csv | Occupied reliability bins, ECE, Brier score and forecast dispersion |
| sweep.csv, sensitivity.csv | Fixed learning penalties and alternative evaluation weights |
| intervals.csv | Paired circular block bootstrap results for 20 and 60 dates |
| tables/ | Eight rounded CSV tables including summary, stock-year panel and calibration |
| times.png, reliability.png, front.png | Stop times, reliability diagrams and non-dominated operating points |

The param field is alpha for CALIMERA, Raw and Sweep, a threshold for ECEC and run length for TEASER. FP and FN in the summaries are shares of all decisions. Round only for display. The bootstrap resamples dates jointly within each period and uses seed 42. Aggregate scores weight targets equally.

## Method provenance

See [source projects and implementation differences](ATTRIBUTION.md) for direct links to CALIMERA, the ML-EDM research hub and the ml_edm toolkit.

[References and evidence](REFERENCES.md) uses the citation numbers in the revised IJCDS manuscript (1571258411). Renault et al. [3] motivate separating prediction from triggering. Alert [13] and changing cost regimes [15] are discussed in the literature review only. The code evaluates no reinforcement-learning agent. The original ML-EDM distribution is not bundled. It informed the design of the ECEC and TEASER triggers.

Treat [2], [8], [9] and [10] as the primary references for CALIMERA, ECEC, TEASER and ECTS. The common weight W is 0.10 in run.py. The reported difference in Section 4-D is Raw minus CALIMERA. intervals.csv stores CALIMERA minus each comparator, so reverse the sign and exchange the endpoints. The raw policy uses the same selected alpha as CALIMERA. Probabilities in Figure 5 are for class 1 on every episode, including those already stopped.

Run python verify_article.py to cross-check the quantities quoted in Section 4-D and Tables IV, V and VI. Table VI uses the same class-1 probabilities as Figure 5, with ten equal-width bins, the mean squared probability error and sample SD. All 3,507 targets are included at each checkpoint. The original_TLKM audit covers the exploratory portion separately.

The implementation was written for this experiment. It does not include third-party ML-EDM source files. The supplied ML-EDM trigger definitions informed the ECEC fusion rule and TEASER input features. The one-class SVM uses a fixed scale rule. ECTS uses pure single-linkage clusters of size at least two, a discrete minimum prediction length and no early singleton decisions. See Section 4-D for the adaptations. Comparisons concern these implementations.

- Bilski and Jastrzębska, [CALIMERA](https://doi.org/10.1016/j.ipm.2023.103465).
- Lv et al., [ECEC](https://doi.org/10.1109/ACCESS.2019.2929644).
- Schäfer and Leser, [TEASER](https://doi.org/10.1007/s10618-020-00690-z).
- Xing, Pei and Yu, [ECTS](https://doi.org/10.1007/s10115-011-0400-x).
- Dempster et al., [MiniRocket](https://doi.org/10.1145/3447548.3467231).

## Data provenance

The downloader retrieves two daily chart responses per stock from Yahoo Finance and preserves existing files. The original download used the periods [1420070400,1767225600) and [1767225600,1796083200) in Unix seconds. On load, the second segment starts on 20 January 2026. The provider can change historical records or restrict requests. Inspect the MATCH or CHANGED message for each stock before comparing new results. The downloader was checked with stored files. The original network retrieval used PowerShell Invoke-WebRequest against the same endpoints.

To use an existing private snapshot, supply its directory with --data. Each symbol requires a file such as TLKM.json and a second file TLKM_26.json. The seven hashes in inputs.csv refer to cleaned frames serialized with LF line endings and 12 significant digits. Market data and network access are unnecessary for offline verification. New downloads may differ from the study data.

## Calibration and uncertainty

At each checkpoint, partition class-1 probabilities into ten equal-width bins. Assign an internal boundary to the bin on its right and include 1 in the last bin. ECE is the sum of absolute differences between bin mean probability and observed frequency, weighted by the share of targets in each bin. The binary Brier score is the mean squared probability error. SD uses the sample denominator. The 60-session bootstrap interval for Raw minus CALIMERA spans zero. Overlapping windows and the shared market limit generalization.
