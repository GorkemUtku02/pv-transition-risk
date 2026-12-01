# Paper trace

Every number, table and figure in the paper must come from a file in `results/` that a script in `scripts/` wrote.
Each such file has a provenance record next to it (`<file>.meta.json`, written by `pvtr/provenance.py`) with the code
hash, the git commit, the SHA-256 of the input data and the software versions. This page maps paper items to those
files. A number that is not on this page does not go into the paper.

Rules:

1. Numbers are copied from the result file, never retyped from the console or from an older draft.
2. A result file is never edited by hand. `python scripts/check_provenance.py` reports any file whose SHA-256 no longer
   matches its record.
3. A number enters the paper only if `python scripts/check_provenance.py --strict` passes for its result file at the
   commit used for the paper: same result file, same code, and the input data present with the recorded SHA-256.
   If the code changed after a result was written, the result is re-run first.
4. Test-split numbers of the deep models and TRG-Net are produced once, after every setting is fixed on validation
   (`docs/kararlar.md`).
5. Test reports (`results/tests/*.xml`) carry no paper number. Once the code changes after a report was recorded,
   the check shows it as a note ("record the tests again") rather than a failure; the cloud report is recorded again
   with every package and the Kaggle GPU report with every Kaggle session. Kaggle session records
   (`results/kaggle/session-*.json`) carry no paper number either and are treated the same way (25 Nov 2026); the
   runs of a session have records of their own, checked in full.

## Current results (phase 1)

Re-run on 22 November 2026: all seven files below came out byte-identical to the committed ones, from the code and
the data files listed in `docs/data-sources.md`.

| Paper item (planned) | Result file | Command |
| --- | --- | --- |
| Transition feasibility, main protocol (ROC-AUC, PR-AUC, Brier skill, MCC, ECE) | `results/feasibility_dkasc_locked.csv` | `python scripts/run_feasibility.py` |
| LightGBM and persistence baselines, main protocol (nRMSE by subset and horizon) | `results/baselines_dkasc_locked.csv` | `python scripts/run_baselines.py` |
| Sensitivity: thresholds fitted on each dataset | `results/feasibility_percentile.csv`, `results/baselines_percentile.csv` | `--thresholds percentile` |
| Sensitivity: absolute 0.05 / 0.10 | `results/feasibility_absolute.csv`, `results/baselines.csv` | `--thresholds absolute` |
| Sensitivity: absolute grid 0.04 / 0.08 to 0.06 / 0.12 | `results/feasibility_sensitivity.csv` | `--thresholds sensitivity` |
| Win counts in the sensitivity paragraph | printed from the feasibility files | `python scripts/summarize_feasibility.py` |

## Planned (not produced yet)

