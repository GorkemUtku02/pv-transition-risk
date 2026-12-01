# pv-transition-risk

Code, results and paper source for a short-term PV power forecasting study: **which forecasters stay accurate when
the weather regime changes, and does that hold at other sites?** 29 forecasters are compared inside weather-regime
transitions: eight deep models (xLSTM, Mamba, TimeXer, PatchTST, iTransformer, DLinear, CNN-BiLSTM-Attention,
TCN-BiLSTM), the pairwise averages and a static ensemble of the three experts, five learned combinations, versions
of a risk-gated network (TRG-Net, which gates the three experts by a predicted risk of a regime change), LightGBM, the
zero-shot Chronos-2 foundation model, persistence and smart persistence. All are trained, scored and reported in
the same way; the study does not put forward any one of them. No numerical weather prediction is used.

- **Data.** DKASC Alice Springs (2019–2020, 15 min) is the only training set: every model, setting and choice is made
  on it. State Grid stations 1, 2 and 6 (Chen & Xu, 2022) are test sets only: models trained on DKASC are applied to
  them without retraining (decision 10).
- **Protocol.** Chronological 70 / 10 / 20 split. Every rule is in a dated decision log (`docs/kararlar.md`). The
  comparison of all forecasters, the model confidence set and most other analyses were defined after the test split
  was scored and are labelled exploratory; one test, of TRG-Net against its own components, had its rules fixed on
  validation before (decision 9). Every result file carries a provenance record.
- **Paper.** LaTeX source in `paper/`, prepared for *Solar Energy* (`docs/gonderim-listesi.md`); its tables and
  number macros are generated from the result files. Presentation decisions are in the decision log (decisions 14
  and 17); no analysis or result changed with them.

## Status (1 December 2026)

The experiments of the paper draft are done; the paper is being prepared for submission to *Solar Energy*. The
fine-tuning experiment (decision 19, exploratory, rules fixed before any run) is done and scored once: the transferred
models fine-tuned on each State Grid station's last 28 days. No fine-tuned model beat smart persistence at 1 h; at
4 h TimeXer and the two averages containing it did at stations 2 and 6; none beat Chronos-2
(`results/finetune_scores.csv`, `results/finetune_inference.json`, paper Section "Fine-tuning on the last 28 days of a new plant"). A learning-rate sensitivity check is planned (decision 20,
exploratory, validation split only): the eight standalone deep models on DKASC at 3e-4 and 3e-3 besides the 1e-3 of
every run (`scripts/run_lr_check.py` on Kaggle, `scripts/score_lr_check.py`).

## Main results

### All forecasters on the DKASC test split

7 Aug – 31 Dec 2020, transition windows (origins where the weather regime changes within the horizon). nRMSE in % of
capacity, mean of the per-seed values (3 seeds); lower is better. **Bold / yes:** in the 90% model confidence set,
i.e. not distinguishable from the best at the 10% level (exploratory, day bootstrap; decision 14,
`results/exploratory_mcs.json`). Full tables: `results/paper/tables.md`.

