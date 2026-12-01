# Research Proposal — Transition-Risk-Aware Hybrid Solar PV Forecasting

> **Note (29 November 2026, decision 17):** This is the record of the research proposal of 18–25 November and is kept as it was. The paper and the README now present the comparison of all forecasters; TRG-Net is one of them, not the focus of the study. No analysis or result changed.

> Snapshot of the claude.ai doc (https://claude.ai/artifact/LDagzZdFzMwvZpRSsf2jSQ), revision 75, 25 November 2026, after GPT review 11 (last round for the proposal); compute plan updated with the GPU pilot. The doc is the working copy. The four-week timeline chart in the doc is not included here.

2026-11-18 · Görkem Utku Kaymaz · Supervisor: Dr. Alireza Souri, Haliç University

## Summary

We propose TRG-Net, a hybrid PV power forecaster that predicts, from past measurements only, how likely a weather-regime transition is within the forecast horizon, and uses that risk to weight three recent deep forecasters. DKASC Alice Springs is the main dataset. Three State Grid stations (Chen & Xu, 2022) are used only to check that the results repeat in a second climate; nothing is chosen there.

Forecasts are made at 15-minute resolution for 15 min, 1 h and 4 h ahead, without numerical weather prediction (NWP). The main claim is about the combination itself and is tested on DKASC at both 1 h and 4 h: inside transition windows TRG-Net has lower nRMSE than the strongest of its own components and their simple combinations (each expert alone, the three pairwise averages, the static ensemble, B1a, B1b and B2; one-sided test, α = 0.05, on a bootstrap over test days and paired seeds), and over all daytime steps the upper one-sided 95% bound of the nRMSE ratio TRG-Net / that comparator stays below 1.02. How TRG-Net stands against every other model, the main claim until 25 November 2026, is reported alongside. State Grid results are reported as they come. The original rules were recorded on 21 November 2026, before any deep model was trained; the main claim was changed on 25 November 2026, after the standalone models' validation scores were seen and before any test score was computed (decision 4, [docs/kararlar.md](https://github.com/GorkemUtku02/pv-transition-risk/blob/main/docs/kararlar.md) in the repository).

## Background and problem

PV forecast error is concentrated in changing weather, not on clear days. Zhang M. et al. (2024) report a MAPE of 3.219% on sunny test days against 10.589% on intermittent days. Hathat et al. (2026) find higher errors during regime transitions in 43 of 50 model–condition cells on DKASC and SOLETE.

Model rankings also shift between sites. Sarmas et al. (2023) find that different base models perform best at different PV plants. Hathat et al. (2026) report a cross-dataset result that reverses the in-domain pattern and leave it unexplained.

Two questions therefore stay open. Which recent hybrid should be used when the weather is about to change, and does that choice hold on another dataset?

## Related work and research gap

Six recent studies come closest. None of them puts a learned probability of a future transition inside the deployed forecaster and then tests it in a second climate with settings locked on the first. Gating and mixture-of-experts models are spreading in PV forecasting, for example [Chen (2026)](https://doi.org/10.1038/s41598-026-53170-7) on DKASC and [Ding et al. (2026)](https://doi.org/10.1109/tia.2026.3723390). The closest learned gate is a secondary comparator in Iqbal et al. (2026): a logistic regression fitted separately on realized future-ramp labels that switches hard to one specialist. In the studies found by our FastTrack (OpenAlex) searches of the 2025–2026 PV forecasting literature on 21 November 2026, none trains a soft gate jointly with the experts using a future regime-change label as an auxiliary target. We read the full texts of Iqbal et al. (2026) and Wang W. et al. (2026) on 22 November 2026. The full text of Ding et al. (2026) is paywalled and was read at abstract level only: the abstract describes a gate that fuses prior information with posterior error calibration and uses top-K routing, and mentions no future-transition target. All of this is a statement about our search, not about the whole literature. Search terms, dates and the reading level of each paper are in the [model selection doc](https://claude.ai/artifact/41Yc6HTYGq6ACS3PhWNAmf) (`docs/model-secimi.md`).

| Study | Data | Resolution · horizon | How weather regime is used | Anticipates a transition? | Evaluated in transition windows? | Second-dataset test |
| --- | --- | --- | --- | --- | --- | --- |
| [Iqbal et al., 2026](https://doi.org/10.32604/cmes.2026.087379) | DKASC Alice Springs 2022–2024 (2024 = test); Alice Springs System 60 and Yulara | 5 min · 5, 15, 30 and 60 min, one system per horizon | Hard causal gate: when the 15-min power ramp ending at the forecast origin exceeds a training quantile and the target is in daylight, one specialist per horizon replaces clear-sky-index persistence | Partly: the deployed gate reacts to the latest ramp; a secondary logistic gate, fitted on realized future-ramp labels, switches hard to one specialist (diagnostic, not deployed) | Yes, on realized horizon ramps (90th percentile of training ramps) | Two more DKASC systems, all in Australia; the authors say climatic transferability is not established |
| [Hathat et al., 2026](https://doi.org/10.3390/en19225404) | DKASC + SOLETE (Denmark) | 5–180 min | Evaluation only: regimes, ramps and transitions from training-period thresholds, applied to frozen forecasts | Not a method | Yes, the main result | Yes; a transfer reversal is left unexplained |
| [Sarmas et al., 2023](https://doi.org/10.1016/j.renene.2023.118997) | 3 rooftop systems, Lisbon | Hourly · 1 h | k-means profile with 3 irradiance-level clusters from the last 6 h, fed with 4 LSTM forecasts to an SVR meta-learner | No | Not reported | No |
| [Wang W. et al., 2026 (ADrift)](https://doi.org/10.1016/j.aei.2026.104781) | DKASC Alice Springs system 8 (2019–2020), Uluru, PVOD (northern China, with NWP inputs) | 5 min, 1 h and 15 min · one day ahead | Learned weather prototypes route each input patch to top-k experts, trained on forecast loss only; an online adapter is updated with delayed labels | No; the authors name the lack of anticipatory signals for approaching transitions as a limitation | Clear- and cloudy-day subsets and one transition case study | Three sites in two climates, but hyperparameters tuned on each; no locked-settings transfer |
| [Abdellatif et al., 2026 (TA-GMM-HMM)](https://doi.org/10.1007/s00477-026-03216-z) | 3 rooftop systems, Lisbon | Hourly · 1 h | Soft regime memberships at forecast time, with sticky HMM transitions to reduce flicker | No | No | No |
| [Dai et al., 2025](https://doi.org/10.1016/j.enconman.2025.119501) | One plant, China | 15 min · short-term | Weather-type credibility predicted from previous days' NWP; multi-model dynamic combination | Yes, at day level and with NWP | Not checked yet | Not checked yet |

Four pieces are missing:

1. Only one study predicts a future event from measured history alone, and not in its deployed model: Iqbal et al.'s secondary logistic gate is fitted separately on realized future-ramp labels and switches hard to one specialist; the authors leave calibrated, probabilistic routing to future work. ADrift routes by weather prototypes learned from the input window and names the lack of anticipatory signals as a limitation; Dai et al. need NWP and work at day level. No study we found trains a soft gate jointly with the experts on a future regime-change label.
2. Regime-aware combinations are tested hourly (Sarmas, TA-GMM-HMM), which hides sub-hourly ramps.
3. Only Hathat et al. evaluate inside transition windows, and only for established models.
4. No regime- or ramp-aware method is transferred to another climate with its settings locked on the first. ADrift covers two climates but tunes hyperparameters on each dataset; Iqbal et al. stay in Australia and state that this does not establish climatic transferability.

**Research gap.** In the literature we searched, an NWP-free, intraday transition-risk signal that steers the combination of recent forecasters has not been built, evaluated in transition windows, or checked on a second dataset.

## Research questions

1. **RQ1 — Which forecaster?** Among recent architectures (xLSTM, Mamba, TimeXer) and established references (CNN-BiLSTM-Attention, TCN-BiLSTM, LightGBM, DLinear, Chronos-2 zero-shot), which gives the lowest error on DKASC at 15 min, 1 h and 4 h: overall, per weather regime and inside transition windows? Does the ranking change by regime?
2. **RQ2 — Does anticipating transitions help?** Does TRG-Net, whose gate is trained with an auxiliary loss on the future regime-change label, reduce error inside transition windows compared with the experts it combines, alone and in simple combinations (pairwise and static averages, gated and stacking combinations), without losing overall accuracy? Where does it then stand against every other model?
3. **RQ3 — Does it repeat?** Do the RQ1 ranking and the RQ2 result hold on State Grid stations 1, 2 and 6 when the method is retrained there with settings locked on DKASC? How much is kept when models trained on DKASC are applied without retraining?

## Proposed method

TRG-Net (Transition-Risk-Gated Network) has four parts, trained together, and every input is available at forecast time. The future transition label y(t, h) is used only as the training target of the risk head; the gate sees only the predicted probability p̂(t, h), never y. A two-stage version (C) is the fallback if joint training is unstable: a separate LightGBM risk classifier feeds a stacking meta-learner.

1. **Regime and transition labels.** Variability is the standard deviation of the clear-sky index over a trailing 60 min (4 values). Clear-sky power is a causal empirical envelope: per time-of-day slot, the 95th percentile of power over the previous 30 days. The regime thresholds are the 50th and 75th percentiles of daytime variability in the DKASC training split (0.014 and 0.073), applied unchanged to every dataset. A new regime counts only after it persists for 30 min. y(t, h) = 1 if the regime at t+h differs from the regime at t. Per-dataset percentiles and the absolute 0.05 / 0.10 are sensitivity checks only.
2. **Shared encoder.** A one-layer GRU (64 units) that reads a 24-hour input window (96 steps, the same for every model) of past power, GHI, diffuse irradiance, temperature, humidity, clear-sky index and time encodings, plus the clear-sky envelope at the three target times (known in advance). The risk head and the gate share it; the branches read the window themselves (decision 5).
3. **Transition-risk head.** Two sigmoid outputs, p̂(t, 1 h) and p̂(t, 4 h): the predicted probability of a regime change within each horizon, trained with binary cross-entropy against y(t, h). No risk is predicted at 15 min, where the label overlaps the inputs.
4. **Expert branches and gate.** xLSTM, Mamba and TimeXer branches each output one forecast per horizon (15 min, 1 h, 4 h; direct multi-horizon). For each horizon a gate outputs softmax weights over the three branches from the encoder state and, at 1 h and 4 h, from p̂(t, h); at 15 min it uses the encoder state only. The forecast is the weighted sum. Loss = mean MSE over the three horizons (equal weights) + λ · mean BCE over the two risk outputs, with λ chosen on DKASC validation from 0.001, 0.01 and 0.1 (decision 5). Branch usage and gate entropy are tracked to detect a gate that collapses onto one branch. No gradient is stopped: the forecast loss also reaches the risk head through the gate, so p̂ is shaped by both losses. Its classifier metrics (ROC-AUC, PR-AUC, Brier skill, ECE) are reported to show how closely it still tracks y.

Leakage rules:

- Scalers, regime thresholds, the DKASC capacity proxy and every model are fit on training data; early stopping, λ, the comparator and the strongest rival are chosen on validation data; the test period is used once.
- The future label y(t, h) enters only the training loss of the risk head. It is never a model input, and the gate never sees it.
- The clear-sky envelope of a day uses previous days only, and every rolling window looks back. Future measurements appear only as targets, never as inputs.
- Targets that would cross a train, validation or test boundary are dropped. Automated leakage tests in the repository run on every change.

## Data

All development happens on DKASC; State Grid is touched only to check that the results repeat.

|  | DKASC Alice Springs (main) | State Grid (validation) |
| --- | --- | --- |
| Role | Model development and every decision | Replication and transfer; nothing is chosen here |
| Location | Alice Springs, Australia; hot desert, Southern Hemisphere | China; Northern Hemisphere ([Chen & Xu, 2022](https://doi.org/10.1038/s41597-022-01696-6)) |
| Native resolution | 5 min | 15 min |
| Used resolution | 15 min (mean of at least 2 of 3 readings) | 15 min |
| Period | 2019–2020 | 2019–2020 |
| Variables | Active power and site weather data (irradiance, temperature, humidity) | Power, measured irradiance and weather variables (original files) |
| System | Array 78_DKA_M11_3_Phase; nominal capacity not in the data, so the 99.9th percentile of training power is used | Stations 1, 2 and 6 (50, 130 and 35 MW); station 3 excluded after the pilot |

Preparation, identical on both datasets:

- Daytime: clear-sky power above 2% of capacity and irradiance present. Night steps are not scored.
- Power is divided by capacity, so errors are comparable across sites. Values above 1.3 × capacity are treated as missing.
- Missing values are not interpolated. Rows whose target or inputs are missing are not scored, and the common scoring rows are defined from the data alone.
- Split: chronological 70% train, 10% validation, 20% test per dataset. Targets that cross a split boundary are dropped.
- Season: the hemispheres are reversed and the two test periods (August–December 2020) fall in opposite seasons, so results are also reported per season.

## Experimental design

Two experiments, one ablation and one pass/fail criterion.

**Experiment 1 — in-domain.** Everything is developed and decided on DKASC. The method is then retrained on each State Grid station's training split with the settings locked on DKASC.

**Experiment 2 — cross-dataset.** Models trained on DKASC are applied to the State Grid test period without retraining, on capacity-normalised power. The reverse direction is run if time allows.

**Ablation.** Every version uses the same inputs. The table also says how the experts are trained in each version.

| Version | Combination | Experts | What it isolates |
| --- | --- | --- | --- |
| A | Best single model; static ensemble (validation-weighted average of the three branches); equal-weight average of each pair of branches (added 25 Nov 2026) | Trained separately, then frozen | Value of combining at all |
| B1a | Iqbal's deployed rule with our experts: smart persistence by default; when the 15-min ramp ending at the forecast origin is at least max(80th percentile of training ramps, 0.02 of capacity) and the target is in daylight, the expert with the lowest validation error on gate-on samples takes over, if it beats smart persistence there | Trained separately, then frozen | Reacting to the latest observed ramp |
| B1b | Iqbal's logistic gate: past power ramps (1 and 3 steps), clear-sky index, diffuse fraction, 6-step rolling standard deviations of power and GHI, target-time solar elevation and clear-sky irradiance; fitted on the realized ramp label (C-ramp row); threshold by validation F1; same hard switch as B1a | Trained separately, then frozen | Learned, hard routing to one specialist |
| B2 | Sarmas-style stacking: expert forecasts + lagged features + current regime | Trained separately, then frozen | Value of knowing the current regime |
| C | Two-stage: B2 + LightGBM transition probability p̂(t, h) | Trained separately, then frozen | Anticipation without joint training (fallback) |
| C-ramp | B2 + LightGBM probability of Iqbal's realized ramp label: \|P(t+h) − P(t)\| ≥ max(90th percentile of training daytime ramps, 0.05 of capacity), target in daylight with P > 0.02 of capacity | Trained separately, then frozen | Anticipating a ramp instead of a regime change |
| No-BCE control | TRG-Net architecture and training with λ = 0. The risk head stays and, as in TRG-Net, the forecast loss reaches it through the gate; only the BCE term on y is missing | Trained jointly with the gate | Whether supervising the risk head with the future label matters |
| TRG-Net | Shared encoder + risk head + gate, λ > 0 | Trained jointly with the gate | Our claim |
| Oracle | TRG-Net whose gate receives the realized label y(t, h) instead of p̂(t, h) | Trained jointly with the gate | Upper bound; not deployable |

The comparison that isolates the contribution is TRG-Net against the no-BCE control: same architecture, same joint training and the same gradient paths; the only difference is the BCE term on the future label. The control is not an unsupervised gate, because its risk head still learns from the forecast loss. It therefore tests label supervision, not the risk pathway itself. Versions A to C-ramp compare against frozen experts. The full text of Iqbal et al. gives their ramp label and gate rules, so C-ramp, which depended on that, is now included. B1a, B1b and C-ramp keep Iqbal's definitions in steps, not minutes: at our 15-min resolution their windows are three times longer than in the 5-min original, and they are applied at our horizons (15 min, 1 h, 4 h) instead of 5–60 min.

**Standalone models and baselines.** Persistence, smart persistence, LightGBM, DLinear, PatchTST, iTransformer, CNN-BiLSTM-Attention, TCN-BiLSTM, xLSTM, Mamba, TimeXer and Chronos-2 zero-shot. Every deep model uses the same input window, targets, training loop and form of output head, with fixed default sizes and no hyperparameter search; PatchTST and iTransformer were added on 22 November 2026, before any deep result. The literature and code source behind each choice are in the model selection doc.

**Horizons.** 15 min, 1 h and 4 h.

**Metrics.** Daytime steps only. Power forecasts: nRMSE, nMAE and nMBE (% of capacity), MSE, R² and skill against smart persistence, on all daytime steps, per regime and inside transition windows. Transition risk: ROC-AUC, PR-AUC, Brier and log-loss skill and calibration error, plus MCC, F1, precision and recall at a threshold chosen on validation.

**Statistics.** Three seeds per deep model. The main inference is a day-block bootstrap that also resamples seeds, paired across models; Diebold–Mariano with the Harvey–Leybourne–Newbold correction is a secondary check. Spearman rank correlation compares the DKASC and State Grid model rankings.

**Primary metric and pass criterion** (fixed 21 November 2026, before any deep-model result; the comparator changed on 25 November 2026, decision 4). The primary metric is nRMSE inside transition windows at 1 h and 4 h on the DKASC test split. The comparator is chosen per horizon on DKASC validation, with the same rule, from TRG-Net's components and their simple combinations: xLSTM, Mamba and TimeXer alone, the three pairwise averages, the static ensemble, B1a, B1b and B2. C, C-ramp, the no-BCE control and the Oracle are ablations, not comparators. TRG-Net passes only if both conditions hold at both horizons: (1) its transition-window nRMSE is lower than the comparator's, one-sided test at α = 0.05 on a bootstrap that resamples test days and draws one seed index per replicate for all models; (2) over all daytime steps, the upper one-sided 95% bound of the nRMSE ratio TRG-Net / comparator is below 1.02. The comparison with the strongest rival among all models (every standalone model added to the pool above), the main claim until 25 November, uses the same method and is reported alongside without a pass or fail reading; so is TRG-Net against each component separately (Holm-adjusted). State Grid is reported as it comes and is not part of the criterion. Full rules: docs/kararlar.md.

## Expected contributions and fallback

If the pass criterion holds, the paper contributes:

1. An NWP-free transition-risk estimator at 15-min resolution, evaluated as a classifier (ROC-AUC, PR-AUC, Brier skill, calibration).
2. TRG-Net: a gate over recent forecasters trained with an auxiliary loss on the future regime-change label, tested against its own experts, alone and in pairwise, static, gated and stacking combinations with identical inputs, and against the same network trained without the BCE term.
3. An evaluation of recent forecasters (xLSTM, Mamba, TimeXer) inside transition windows on DKASC; our searches up to 21 November 2026 found no such study.
4. A replication and transfer test in a second climate, with every threshold and setting locked on DKASC.

**Plan B.** If TRG-Net fails the pass criterion, we report that as a finding: combining the experts with a learned transition-risk signal does not lower the error of the experts it combines beyond what simple combinations already do. The paper then becomes a benchmark of recent forecasters inside transition windows, with a replication in a second climate. It extends Hathat et al. (2026) with newer models and locked thresholds, and the best-performing model remains new to DKASC.

## Timeline

Four weeks to a first full draft, with one go/no-go point at the end of week 3. (Chart in the doc.)

Week 1 starts once the DKASC 2019–2020 extract is ready. The draft date of 15 December is our target and still needs to be confirmed with the supervisor.

## Risks and mitigations

The largest risk is the size of the effect. For the LightGBM baseline, transition windows are about 22% harder than other windows on DKASC and barely harder on State Grid, so the room for a transition-aware gate may be small.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Transition windows only modestly harder (LightGBM: +22% on DKASC, −7% to +14% on State Grid) | Little room for gain; no gain on State Grid | Claim tested on DKASC only; State Grid reported as it comes; Plan B |
| TRG-Net fails the pass criterion | Main claim fails | Plan B (previous section) |
| Gate collapses onto one branch | No real combination | Report branch usage and gate entropy; no-BCE control; a load-balancing term only as a separate ablation (decision 5) |
| Training load: 12 runs per GPU model (3 seeds × 4 datasets; one run covers all three horizons). Pilot on the project laptop's RTX 4050 (22 Nov 2026): 72.6 / 50.2 / 2.5 s per epoch for xLSTM / Mamba / TimeXer | Linear estimate from three pilot epochs: about 12.5 GPU hours for the experts at 30 epochs (25 at the 60-epoch cap), about as much again for TRG-Net, plus ablation runs. The laptop cannot run at night, so long runs move to Kaggle (free, about 30 GPU hours a week, two T4 GPUs, several runs at once) | State Grid drops to one seed first; then the no-BCE control and the Oracle run on DKASC only |
| State Grid data quality | Biased validation | Stations 1, 2 and 6; station 3 excluded |
| Different capacity and climate | Errors not comparable | Capacity-normalised power, nRMSE, skill scores, per-season results |
| Leakage through thresholds or scalers | Inflated results | Fit on training data only; automated leakage tests; GPT review of every work package |
| DKASC nominal capacity unknown | DKASC nRMSE scale uncertain | Training-data proxy; comparisons between models are unaffected |

## References

1. Abdellatif, A., Mubarak, H., Ramiah, H., et al. (2026). A physics-informed TA-GMM-HMM framework for probabilistic weather regime clustering and photovoltaic power prediction. *Stochastic Environmental Research and Risk Assessment*. [doi:10.1007/s00477-026-03216-z](https://doi.org/10.1007/s00477-026-03216-z)
2. Chen, F. (2026). A decompose-reshape-ensemble deep learning framework for multi-scale short-term photovoltaic power forecasting. *Scientific Reports*. [doi:10.1038/s41598-026-53170-7](https://doi.org/10.1038/s41598-026-53170-7)
3. Chen, Y., & Xu, J. (2022). Solar and wind power data from the Chinese State Grid Renewable Energy Generation Forecasting Competition. *Scientific Data*. [doi:10.1038/s41597-022-01696-6](https://doi.org/10.1038/s41597-022-01696-6)
4. Dai, H., Zhen, Z., Wang, F., Lin, Y., Xu, F., & Duić, N. (2025). A short-term PV power forecasting method based on weather type credibility prediction and multi-model dynamic combination. *Energy Conversion and Management*, 326, 119501. [doi:10.1016/j.enconman.2025.119501](https://doi.org/10.1016/j.enconman.2025.119501)
5. Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13(3), 253–263. [doi:10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599)
6. Ding, Z., Duan, X., Zhao, Z., et al. (2026). Large-scale distributed photovoltaic power forecasting with incomplete data based on mixture of experts ensemble. *IEEE Transactions on Industry Applications*. [doi:10.1109/tia.2026.3723390](https://doi.org/10.1109/tia.2026.3723390)
7. Hathat, A., Abdelkader, S., Rabehi, A., et al. (2026). Weather-regime-conditioned evaluation of photovoltaic power forecasts across two independent datasets. *Energies*, 19(22), 5404. [doi:10.3390/en19225404](https://doi.org/10.3390/en19225404)
8. Iqbal, A., Mahmood, D., Nawaz, F., et al. (2026). Physics-anchored ramp-aware multi-horizon learning for reliable photovoltaic power forecasting. *Computer Modeling in Engineering & Sciences*. [doi:10.32604/cmes.2026.087379](https://doi.org/10.32604/cmes.2026.087379)
9. Sarmas, E., Spiliotis, E., Stamatopoulos, E., Marinakis, V., & Doukas, H. (2023). Short-term photovoltaic power forecasting using meta-learning and numerical weather prediction independent Long Short-Term Memory models. *Renewable Energy*, 216, 118997. [doi:10.1016/j.renene.2023.118997](https://doi.org/10.1016/j.renene.2023.118997)
10. Wang, W., Lu, H., Ubaid, A., et al. (2026). Adapting to drift: Weather-pattern experts for short-term photovoltaic power forecasting. *Advanced Engineering Informatics*, 104781. [doi:10.1016/j.aei.2026.104781](https://doi.org/10.1016/j.aei.2026.104781)
11. Zhang, M., Han, Y., Wang, C., Yang, P., Wang, C., & Zalhaf, A. S. (2024). Ultra-short-term photovoltaic power prediction based on similar day clustering and temporal convolutional network with bidirectional long short-term memory model: A case study using DKASC data. *Applied Energy*, 375, 124085. [doi:10.1016/j.apenergy.2024.124085](https://doi.org/10.1016/j.apenergy.2024.124085)

**Data availability.** DKASC Alice Springs data: [dkasolarcentre.com.au](https://dkasolarcentre.com.au/). State Grid data: Chen & Xu (2022).

**Citation rule** (decision 3 in docs/kararlar.md). The Q1–Q2 journal rule applies to related work and to claims drawn from the literature, judged by the best SCImago 2025 category. The original paper of each architecture used is cited wherever it appeared: xLSTM and TimeXer at NeurIPS 2024, Mamba on arXiv (2023; no peer-reviewed venue confirmed). Each is paired with a Q1–Q2 journal paper that uses it for PV where one exists; these are added to the list above when the methods section is written.

**Reference check** (SCImago 2025, best category):

| # | Type | Journal · quartile (category) |
| --- | --- | --- |
| 1 | Journal article | Stochastic Environmental Research and Risk Assessment · Q1 (Safety, Risk, Reliability and Quality) |
| 2 | Journal article | Scientific Reports · Q1 (Multidisciplinary) |
| 3 | Journal data paper | Scientific Data · Q1 (Computer Science Applications) |
| 4 | Journal article | Energy Conversion and Management · Q1 (Renewable Energy, Sustainability and the Environment) |
| 5 | Journal article | Journal of Business & Economic Statistics · Q1 (Statistics and Probability) |
| 6 | Journal article | IEEE Transactions on Industry Applications · Q1 (Electrical and Electronic Engineering) |
| 7 | Journal article | Energies · Q1 (Control and Optimization); Q2 in the energy categories |
| 8 | Journal article | Computer Modeling in Engineering & Sciences · Q2 (Computer Science Applications) |
| 9 | Journal article | Renewable Energy · Q1 (Renewable Energy, Sustainability and the Environment) |
| 10 | Journal article | Advanced Engineering Informatics · Q1 (Artificial Intelligence) |
| 11 | Journal article | Applied Energy · Q1 (Energy, miscellaneous) |
