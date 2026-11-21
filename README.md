# pv-transition-risk

Code for a short-term PV power forecasting study: **can a weather-regime transition be anticipated from past
measurements only (no NWP), and does that help forecasting?** DKASC Alice Springs is the main dataset; the State
Grid solar stations (Chen & Xu, 2022) are used only to check that results repeat on another climate.
All design choices are made on DKASC; nothing is chosen or changed on State Grid. State Grid is used two ways.
Replication: the percentile rule (50th / 75th percentile, fixed beforehand) is fitted on each station's own training
split, as the method would be on any new site. Strict check: the DKASC-locked setting applies the DKASC training
percentiles to State Grid unchanged, so no threshold is fitted there at all. The common absolute thresholds were chosen
after the State Grid percentiles had been seen, so State Grid results under them are **not** independent; a sensitivity
grid shows that the conclusion does not depend on that choice (see Results).

This repository is **phase 1**: leakage-safe data preparation, regime and transition labels, the transition
feasibility test and the forecasting baselines. Not included yet: the deep hybrid experts (to be trained on a GPU),
the transition-risk-aware combination and its ablation (A, B1a, B1b, B2, C-ramp, C, Oracle), and cross-dataset
transfer.

## Install and test

```bash
pip install -r requirements.txt
python -m pytest -q
```

The 26 tests run on synthetic data and need no data files. Most of them are leakage tests (see below).

## Data (not in the repository)

| Dataset | What to put where |
|---|---|
| DKASC Alice Springs 2019–2020 (5 min) | Download the yearly CSVs from the DKASC website, then cut them: `python scripts/make_dkasc_cut.py Alice_Springs_2019.csv data/raw/dkasc_kesit_2019.csv.gz` (same for 2020). |
| State Grid solar stations 1, 2, 6 (15 min) | Put the `Solar station site N (Nominal capacity-XMW).xlsx` files in `data/raw/solar_stations/`. The original files and the processed ones both load; the processed files have no humidity column, so humidity is then missing. |

Paths can be changed with `PVTR_DATA_DIR` (DKASC cut files) and `PVTR_SG_DIR` (State Grid folder).

```bash
python scripts/run_feasibility.py                         # common absolute thresholds -> results/feasibility_absolute.csv
python scripts/run_feasibility.py --thresholds percentile # replication protocol -> results/feasibility_percentile.csv
python scripts/run_feasibility.py --thresholds dkasc-locked # DKASC percentiles on every dataset -> results/feasibility_dkasc_locked.csv
python scripts/run_feasibility.py --thresholds sensitivity # 0.04/0.08, 0.05/0.10, 0.06/0.12 -> results/feasibility_sensitivity.csv
python scripts/run_baselines.py                           # -> results/baselines.csv
python scripts/summarize_feasibility.py                   # win counts quoted in Results
```

## Method