| # | Model | Type | 1 h | in MCS (1 h) | 4 h | in MCS (4 h) |
|---|---|---|---|---|---|---|
| 1 | Static ensemble of the 3 experts | fixed combination | **11.15** | yes | **14.27** | yes |
| 2 | Mamba+TimeXer average | average of two | **11.17** | yes | **14.37** | yes |
| 3 | TRG-Net 2 branches, Mamba+TimeXer, no risk loss | gated hybrid | **11.18** | yes | **14.76** | yes |
| 4 | xLSTM+TimeXer average | average of two | **11.22** | yes | **14.46** | yes |
| 5 | TRG-Net 2 branches, Mamba+TimeXer | gated hybrid | **11.25** | yes | **14.69** | yes |
| 6 | Mamba | deep model | **11.28** | yes | **14.50** | yes |
| 7 | xLSTM+Mamba average | average of two | **11.28** | yes | **14.35** | yes |
| 8 | TRG-Net 2 branches, xLSTM+Mamba | gated hybrid | **11.33** | yes | **14.68** | yes |
| 9 | TRG-Net 2 branches, xLSTM+Mamba, no risk loss | gated hybrid | **11.36** | yes | **14.49** | yes |
| 10 | TRG-Net 2 branches, xLSTM+TimeXer | gated hybrid | **11.36** | yes | **14.54** | yes |
| 11 | TCN-BiLSTM | deep model | **11.38** | yes | **14.40** | yes |
| 12 | TRG-Net 2 branches, xLSTM+TimeXer, no risk loss | gated hybrid | **11.41** | yes | **14.59** | yes |
| 13 | LightGBM | gradient boosting | **11.47** | yes | **15.15** | yes |
| 14 | TimeXer | deep model | **11.50** | yes | **15.00** | yes |
| 15 | TRG-Net (3 branches), no risk loss | gated hybrid | **11.53** | yes | **14.78** | yes |
| 16 | xLSTM | deep model | **11.56** | yes | **14.67** | yes |
| 17 | iTransformer | deep model | **11.60** | yes | **15.04** | yes |
| 18 | TRG-Net (3 branches) | gated hybrid | **11.66** | yes | **14.90** | yes |
| 19 | TRG-Net, Oracle gate (sees the future label) | diagnostic | 11.70 | — | 14.87 | — |
| 20 | CNN-BiLSTM-Attention | deep model | **11.73** | yes | **15.18** | yes |
| 21 | PatchTST | deep model | **11.79** | yes | **15.77** | yes |
| 22 | DLinear | deep model | 11.87 | no | 15.75 | no |
| 23 | B1b | learned combination | 12.12 | no | 16.51 | no |
| 24 | Smart persistence | reference | 12.13 | no | 17.02 | no |
| 25 | B1a | learned combination | 12.14 | no | 16.53 | no |
| 26 | Chronos-2 (zero-shot) | foundation model | 12.40 | no | 19.28 | no |
| 27 | B2 | learned combination | 13.23 | no | 16.62 | no |
| 28 | C | learned combination | 13.56 | no | 16.83 | no |
| 29 | C-ramp | learned combination | 13.80 | no | 16.72 | no |
| 30 | Persistence | reference | 20.68 | no | 50.58 | no |

- **Model confidence set.** 20 of the 29 forecasters cannot be told apart from the best at either horizon: every
  trained deep model except DLinear, the averages, the static ensemble, every TRG-Net version and LightGBM. Outside
  the set at both horizons: smart persistence, Chronos-2, persistence, DLinear and the learned combinations.
  Sensitivity checks: with 3-day blocks 20 / 21 models, with independent seed indices 20 / 23.
- **Combining.** Each two-model hybrid against each of its two components (24 comparisons): 1 significant (the
  Mamba+TimeXer average against TimeXer at 1 h); no hybrid beat both of its components
  (`results/exploratory_pairwise.json`). The best hybrid chosen on validation (xLSTM+Mamba average) beat smart
  persistence (Δ −0.85 / −2.67; Holm p 0.027 / 0.002) and Chronos-2 (Holm p 0.004 / < 0.001), but not the best
  single model (Holm p 0.40 / 0.99).
- **Risk-gated network (planned test, decision 9).** TRG-Net against the strongest of its own components (1 h:
  xLSTM+Mamba average; 4 h: xLSTM). Not supported: 11.66 vs 11.28 (Δ +0.38, upper bound 0.92) and 14.90 vs 14.67 (Δ +0.23, upper bound
  0.97); the all-daytime guard failed (1.066, 1.081). The risk loss gave no gain (Δ +0.13 / +0.12 against the same
  network without it), its risk head was a weaker classifier than a stand-alone LightGBM (ROC-AUC 0.72 / 0.74 vs
  0.86 / 0.85), a gate given the true future label (Oracle) did not help, and larger risk-loss weights (λ = 0.3 and
  1.0) did not change the result (`results/test_inference.json`, `results/exploratory_lambda.json`).

### Transfer to State Grid, without retraining

Transition windows, nRMSE % at 1 h / 4 h (`results/transfer_inference.json`, `results/paper/tables.md`):