| Paper item | Will come from |
| --- | --- |
| Training time and GPU memory per model (compute section) | `epoch seconds` (median, 10th and 90th percentile), `peak GPU GB` and `runs sharing the GPU` in each `results/deep/.../summary.json`, because epoch times depend on how many runs share a GPU. Not from the pilot: |
| Pilot run time and memory per model (planning only) | `results/pilot_timing.csv` from `python scripts/pilot_timing.py` (RTX 4050, 22 Nov 2026; 3 epochs of one run, so its hour figures are linear estimates only; the paper will report times measured in the full runs). Its record fails `--strict` on purpose: the code changed after it was measured, so it is a planning number and never a paper number |
| RQ1 on validation, and the numbers the comparator of the main claim (decision 4: strongest of TRG-Net's components and their simple combinations, `pvtr.scoring.COMPONENT_POOL`) and the strongest rival of all models (rule 2.2, `RIVAL_POOL`) are chosen from | `results/validation_scores.csv` from `python scripts/score_validation.py`: every model on the common rows of `pvtr/scoring.py` (rule 2.1), seed-mean forecast and seed by seed; the rival is chosen by `pvtr.scoring.select_rival` once B1a, B1b, B2, the static ensemble and Chronos-2 are scored too |
| RQ1 ranking of the standalone models, overall, per regime and in transition windows | `results/deep/<dataset>/<model>/seed<k>/` from `scripts/train_models.py` (validation forecasts with labels; test forecasts without labels, opened only through `load_test_forecasts()` once `results/selection/rival.json` is on file with a record that passes the strict check), scored by the phase 2 scoring script, which rebuilds the labels from the raw data and checks the windows against each run's `data sha256`. Only runs that pass `run_status` (strict record check and file SHA-256s) and sessions whose `results/kaggle/session-*.json` lists no failed step |
| Frozen-expert combinations (static ensemble, B1a, B1b, B2, C, C-ramp; decision 7): validation scores and what each learned | `results/validation_scores_combiners.csv` and `results/combiners/<dataset>.json` from `python scripts/score_combiners.py` (out-of-fold on validation) |
| Chronos-2 zero-shot (decision 8): validation scores | `results/validation_scores_chronos.csv` from `python scripts/score_chronos.py`; forecasts in `results/deep/<dataset>/chronos2/seed0/` from `scripts/run_chronos.py` (Kaggle) |
| Which TRG-Net version is TRG-Net (decision 6) | `results/selection/version.json` from `python scripts/select_version.py` (DKASC validation) |
| Comparator of the main claim and strongest rival, per horizon (decision 4, rule 2.2) | `results/selection/rival.json` from `python scripts/select_rivals.py` (a choice on DKASC validation only; the test split is scored afterwards by a separate scoring step, which reads this file) |
| TRG-Net's lambda (decision 5) and the lambda sensitivity | `results/selection/lambda.json` from `python scripts/select_lambda.py` (DKASC validation, runs `results/deep/dkasc/trgnet-l<lambda>/`, trained with `scripts/train_trgnet.py`) |
| Gate diagnostics (branch usage, gate entropy, collapse) and the risk head's classifier scores | TRG-Net, no-BCE and Oracle runs in `results/deep/` (validation and test npz files hold p(t, h), gate weights and branch forecasts); the paper's numbers from the scoring step, not from the summaries |
| DKASC test: every model's scores; the main claim (superiority, guard, intersection-union), its sensitivity, Diebold-Mariano, TRG-Net against each component (Holm), against the no-BCE control and the strongest rival, the risk head's classifier scores | `results/test_scores.csv` and `results/test_inference.json` from `python scripts/score_test_split.py` (once, after `results/selection/rival.json`; decisions 4, 6, 9) |
| Transfer (decision 10): DHI-free DKASC models on DKASC and on State Grid 1, 2, 6; DHI's contribution on DKASC | runs in `results/deep/dkasc-nodhi/` and `results/deep/<station>-transfer/` from `scripts/run_transfer.py` (Kaggle); scored once by `python scripts/score_transfer.py` into `results/transfer_scores.csv` and `results/transfer_inference.json` (rehearsed first on the validation splits with `--rehearse`). The link between each applied run and its source run's weights: `results/data_checks/transfer_weights.json` from `python scripts/check_transfer_weights.py`. Nothing in the transfer is chosen on a test split: the models, lambda, the version and the comparator are the DKASC validation choices on file, and nothing is fitted on the targets |
| Exploratory comparisons after the test split was opened (decision 11): best hybrid and best single model (both chosen on validation), smart persistence, Chronos-2, LightGBM, Oracle vs TRG-Net | `results/exploratory_test.json` from `python scripts/exploratory_comparisons.py`; always labelled exploratory |
| Exploratory (decision 11, addendum): each two-model hybrid (three averages, three two-branch TRG-Nets) against each of its two components, 1 h and 4 h, Holm over 24 (Table T8, `tab:pairwise`) | `results/exploratory_pairwise.json` from `python scripts/pairwise_hybrids.py`; always labelled exploratory |
| Exploratory (decision 12): TRG-Net with lambda 0.3 and 1.0 (trained after the test split was scored) against the comparator of the main claim, Holm over 4; the other lambdas descriptive (Table T9, `tab:lambda`) | `results/exploratory_lambda.json` from `python scripts/lambda_extension.py`; runs from `python scripts/train_trgnet_extra.py`; always labelled exploratory |
| Exploratory (decision 14): the model confidence set of every forecaster (Oracle excluded), 1 h and 4 h, alpha 0.10, days and 3-day blocks (Table T10; MCS p-values and bold entries in `tab:dkasc-scores`; Fig. F1) | `results/exploratory_mcs.json` from `python scripts/model_confidence_set.py` (`pvtr/mcs.py`); always labelled exploratory |
| Exploratory (decision 16): every forecaster ranked by nRMSE and by nMAE, Spearman rank correlation (Supplementary Table S8 `tab:metric`, Fig. S3, macros `Metric*`) | `results/exploratory_metric.json` from `python scripts/metric_robustness.py` (reads `results/test_scores.csv` only) |
| Exploratory (decision 16): error correlation of the three experts, share of rows with errors of the same sign, hindsight best expert (Table `tab:diversity`, macros `Div*`) | `results/exploratory_diversity.json` from `python scripts/expert_diversity.py` |
| Data and regime figure on three training days (Fig. `fig:regimes`; decision 16) | `results/paper/figures/F0_regimes_example.*` from `python scripts/make_data_figure.py` (training split only) |
| Study design and TRG-Net diagrams (Fig. `fig:workflow` in the paper; Supplementary Fig. S1 `fig:s-trgnet`) | `paper/figures_src/fig_workflow.tex`, `fig_trgnet.tex` (TikZ, no data; compiled to the PDF beside each) |
| Phase-1 feasibility ROC-AUC quoted in Section 2 (macros `Feas*`) | `results/feasibility_dkasc_locked.csv` |
| Paper tables and figures | `results/paper/tables/*.csv`, `results/paper/tables.md` from `python scripts/make_paper_tables.py`; `results/paper/figures/*` from `python scripts/make_paper_figures.py` (read the result files only) |
| Paper (LaTeX, Overleaf): every number in the text and every results table | `paper/` (main.tex, sections, references.bib); `paper/generated/*.tex` (tables and `numbers.tex` macros) from `python scripts/make_latex.py`, which reads `results/paper/tables/*.csv`, the result JSON files and the selection files; figures are `results/paper/figures/*.pdf` |
| State Grid irradiance input (decision 10): which column is used and why; the column definitions of the data descriptor | `results/data_checks/sg_irradiance.json` from `python scripts/check_sg_irradiance.py`; the column used by every applied run is in its `summary.json` ("irradiance input", checked by `pvtr.transfer.irradiance_source`) |
| Primary metric and pass criterion (transition-window nRMSE at 1 h and 4 h, bootstrap) | scoring script following `docs/kararlar.md` |
| Ablation table (A to Oracle) | phase 2 |
| State Grid replication and transfer | phase 2 |

Presentation (decision 17, 29 November 2026): the planned test of TRG-Net is reported in Section 5.2 of the paper (macros `Main*`, `NoBce*`, `Risk*`, `ExOracle*`) with its table and figure in the supplement (Table S2 `tab:planned`, Table S3 `tab:components`, Fig. S2 `fig:s-differences`); the sources above are unchanged.