| Step | Choice | Where |
|---|---|---|
| Resolution | 15 min. DKASC 5-min values are averaged; a 15-min value needs at least 2 of 3 readings. Gaps are not filled. | `pvtr/data.py` |
| Split | Chronological 70 / 10 / 20 % (train / validation / test), per dataset. | `pvtr/split.py` |
| Power range | Negative power is set to 0; power above 130 % of capacity is set to NaN and counted (no such values in the data used here). | `pvtr/data.py`, `pvtr/prepare.py` |
| Capacity | State Grid: nominal capacity from the file name. DKASC array `78_DKA_M11_3_Phase`: 99.9th percentile of **training** power (nominal value not in the data). Power is divided by capacity, so nRMSE and nMAE are % of capacity. | `pvtr/prepare.py` |
| Clear-sky power | Empirical envelope: for each 15-min slot of day d, the 95th percentile of the same slot over days d−30 … d−1, smoothed over neighbouring slots. A slot with fewer than 10 past values stays empty without blanking the rest of the day (on the data used here only the first 30 days are empty). | `pvtr/clearsky.py` |
| Daytime | Clear-sky power above 2 % of capacity and irradiance present. | `pvtr/prepare.py` |
| Clear-sky index | k = P / clear-sky power, clipped to [0, 1.5]. | `pvtr/prepare.py` |
| Variability | Std of k over the trailing 60 min (4 values). | `pvtr/regimes.py` |
| Regimes | Common absolute thresholds 0.05 / 0.10 → stable / variable / highly variable on both datasets. Percentile thresholds (50th / 75th of daytime training values of the same dataset, as in Hathat et al. 2026) are the replication protocol; 0.04 / 0.08 and 0.06 / 0.12 are a sensitivity grid. A fourth setting, DKASC-locked, applies the DKASC training percentiles (0.014 / 0.073) unchanged to every dataset, so no State Grid threshold is fitted there or chosen after looking at it. A new regime counts only after 30 min (2 steps). | `pvtr/regimes.py` |
| Transition label | Regime at t+h differs from regime at t (target only). Predicted for 1 h and 4 h; at 15 min the label overlaps the inputs. | `pvtr/regimes.py` |
| Feasibility model | LightGBM classifier on past-only features vs a naive classifier that knows only the current regime and time of day. | `pvtr/experiments.py` |
| Baselines | Persistence, smart persistence (k(t) × clear-sky power at t+h), LightGBM regressor. Trained, validated and scored on rows whose origin and target are both daytime and in the same split. All models are scored on one common set of rows. Horizons 15 min, 1 h, 4 h. | `pvtr/experiments.py` |
| Metrics | Power forecast: nRMSE, nMAE, nMBE (bias), MSE, R², skill vs smart persistence; on all daytime test rows, per regime at the origin, and in transition / no-transition windows. Transition risk: threshold-free ROC-AUC, PR-AUC, Brier skill, log-loss (cross-entropy) skill and expected calibration error; at one threshold, precision, recall, F1, MCC, balanced accuracy and accuracy next to the accuracy of always predicting "no change". The threshold maximises MCC on the validation split (confusion counts taken directly at every distinct predicted value) and is then fixed for the test split. Calibration error uses 10 equal-width bins for every result. | `pvtr/metrics.py` |

### Leakage safeguards

1. Chronological split; nothing is shuffled.
2. Fitted quantities (DKASC capacity proxy, percentile thresholds) use the training split only.
3. The clear-sky envelope of a day uses previous days only.
4. All rolling windows look back; the regime hysteresis uses past values only.
5. The only forward-shifted input is `pcs_future`, the clear-sky envelope at t+h. It is known at t when t and t+h are on the same day, which holds for every daytime target with h ≤ 4 h; a test checks this.
6. Labels and targets are the only other forward shifts, and a row is dropped when t and t+h fall in different
   splits, so no training or validation target comes from a later split.
7. LightGBM uses the validation split for early stopping; the test split is used only for scoring.

`tests/test_no_leakage.py` changes every value after a time t0 and checks that no input row at or before t0 changes.
`tests/test_boundaries.py` checks that no target crosses a split boundary and that gaps in the data do not break scoring.

## Results (test split, last 20 % of 2019–2020)

Feasibility, common thresholds (`results/feasibility_absolute.csv`):

| Dataset | Horizon | Change rate % | ROC-AUC full / naive | Brier skill % full / naive | MCC full / naive | ECE full / naive |
|---|---|---|---|---|---|---|
| DKASC | 1 h | 23.3 | 0.92 / 0.76 | 45 / 18 | 0.59 / 0.40 | 0.017 / 0.053 |
| DKASC | 4 h | 33.3 | 0.87 / 0.75 | 39 / 18 | 0.50 / 0.42 | 0.040 / 0.066 |
| SG 1 | 1 h | 42.6 | 0.88 / 0.75 | 43 / 19 | 0.60 / 0.37 | 0.036 / 0.045 |
| SG 1 | 4 h | 57.1 | 0.83 / 0.76 | 33 / 18 | 0.52 / 0.37 | 0.020 / 0.103 |
| SG 2 | 1 h | 50.6 | 0.78 / 0.72 | 25 / 15 | 0.44 / 0.35 | 0.032 / 0.058 |
| SG 2 | 4 h | 65.6 | 0.77 / 0.74 | 23 / 19 | 0.40 / 0.29 | 0.048 / 0.084 |
| SG 6 | 1 h | 37.0 | 0.86 / 0.75 | 37 / 17 | 0.55 / 0.39 | 0.037 / 0.059 |
| SG 6 | 4 h | 50.4 | 0.78 / 0.74 | 20 / 14 | 0.42 / 0.39 | 0.081 / 0.110 |