| Model | Station 1 | Station 2 | Station 6 |
|---|---|---|---|
| Chronos-2 (zero-shot) | **10.96** / 20.46 | **9.34** / **14.12** | 10.11 / **16.84** |
| Smart persistence | 11.04 / **18.92** | 10.14 / 17.01 | **10.09** / 18.13 |
| Mamba+TimeXer average | 15.79 / 19.03 | 12.36 / 19.00 | 10.55 / 18.78 |
| xLSTM+TimeXer average | 17.58 / 20.30 | 13.70 / 20.21 | 10.98 / 17.63 |
| TimeXer | 16.88 / 21.85 | 13.04 / 17.55 | 11.44 / 18.41 |
| TRG-Net (3 branches) | 20.71 / 21.18 | 14.13 / 22.21 | 11.46 / 19.89 |
| TRG-Net, no risk loss | 20.86 / 21.52 | 14.41 / 22.96 | 11.87 / 20.22 |
| Mamba | 23.01 / 23.36 | 13.56 / 22.75 | 10.86 / 20.87 |
| xLSTM+Mamba average | 24.58 / 24.23 | 14.87 / 23.30 | 11.26 / 19.22 |
| xLSTM | 27.16 / 26.88 | 16.95 / 25.96 | 13.54 / 18.90 |

- No DKASC-trained model beat smart persistence at 1 h, at any station; Chronos-2 had the lowest error in 4 of the
  6 station–horizon cases. Among the DKASC-trained models (persistence aside), TimeXer and the averages containing it
  transferred best; xLSTM had the highest error in 5 of 6 cases (Mamba at station 6, 4 h).

**In short:** in-domain, the recent deep models, their simple combinations and LightGBM are statistically one group
inside the transitions, and combining (simple, learned or gated) adds little; at a new site without training
history, a zero-shot foundation model or persistence is the safer start. Transitions themselves can be predicted
from past data (phase 1 below), but that did not improve the forecasts.

## Protocol history

**Main protocol (decided 21 November 2026):** the regime thresholds are the 50th / 75th percentiles of the DKASC
training split (0.014 / 0.073), applied unchanged to every dataset ("DKASC-locked"), so no State Grid value enters a
threshold. State Grid was first also meant for replication (the method retrained on each station's training split
with the settings locked on DKASC); decision 10 (25 November 2026) made it a test set only. Two other threshold
settings are kept as sensitivity checks only: percentiles fitted on each dataset's own training split, and the common
absolute 0.05 / 0.10, which were chosen after the State Grid percentiles had been seen and are therefore **not**
independent.

**Phase 1 (done):** leakage-safe data preparation, regime and transition labels, the transition feasibility test and
the forecasting baselines. **Phase 2 (done):** input windows, the three expert forecasters (xLSTM, Mamba, TimeXer), five
reference forecasters (PatchTST, iTransformer, DLinear, CNN-BiLSTM-Attention, TCN-BiLSTM), the training loop and a
parallel, resumable training script are in `pvtr/deep/` and `scripts/train_models.py`; long runs go to Kaggle
(`kaggle/`). The 96 standalone runs (8 models × 4 datasets × 3 seeds) were trained on Kaggle on 24 Nov 2026 and are
in `results/deep/` (validation forecasts; test forecasts without labels, not scored). Their validation scores, with
the equal-weight averages of each pair of experts, LightGBM, persistence and smart persistence on the same rows, are in
`results/validation_scores.csv` (`scripts/score_validation.py`, `pvtr/scoring.py`). Planned test since 25 Nov 2026
(`docs/kararlar.md`, decision 4): TRG-Net against the strongest of its own components and their simple combinations;
the strongest of all models is reported alongside. TRG-Net, its no-BCE control and its Oracle are in
`pvtr/deep/trgnet.py` and `scripts/train_trgnet.py`, with the details and the lambda rule fixed before any result
(decision 5). Trained on DKASC so far (Kaggle session 3): lambda = 0.1 chosen on validation
(`results/selection/lambda.json`). Decision 6: the three-branch network and the three two-branch networks are
compared on DKASC validation and one is chosen before State Grid and before the test split
(`scripts/select_version.py` → `results/selection/version.json`). The frozen-expert combinations (static ensemble,
B1a, B1b, B2, C, C-ramp; decision 7) are scored out-of-fold on validation (`scripts/score_combiners.py` →
`results/validation_scores_combiners.csv`). The comparator and the strongest rival are chosen with
`scripts/select_rivals.py` once Chronos-2 is scored. Chronos-2 zero-shot (decision 8) runs on Kaggle
(`scripts/run_chronos.py`, run name `chronos2`) and is scored with `scripts/score_chronos.py`. The test split is
scored once with `scripts/score_test_split.py` (decision 9; it first recomputes every choice from its inputs and
refuses if one disagrees with its file). Decision 10: every model is trained on DKASC only; other datasets are test
sets. For transfer, xLSTM, Mamba, TimeXer, TRG-Net and its no-BCE control are trained once on DKASC without DHI and
applied unchanged to State Grid 1, 2 and 6 (`pvtr/transfer.py`, `scripts/run_transfer.py`, Kaggle plan name
`transfer`; runs in `results/deep/dkasc-nodhi/` and `results/deep/<station>-transfer/`). On State Grid the
"Total solar irradiance" column is the irradiance input in place of DKASC's GHI, an assumption described in
decision 10 and documented by `scripts/check_sg_irradiance.py`; every applied run checks and records the column.
The transfer is scored once by `scripts/score_transfer.py` (after a rehearsal on the validation splits), which
requires `scripts/check_transfer_weights.py` to have tied every applied run to its source run's weights.
After both test splits were opened: exploratory comparisons (`scripts/exploratory_comparisons.py` and
`scripts/pairwise_hybrids.py`, each two-model hybrid against its two components; decision 11, always labelled exploratory)
and the exploratory extension of TRG-Net's lambda grid to 0.3 and 1.0 (decision 12: new files only,
`pvtr/deep/trg_extra.py`, `scripts/train_trgnet_extra.py` on the project computer, `scripts/lambda_extension.py`)
and the model confidence set of every forecaster (decision 14: `pvtr/mcs.py`, `scripts/model_confidence_set.py`), and before submission the metric check and the experts' error similarity (decision 16: `scripts/metric_robustness.py`, `scripts/expert_diversity.py`) and a figure of the data and regime labels on three training days (`scripts/make_data_figure.py`) and the paper's tables and figures (`scripts/make_paper_tables.py`,
`scripts/make_paper_figures.py`; they only read the result files). The paper's LaTeX source is in `paper/`; its
tables and number macros are written by `scripts/make_latex.py` from the result files, so no number is typed by hand. The State Grid runs of the
standalone models (the former replication) are kept in the repository but not used.

## Repository map

A map of every file grouped by task (data, preprocessing, training, scoring, paper), in Turkish, is in
[`KOD_HARITASI.md`](KOD_HARITASI.md). The files stay where they are: every provenance record names its code files by
path.

| Folder | What is in it | Who wrote it |
|---|---|---|
| `pvtr/` | The method: data loading, preparation, regimes, features, models, metrics, provenance records | Us |
| `pvtr/deep/` | Phase 2: input windows, the three experts, five reference models, the training loop, one training run | Us |
| `kaggle/` | Notebook (plan and a few lines that find the package), `launch.py`, steps for the long training runs on Kaggle and the session log (`OTURUMLAR.md`); the session itself is `scripts/kaggle_session.py` | Us |
| `pvtr/third_party/` | Code taken from other projects (xLSTM, Mamba, TimeXer, PatchTST, iTransformer, DLinear), each folder with its licence, `SOURCE.md` and `MANIFEST.json` | Others; our few changes are marked `# pvtr change:` |
| `scripts/` | Entry points; every result file is written by one of them | Us |
| `tests/` | Tests on synthetic data, most of them leakage tests | Us |
| `results/` | Result files, each with a `.meta.json` provenance record, and `data_checksums.txt` | Written by `scripts/` only |
| `docs/` | Proposal (`teklif.md`), model selection (`model-secimi.md`), pre-registered decisions (`kararlar.md`), data sources (`data-sources.md`), paper-to-result map (`paper-trace.md`), source audit (`kaynak-denetimi.md`) | Us |
| `incelemeler/` | Independent reviews by GPT (Codex) of every work package and our answer to each point | Review requests and answers: us; reviews: GPT |
| `data/` | Data files, not in git; sources and checksums in `docs/data-sources.md` | DKASC; Chen & Xu (2022) |
| `runs/` | Live training logs for TensorBoard, not in git | Written by the training scripts |
| `pv-transition-risk.code-workspace` | VS Code workspace: Python environment and tasks (tests, data check, provenance check, TensorBoard). Open it with a double-click; run a task from Terminal → Run Task. No task runs by itself. | Us |

## Provenance: where every number comes from

- **Data:** `docs/data-sources.md` gives the download page or repository and commit, the date and the SHA-256 of
  every file; `python scripts/verify_data.py` checks the local copies.