LightGBM baseline, nRMSE % of capacity (`results/baselines.csv`):

| Dataset | Subset | 15 min | 1 h | 4 h |
|---|---|---|---|---|
| DKASC | all daytime | 6.94 | 9.76 | 13.90 |
| DKASC | transition window | 8.92 | 13.65 | 18.03 |
| DKASC | no transition | 6.96 | 8.54 | 10.68 |
| SG 1 | transition / no transition | 5.32 / 5.26 | 10.92 / 8.92 | 15.96 / 14.00 |
| SG 2 | transition / no transition | 4.33 / 4.35 | 8.82 / 7.62 | 12.00 / 11.95 |
| SG 6 | transition / no transition | 6.13 / 6.16 | 11.13 / 8.93 | 14.88 / 11.74 |

Threshold choice (`results/feasibility_percentile.csv`, `results/feasibility_sensitivity.csv`,
`results/feasibility_dkasc_locked.csv`; the counts below are printed by `python scripts/summarize_feasibility.py`):

- Percentile thresholds (8 cells): the full model beats the naive one on ROC-AUC, PR-AUC, Brier skill, log-loss skill,
  MCC and calibration error in all 8.
- Sensitivity grid (24 cells): all 24 on ROC-AUC, PR-AUC, Brier skill, log-loss skill and calibration error; 23 of 24
  on MCC. The exception is State Grid station 6 at 4 h with 0.06 / 0.12 (MCC 0.44 vs 0.45, ROC-AUC 0.79 vs 0.75).
- DKASC-locked thresholds (8 cells): all 8 on ROC-AUC, PR-AUC, Brier skill and log-loss skill; 7 of 8 on MCC and 6 of 8
  on calibration error. At State Grid station 2, 4 h, the full model has no real advantage (ROC-AUC 0.732 vs 0.732,
  MCC 0.28 vs 0.38). With thresholds set only on DKASC, the State Grid margins shrink.

Accuracy and F1 are reported but not used to judge the classifier: where changes are the majority (State Grid at 4 h),
predicting "change" everywhere already gives a high F1, and plain accuracy moves with the change rate.

Reading: on DKASC, errors in transition windows are 60 % (1 h) and 69 % (4 h) higher than outside them; on State Grid
the gap is smaller and almost absent at 4 h for station 2.

### Caveats

- The DKASC capacity is a proxy, so DKASC nRMSE values shift if the nominal capacity differs.
- The 0.05 / 0.10 thresholds were chosen after seeing the State Grid percentiles, so State Grid results under them are not independent validation. The percentile version is the replication protocol and the DKASC-locked version the strict check; the sensitivity grid checks that conclusions do not hinge on the exact values.
- State Grid results above use the original files (with humidity). `results/data_checksums.txt` lists the SHA-256 of every input file behind the results.
- The two test periods (August–December 2020) fall in opposite seasons (southern vs northern hemisphere).
- One LightGBM seed; no hyperparameter search.
- At 15 min the transition label overlaps the 60-min variability window, so 15-min transition subsets are partly mechanical.

## Layout

```
pvtr/        config, data loading, split, clear-sky envelope, regimes, features, models, metrics, experiments
scripts/     make_dkasc_cut.py, run_feasibility.py, run_baselines.py
tests/       synthetic-data tests (leakage, split boundaries, preparation, regimes, envelope, split, metrics, smoke)
results/     CSV outputs of the scripts on the real data
```

## References

- Chen, Y., & Xu, J. (2022). Solar and wind power data from the Chinese State Grid Renewable Energy Generation Forecasting Competition. *Scientific Data*. https://doi.org/10.1038/s41597-022-01696-6
- Hathat, A., et al. (2026). Weather-regime-conditioned evaluation of photovoltaic power forecasts across two independent datasets. *Energies*, 19(22), 5404. https://doi.org/10.3390/en19225404
- Desert Knowledge Australia Solar Centre (DKASC), Alice Springs data. https://dkasolarcentre.com.au/