- **Results:** each file in `results/` has a `<file>.meta.json` record with the command, the SHA-256 of every
  repository file the producing process used (its script and imported modules, the licence, source and manifest of
  each third-party package it imported, `requirements*.txt`; for a test report the whole code scope and `tests/`),
  one hash over the whole code scope for reference, the git commit and whether the working tree matched it, the path and SHA-256 of the result and of every input file, every
  installed package with its version, and the hardware (`pvtr/provenance.py`). `python scripts/check_provenance.py
  --strict` checks that result, code and data are consistent with the record. These checks, like the Kaggle package
  check and the finished-run check, catch accidental changes, damage and drift; they cannot show that files and
  records were not edited together on purpose, which rests on git history and the reviews. `results/data_verification.csv` and `results/tests/*.xml` keep
  the data check and the test run with their own records.
- **Paper:** `docs/paper-trace.md` maps each table and figure to its result file. Numbers are copied from result
  files only.
- **Decisions:** `docs/kararlar.md` fixes the primary metric and pass criterion before any deep-model result;
  `incelemeler/` keeps every review and answer.
- **Code from others:** only under `pvtr/third_party/`, with its licence and source.

## Install and test

```bash
pip install -r requirements.txt
python -m pytest -q
```

The 161 tests run on synthetic data and need no data files. Most of them are leakage tests (see below). The tests of
the deep models need PyTorch and are skipped without it. GPU environment: `_calistir/KURULUM.bat` installs PyTorch
2.11 (CUDA 12.8 build) into its own folder; then `pip install -r requirements-gpu.txt`.

## Data (not in the repository)

| Dataset | What to put where |
|---|---|
| DKASC Alice Springs 2019–2020 (5 min) | Download the yearly CSVs from the DKASC website, then cut them: `python scripts/make_dkasc_cut.py Alice_Springs_2019.csv data/raw/dkasc_kesit_2019.csv.gz` (same for 2020). |
| State Grid solar stations 1, 2, 6 (15 min) | Put the `Solar station site N (Nominal capacity-XMW).xlsx` files in `data/raw/solar_stations/`. The original files and the processed ones both load; the processed files have no humidity column, so humidity is then missing. |

The default folder is `data/raw/` in the repository (ignored by git). Paths can be changed with `PVTR_DATA_DIR`
(DKASC cut files) and `PVTR_SG_DIR` (State Grid folder). Sources, versions and checksums: `docs/data-sources.md`;
`python scripts/verify_data.py` checks the local files. The results use the **original** State Grid files.

```bash
python scripts/run_feasibility.py                          # main: DKASC-locked -> results/feasibility_dkasc_locked.csv
python scripts/run_baselines.py                            # main: DKASC-locked -> results/baselines_dkasc_locked.csv
python scripts/run_feasibility.py --thresholds percentile  # sensitivity -> results/feasibility_percentile.csv
python scripts/run_baselines.py --thresholds percentile    # sensitivity -> results/baselines_percentile.csv
python scripts/run_feasibility.py --thresholds absolute    # sensitivity (0.05/0.10) -> results/feasibility_absolute.csv
python scripts/run_baselines.py --thresholds absolute      # sensitivity (0.05/0.10) -> results/baselines.csv
python scripts/run_feasibility.py --thresholds sensitivity # 0.04/0.08, 0.05/0.10, 0.06/0.12 -> results/feasibility_sensitivity.csv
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
| Regimes | Std of k → stable / variable / highly variable. Main: DKASC-locked thresholds, the 50th / 75th percentiles of daytime std_k on the DKASC training split (0.014 / 0.073, as in Hathat et al. 2026 but fitted on DKASC only), applied unchanged to every dataset. Sensitivity only: the same percentiles fitted on each dataset's own training split; the common absolute 0.05 / 0.10 with a 0.04 / 0.08 and 0.06 / 0.12 grid. A new regime counts only after 30 min (2 steps). | `pvtr/regimes.py`, `scripts/_common.py` |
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

## Deep forecasters (method)

| Item | Choice | Where |
|---|---|---|
| Input window | 24 h (96 steps) ending at the origin, the same for every model. Per step: GHI, diffuse irradiance (DKASC only), temperature, humidity, clear-sky index, clear-sky envelope, daytime flag, time of day and day of year (sin/cos), missing-power flag, power. Fixed physical scaling (no fitted statistic); missing values become 0. | `pvtr/deep/windows.py` |
| Known future | Clear-sky envelope and time of day at each target time (known at the origin, see leakage rule 5). | `pvtr/deep/windows.py` |
| Targets and rows | The same as the baselines (`power_target`); windows may reach into an earlier split, targets never cross a boundary. | `pvtr/deep/windows.py` |
| Experts | xLSTM (official block stack, pure-PyTorch sLSTM), Mamba (mamba.py, pure PyTorch), TimeXer (Time-Series-Library). Each is used as an encoder of the window; one linear head of the same form maps the encoder output and the known-future vector to the three horizons, so the paper reports e.g. "the TimeXer encoder with the shared head", not the original full models. About 110–130 thousand parameters each. | `pvtr/deep/experts.py`, `pvtr/third_party/` |
| References | PatchTST and DLinear over the power series (channel-independent, as designed), iTransformer over variate tokens (Time-Series-Library). CNN-BiLSTM-Attention: our own reference implementation (CNN-BiLSTM as in Nadour et al. 2026, additive attention over time our choice). TCN-BiLSTM: the network part of Zhang M. et al. 2024 (residual units of their Fig. 3, then BiLSTM; without their decomposition and clustering). Same window, targets, loop and form of head as the experts; fixed default sizes, no hyperparameter search for any deep model. Results are reported for these encoders as adapted here (shared head, no instance normalisation), not as the original benchmarks; power-only models are compared with multivariate ones under the same window, not the same information. | `pvtr/deep/references.py` |
| Training | Loss: mean of the per-horizon MSE (equal weights), missing targets left out. AdamW, learning rate 1e-3, weight decay 1e-4, gradient clipping 1, batch 128 (Mamba in pure PyTorch needs about 2.7 GB at 128 and would come close to the 6 GB GPU at 256), early stopping on the validation loss with patience 8, at most 60 epochs, best validation weights kept. The seed fixes the initial weights and the batch order; on a GPU some kernels are not bit-exact, so a repeated run can differ in the last digits, and the spread over three seeds is reported. | `pvtr/deep/train.py` |
| Runs | `scripts/train_models.py`: every (dataset, model, seed) run not yet finished, several at once, each with history, validation forecasts, test forecasts without labels and a summary with its provenance record in `results/deep/`. A run counts as finished only if its record passes the strict check and its files match their SHA-256; otherwise it is moved to `runs/rejected/` and done again. One trainer per repository (lock file); each GPU takes at most ceil(workers/GPUs) runs at a time and every run gets a fresh process, so GPU memory is given back between runs; that limit and the SHA-256 of the input windows are recorded with each run; a failed run's traceback goes to `runs/failed/`; a time budget ends a session cleanly. Test forecasts are opened through `load_test_forecasts()`, which refuses until the rival chosen on validation is on file with a record that passes the strict check (rule 2.2); a procedural guard against opening them too early by mistake, not access control. Results trained on Kaggle come in through `scripts/import_kaggle_results.py`, which checks every run again on the project computer. | `pvtr/deep/runner.py` |
| TRG-Net (decision 5) | Branches: the three experts at their standalone sizes, each with its own head, trained jointly from random weights. Shared encoder of the risk head and the gate: a one-layer GRU (64 units) over the same window, joined with the known-future vector. Risk head: two logits (1 h, 4 h). Gate per horizon: encoder state (15 min) or encoder state and p(t, h) (1 h, 4 h) → softmax over the branches. Loss: the experts' MSE + lambda × BCE on y(t, h); no gradient stopped; early stopping on the validation forecast loss only. lambda from {0.001, 0.01, 0.1}, chosen on DKASC validation (`scripts/select_lambda.py`); no-BCE control = lambda 0; Oracle = the gate gets the realized y(t, h). Run names `trgnet-l<lambda>`, `trgnet-oracle-l<lambda>`, and `trgnet-<a>+<b>-...` for a two-branch version over one pair of experts, which may be tried after the three-branch runs are scored on validation (`pvtr/deep/trg_rules.py`; only lambdas of the grid, or 0, can be trained); same run files and checks as every run, plus p(t, h), gate weights and branch forecasts in the npz files. Trained with `scripts/train_trgnet.py` (the scheduler of `train_models.py`). | `pvtr/deep/trgnet.py` |
| Watching | One line per epoch in the terminal; TensorBoard charts of the losses, the validation nRMSE overall and in transition windows, and one fixed validation day (`runs/`). The test split is never shown during training. | `pvtr/deep/train.py` |
| Hardware | Kaggle, 2× NVIDIA T4 (Linux), for every run except the six of decision 12 (RTX 4050 Laptop GPU, Windows, `scripts/train_trgnet_extra.py`); versions go into every `.meta.json`. | — |

## Phase 1 results: transition feasibility and the LightGBM baseline (test split, last 20 % of 2019–2020)

Main protocol, DKASC-locked thresholds 0.014 / 0.073 on every dataset.

Feasibility (`results/feasibility_dkasc_locked.csv`):

| Dataset | Horizon | Change rate % | ROC-AUC full / naive | Brier skill % full / naive | MCC full / naive | ECE full / naive |
|---|---|---|---|---|---|---|
| DKASC | 1 h | 28.3 | 0.87 / 0.76 | 36 / 16 | 0.53 / 0.36 | 0.030 / 0.048 |
| DKASC | 4 h | 41.2 | 0.84 / 0.75 | 36 / 18 | 0.50 / 0.38 | 0.040 / 0.085 |
| SG 1 | 1 h | 45.3 | 0.84 / 0.69 | 33 / 11 | 0.50 / 0.33 | 0.036 / 0.057 |
| SG 1 | 4 h | 62.2 | 0.78 / 0.74 | 21 / 11 | 0.32 / 0.12 | 0.034 / 0.105 |
| SG 2 | 1 h | 44.2 | 0.74 / 0.63 | 16 / 5 | 0.36 / 0.21 | 0.058 / 0.039 |
| SG 2 | 4 h | 59.8 | 0.73 / 0.73 | 14 / 13 | 0.28 / 0.37 | 0.070 / 0.088 |
| SG 6 | 1 h | 42.0 | 0.79 / 0.65 | 25 / 5 | 0.43 / 0.19 | 0.032 / 0.052 |
| SG 6 | 4 h | 57.8 | 0.71 / 0.64 | 13 / 6 | 0.32 / 0.18 | 0.050 / 0.023 |

LightGBM baseline, nRMSE % of capacity (`results/baselines_dkasc_locked.csv`):

| Dataset | Subset | 15 min | 1 h | 4 h |
|---|---|---|---|---|
| DKASC | all daytime | 6.94 | 9.76 | 13.90 |
| DKASC | transition window | 7.38 | 11.40 | 15.10 |
| DKASC | no transition | 7.11 | 9.34 | 12.40 |
| SG 1 | transition / no transition | 4.95 / 5.32 | 10.16 / 9.53 | 15.66 / 14.27 |
| SG 2 | transition / no transition | 4.35 / 4.34 | 8.70 / 7.87 | 12.56 / 11.06 |
| SG 6 | transition / no transition | 5.27 / 6.29 | 9.40 / 10.09 | 13.44 / 13.38 |

How much higher the LightGBM error is inside transition windows than outside them depends strongly on the regime
thresholds (nRMSE in transition windows / no-transition windows − 1):

| Thresholds | DKASC 1 h | DKASC 4 h | SG 1 1 h | SG 1 4 h | SG 2 1 h | SG 2 4 h | SG 6 1 h | SG 6 4 h |
|---|---|---|---|---|---|---|---|---|
| DKASC-locked (main) | +22 % | +22 % | +7 % | +10 % | +10 % | +14 % | -7 % | +0 % |
| own-percentile | +22 % | +22 % | +23 % | +15 % | +16 % | 0 % | +23 % | +25 % |
| absolute 0.05 / 0.10 | +60 % | +69 % | +23 % | +14 % | +16 % | +0 % | +25 % | +27 % |

Reading: transitions can be predicted from past data under every threshold setting (ROC-AUC 0.71–0.87 under the main
protocol, never below the naive model). Whether transition windows are clearly harder to forecast is less robust:
for the LightGBM baseline under the main protocol they are about 22 % harder on DKASC and between 7 % easier and 14 %
harder on State Grid; the large DKASC gaps (60–69 %) appear only with the 0.05 / 0.10 thresholds, which were not
chosen independently. This describes one baseline only; deep models may differ. The primary metric and the test of the
main claim are fixed in `docs/kararlar.md` (decisions 2 and 4).

Threshold sensitivity (`results/feasibility_percentile.csv`, `results/feasibility_sensitivity.csv`,
`results/feasibility_absolute.csv`; the counts are printed by `python scripts/summarize_feasibility.py`):

- DKASC-locked, main (8 cells): the full model beats the naive one on ROC-AUC, PR-AUC, Brier skill and log-loss skill in
  all 8, on MCC in 7 and on calibration error in 6. At State Grid station 2, 4 h, it has no real advantage (ROC-AUC
  0.732 vs 0.732, MCC 0.28 vs 0.38).
- Own-percentile thresholds (8 cells): all 8 on ROC-AUC, PR-AUC, Brier skill, log-loss skill, MCC and calibration error.
- Absolute grid 0.04 / 0.08, 0.05 / 0.10, 0.06 / 0.12 (24 cells): all 24 on ROC-AUC, PR-AUC, Brier skill, log-loss skill
  and calibration error; 23 of 24 on MCC (exception: State Grid station 6, 4 h, 0.06 / 0.12, MCC 0.44 vs 0.45).

Accuracy and F1 are reported but not used to judge the classifier: where changes are the majority (State Grid at 4 h),
predicting "change" everywhere already gives a high F1, and plain accuracy moves with the change rate.

### Caveats

- The DKASC capacity is a proxy, so DKASC nRMSE values shift if the nominal capacity differs.
- The 0.05 / 0.10 thresholds were chosen after seeing the State Grid percentiles, so results under them are a sensitivity check, not independent validation. Every threshold setting has now been looked at; the main protocol was fixed by the rule "nothing fitted on State Grid", not by which results looked best.
- State Grid results above use the original files (with humidity). `results/data_checksums.txt` lists the SHA-256 of every input file behind the results.
- The two test periods (August–December 2020) fall in opposite seasons (southern vs northern hemisphere).
- Phase 1 LightGBM baseline: one seed (the LightGBM of the main comparison uses three). No hyperparameter search for any model.
- At 15 min the transition label overlaps the 60-min variability window, so 15-min transition subsets are partly mechanical; the main claim uses 1 h and 4 h only.

## References

- Chen, Y., & Xu, J. (2022). Solar and wind power data from the Chinese State Grid Renewable Energy Generation Forecasting Competition. *Scientific Data*. https://doi.org/10.1038/s41597-022-01696-6
- Hathat, A., et al. (2026). Weather-regime-conditioned evaluation of photovoltaic power forecasts across two independent datasets. *Energies*, 19(22), 5404. https://doi.org/10.3390/en19225404
- Desert Knowledge Australia Solar Centre (DKASC), Alice Springs data. https://dkasolarcentre.com.au/
- Beck, M., et al. (2024). xLSTM: Extended Long Short-Term Memory. *NeurIPS 2024*.
- Gu, A., & Dao, T. (2023). Mamba: Linear-time sequence modeling with selective state spaces. arXiv:2312.00752.
- Wang, Y., et al. (2024). TimeXer: Empowering Transformers for Time Series Forecasting with Exogenous Variables. *NeurIPS 2024*.
- Nadour, M., et al. (2026). Deep hybrid CNN–biLSTM model for accurate solar photovoltaic power forecasting. *Energy Reports*. https://doi.org/10.1016/j.egyr.2026.109119
- Zhang, M., et al. (2024). Ultra-short-term photovoltaic power prediction based on similar day clustering and temporal convolutional network with bidirectional long short-term memory model: A case study using DKASC data. *Applied Energy*, 375, 124085. https://doi.org/10.1016/j.apenergy.2024.124085
- Nie, Y., et al. (2023). A Time Series is Worth 64 Words: Long-term Forecasting with Transformers. *ICLR 2023*.
- Liu, Y., et al. (2024). iTransformer: Inverted Transformers Are Effective for Time Series Forecasting. *ICLR 2024*.
- Zeng, A., et al. (2023). Are Transformers Effective for Time Series Forecasting? *AAAI 2023*.
- Bai, S., Kolter, J. Z., & Koltun, V. (2018). An empirical evaluation of generic convolutional and recurrent networks for sequence modeling. arXiv:1803.01271.
- Source checks (journal, quartile, what was read): `docs/kaynak-denetimi.md`.
