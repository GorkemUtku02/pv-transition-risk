# Model Selection — Recent Models and Hybrids for PV Forecasting

> **Note (29 November 2026, decision 17):** This is the record of the model-selection document of 22 November and is kept as it was. The paper and the README now present TRG-Net as one of the compared forecasters, not as the proposed model; the selection itself did not change.

> Snapshot of the claude.ai doc (https://claude.ai/artifact/41Yc6HTYGq6ACS3PhWNAmf), revision 38, 22 November 2026, after GPT reviews 4–7, with the proposal changes from reviews 10–11 (no-BCE control, Iqbal full text). The doc is the working copy.

2026-11-21 · @Görkem Utku Kaymaz

This is a short-term time-series problem with measured exogenous inputs and a classification sub-task, so the study uses tabular ML, recurrent, state-space and exogenous-aware Transformer models, plus simple and pretrained references; no vision models. In our FastTrack scan of the 2025–2026 literature (21 November 2026), xLSTM and Mamba hybrids appear in many PV papers in Q1 journals, no PV journal paper using TimeXer turned up, and gating and mixture-of-experts are growing. None of the PV studies we found trains the gate with an auxiliary loss on the future regime-change label. Reviewed by GPT (Codex) on 21 November 2026; the decisions on each point are in the repo under incelemeler/yanit-4.md.

## Problem profile

The task is short-term forecasting of one time series with measured exogenous inputs, plus a classification sub-task; it is not an image problem.

| Question | Our case | Implication for models |
| --- | --- | --- |
| Data type | 15-min PV power (target); measured irradiance, diffuse irradiance, temperature, humidity; known-ahead clear-sky envelope and time of day. No sky images or satellite data. | Time-series models that handle exogenous inputs; no vision models. |
| Horizon | 15 min to 4 h | Short look-back (hours to a day) is enough; long-range attention matters less. |
| Data size | About 2 years per dataset, about 35,000 daytime training rows | Compact deep models and gradient boosting; large models overfit. |
| Signal | Deterministic daily cycle (removed by clear-sky normalisation) plus cloud-driven ramps and regime changes | Models that react to abrupt change and behave differently by regime. |
| Research question | Predict a transition, then weight forecasters by that risk | A tabular classifier for the risk; forecasters from different families so their errors differ; a gate. |
| Constraints | No NWP, free Kaggle GPUs (about 30 hours a week) and the laptop's RTX 4050 (6 GB, daytime only), four weeks | Small models with maintained open-source code. |

| Family | Used? | Why |
| --- | --- | --- |
| Statistical (persistence, smart persistence, ARIMA) | Persistence and smart persistence as references | Smart persistence is the field's standard reference; ARIMA handles the daily cycle poorly. |
| Tabular ML | LightGBM | Strong on small tabular data; also the transition-risk classifier. |
| Simple linear | DLinear | Tests whether complex models are needed at all. |
| Recurrent | xLSTM; BiLSTM inside a classic hybrid | Sequential dynamics over a short context. |
| Temporal convolution | TCN and 1D-CNN inside classic hybrids | Local patterns and ramps (convolution over time, not images). |
| State-space | Mamba | A different sequence-modelling bias. |
| Transformer | TimeXer only | Built for exogenous variables; long-horizon Transformers are not needed. |
| Pretrained foundation model | Chronos-2, zero-shot | Tests whether a pretrained model with no training on our data is already enough. |
| Vision, graph, probabilistic | No | No images, a single site, point forecasts (see "Left out on purpose"). |

After the first experts are trained, their error correlation is checked: if the gate's branches fail at the same moments, the gate has nothing to choose between and a branch is replaced.

## Recent model families (2025–2026) with PV evidence

xLSTM and Mamba appear in many 2025–2026 PV papers in Q1 journals; simple models still match them in controlled benchmarks. Quartiles are SCImago 2025, best category; Energies is Q1 in its best category and Q2 in the energy categories, shown as Q1/Q2.

| Family | Recent PV paper | Journal (quartile) | What it shows |
| --- | --- | --- | --- |
| xLSTM | [CL-TCN-xLSTM, Zheng et al. 2026](https://doi.org/10.1038/s41598-026-60654-z) | Scientific Reports (Q1) | 1–4 h, two years of data from eight plants; in its own test, 24.8% lower RMSE than its best baseline (TCR-Reformer); its contrastive encoder learns weather regimes without labels |
| xLSTM | [TimeGAN–xLSTM–Transformer, Chu et al. 2026](https://doi.org/10.1038/s41598-026-36073-5) | Scientific Reports (Q1) | State Grid of China data; in its own test, about 48% lower RMSE than its LSTM and Transformer baselines |
| xLSTM | [xLSTM-TCCNN, Wan et al. 2025](https://doi.org/10.1016/j.renene.2025.123618) | Renewable Energy (Q1) | Medium-term PV and wind with NWP (from the title) |
| Mamba | [IFTMC (TimesNet + Mamba), Chen 2026](https://doi.org/10.1038/s41598-026-53170-7) | Scientific Reports (Q1) | DKASC, 2–3 h; cross-attention shares weight between the two backbones by input; uses ICEEMDAN decomposition |
| Mamba | [HDCF-Mamba, Shi et al. 2026](https://doi.org/10.3390/en19051315) | Energies (Q1/Q2) | Four PV datasets; in its own test, up to 11.4% lower MAE than iTransformer |
| Mamba | [MDG-Mamba, Shi & Zhao 2026](https://doi.org/10.1016/j.epsr.2026.114334) | Electric Power Systems Research (Q1) | Non-stationary PV with macro–micro decoupling (from the title) |
| Mamba | [Physics-informed Mamba, Li et al. 2025](https://doi.org/10.1016/j.renene.2025.124851) | Renewable Energy (Q1) | Ultra-short-term, with WGAN-GP augmentation and CEEMDAN-SST decomposition (from the title) |
| Mamba | [Weather-aware contrastive state-space model, Asiri et al. 2026](https://doi.org/10.1038/s41598-026-78434-0) | Scientific Reports (Q1) | One step ahead at a 350 kWp system; representations shaped by irradiance-ramp regimes; 17% lower RMSE than its plain Mamba baseline under high variability |
| Transformer with exogenous inputs | Our search found no PV journal paper using TimeXer; it appears as a wind baseline in [Ren & Jiang 2026](https://doi.org/10.1088/2631-8695/ae85cc) | Engineering Research Express (Q2) | If this holds after a wider search, TimeXer is new in PV. [Cross-Unet, Zhang Y. et al. 2026](https://doi.org/10.1038/s41467-026-73817-3) (Nature Communications, Q1) is the closest PV Transformer, but it needs NWP |
| KAN | [RFKAN, Rong et al. 2025](https://doi.org/10.1038/s41598-025-88959-5); [ConvChebyKAN, Takara et al. 2026](https://doi.org/10.1109/access.2026.3694780) | Scientific Reports (Q1); IEEE Access (Q1) | Day-ahead and 1–48 h; not selected here |
| Foundation models | [Guarino et al. 2026](https://doi.org/10.1016/j.enconman.2026.122078); [Wu et al. 2026](https://doi.org/10.3390/en19153539) | Energy Conversion and Management (Q1); Energies (Q1/Q2) | Guarino: with plane-of-array irradiance and module temperature as covariates, all four models, including zero-shot Chronos-2, exceed R² 0.97 at one plant (abstract; to check in the full text). Online-first article: the issue is dated 1 December 2026, the record was in OpenAlex on 21 November 2026. Wu: Chronos-Bolt used as a 15-min baseline at two plants |
| Simple strong models | [Dube et al. 2026](https://doi.org/10.1016/j.egyr.2026.109594); [Husein et al. 2026](https://doi.org/10.3390/computers15080474) | Energy Reports (Q1); Computers (Q1) | Dube: 30-model survey and benchmark on household load, PV and battery data; LightGBM the most reliable trained model (a survey, so for model choice only, not related work). Husein: 14 forecasters, hourly PV 24 h ahead at a 350 kWp site in Edinburgh with weather inputs; top three within 0.09 points, LightGBM fourth with fixed hyperparameters |

Takeaway for this study: newer families are worth including because reviewers expect them, but the contribution must not rest on the backbone; LightGBM and DLinear stay in as references because they often hold their own.

## Most recent hybrids tried in PV (2025–2026)

Recent PV hybrids mostly stack a decomposition step, a data-augmentation or optimisation step and two deep backbones; few test across sites or control leakage explicitly.

| Hybrid | Paper | Journal (quartile) | Data · horizon | Combines |
| --- | --- | --- | --- | --- |
| IFTMC | [Chen 2026](https://doi.org/10.1038/s41598-026-53170-7) | Scientific Reports (Q1) | **DKASC** · 2–3 h | ICEEMDAN + fuzzy C-means + TimesNet + Mamba + cross-attention |
| CL-TCN-xLSTM | [Zheng et al. 2026](https://doi.org/10.1038/s41598-026-60654-z) | Scientific Reports (Q1) | Eight plants, two years · 1–4 h | Contrastive TCN encoder + xLSTM + trend/ratio decomposition |
| TimeGAN–xLSTM–Transformer | [Chu et al. 2026](https://doi.org/10.1038/s41598-026-36073-5) | Scientific Reports (Q1) | **State Grid of China** | GAN augmentation + xLSTM + Transformer |
| HDCF-Mamba | [Shi et al. 2026](https://doi.org/10.3390/en19051315) | Energies (Q1/Q2) | Four PV datasets | Mamba global branch + multi-kernel local branch |
| Physics-informed Mamba | [Li et al. 2025](https://doi.org/10.1016/j.renene.2025.124851) | Renewable Energy (Q1) | Ultra-short-term | WGAN-GP + CEEMDAN-SST + Mamba |
| ResNet-CTformer | [Yang M. et al. 2026](https://doi.org/10.1016/j.ijepes.2026.111600) | Int. J. Electrical Power & Energy Systems (Q1) | One plant, Jilin | NWP-based fluctuation scenario classifier + ResNet + CNN + Transformer |
| Two-stage decomposition + predictor | [Shen et al. 2026](https://doi.org/10.1016/j.engappai.2026.114469) | Eng. Applications of AI (Q1) | — | Adaptive hybrid decomposition + new predictor |
| CNN–biLSTM | [Nadour et al. 2026](https://doi.org/10.1016/j.egyr.2026.109119) | Energy Reports (Q1) | One site | CNN + BiLSTM |
| CNN–LSTM–Attention | [Lei M. et al. 2026](https://doi.org/10.3390/en19071747) | Energies (Q1/Q2) | 150 kW plant, Ningxia | CNN + LSTM + SE attention; Diebold–Mariano tests |
| DLinear–LSTM | [Huang F. et al. 2026](https://doi.org/10.3390/en19153571) | Energies (Q1/Q2) | 300 kWp · 5 and 15 min | DLinear decomposition + two LSTMs |
| TCN–GRU–RF | [Cisse et al. 2026](https://doi.org/10.3390/electricity7010004) | Electricity (Q2) | **DKASC Yulara** · 5 min–1 h | Weighted ensemble of TCN, GRU and random forest |
| Transformer–xLSTM multi-task | [Zhang R. et al. 2025](https://doi.org/10.1016/j.rineng.2025.107369) | Results in Engineering (Q1) | Several stations, western China | Spatial Transformer + temporal xLSTM, multi-task |

What this means for us:

- IFTMC is the closest recent hybrid on DKASC: two backbones weighted by input through cross-attention. Its weighting is learned without any target for what is coming; TRG-Net's gate is trained to anticipate transitions. IFTMC must be cited. Whether its ICEEMDAN step is causal must be checked in the full text before any comparison.
- CL-TCN-xLSTM covers our horizons (1–4 h) with a strong recent model. Its eight plants over two years may be the State Grid stations; to confirm from the full text before using it as a reference.
- Decomposition hybrids are not used as experts. Decomposing the whole series offline uses future values. A causal version, redone on the past window at every forecast origin, avoids this but multiplies the cost, so it is left out for compute, not on principle.

## Gating and mixture-of-experts in PV: overlap check for TRG-Net

Gating and mixture-of-experts are a growing area in PV, so TRG-Net cannot claim novelty for gating itself, nor for ramp-aware routing: Iqbal et al. 2026 already route to a specialist with a causal ramp gate on DKASC. The claim is narrower. In the studies we found, none trains a soft gate jointly with the experts using an auxiliary loss on the future regime-change label. The closest is Iqbal et al.'s secondary logistic gate, fitted separately on realized future-ramp labels and used as a hard switch to one specialist. Full texts read on 22 November 2026: Iqbal et al. 2026 and Wang W. et al. 2026 (ADrift, Advanced Engineering Informatics, Q1; prototype routing trained on forecast loss only). Ding et al. 2026: abstract only, the full text is paywalled.

| Study | Venue (quartile) | What drives the gate | Anticipates transitions? |
| --- | --- | --- | --- |
| [PP-MoE, Ding et al. 2026](https://doi.org/10.1109/tia.2026.3723390) | IEEE Trans. Industry Applications (Q1) | Prior information plus posterior error calibration, top-K routing; 274 distributed PV stations with missing data | No, per the abstract (full text paywalled) |
| [FCM-MoE, Lei Y.J. et al. 2026](https://doi.org/10.1088/1742-6596/3229/1/012028) | J. Physics: Conference Series (conference; outside the Q1–Q2 rule) | Fuzzy clustering of a 28-dimensional state from 15-min rolling windows into intraday regimes; GRU experts; Gansu, 1–2 h | No; routes by the current regime. Closest neighbour: reviewers may know it |
| [IFTMC, Chen 2026](https://doi.org/10.1038/s41598-026-53170-7) | Scientific Reports (Q1) | Cross-attention between TimesNet and Mamba, learned from inputs | No explicit target |
| [Iqbal et al. 2026](https://doi.org/10.32604/cmes.2026.087379) | CMES (Q2) | Deployed: hard gate on the 15-min ramp ending at the origin (training quantile) switches one specialist on over clear-sky-index persistence. Secondary, not deployed: logistic gate fitted on realized future-ramp labels, hard switch | Partly: the secondary gate predicts a future ramp, but it is fitted separately and switches hard |
| [Suemitsu et al. 2026](https://doi.org/10.1002/aesr.202500355) | Adv. Energy & Sustainability Research (Q1) | Time resolution of the data (zero-shot cross-frequency) | No; different problem |
| [Asiri et al. 2026](https://doi.org/10.1038/s41598-026-78434-0) | Scientific Reports (Q1) | No gate; irradiance-ramp regimes shape the representation through contrastive learning | No |
| Seasonal MoE (APPEEC 2025), context-gated MoE (ICEMCE 2025), iTransformer–MoE–BiLSTM (ETAE 2026) | Conference papers (outside the Q1–Q2 rule) | Season, input context, weather pattern | No |

Verdict: the AESR 2026 paper does not overlap with TRG-Net. The distinguishing element is a gate supervised by a forecast of future transitions, built only from past measurements. Two consequences:

1. The ablation must show that the supervision matters: TRG-Net against the same network trained without the BCE term (no-BCE control, λ = 0). Its risk head still learns from the forecast loss, so the control tests label supervision, not the risk pathway.
2. A 2026 preprint (arXiv 2609.15049, not citable under our source rule) reports that weather gating gave no consistent gain over static fusion. This is a real risk for KARAR 2 and a reason to keep the static ensemble as a reference.

## Selected models for this study

Each model has one job in the paper. Package versions were checked on PyPI on 21 November 2026. GPU means a Kaggle GPU (T4 or P100) or the laptop's RTX 4050 (6 GB); CPU means it runs on a processor.

| Model | Role | Family | Why it is in | Code source | Compute |
| --- | --- | --- | --- | --- | --- |
| Persistence, smart persistence | Floor baselines | Physical / statistical | Every skill score is measured against them | Own code (pvtr, done) | CPU |
| LightGBM | Strong tabular reference; also the risk classifier in the feasibility test | Gradient-boosted trees | Matches or beats most deep models in recent benchmarks (Dube 2026; Husein 2026) | lightgbm 4.7.0 (done) | CPU |
| DLinear | Simple deep reference | Linear | Shows whether deep models beat a linear trend–remainder split. Power history only, as in its design; its 16-step forecast goes into the shared head | THUML Time-Series-Library | CPU |
| PatchTST | Recent Transformer reference (added 22 Nov 2026, before any deep result) | Patch Transformer, channel-independent | Widely used strong baseline; checks whether other recent architectures beat the three experts. Encoder over the power series with the shared head | THUML Time-Series-Library | GPU |
| iTransformer | Recent Transformer reference (added 22 Nov 2026, before any deep result) | Transformer over variate tokens | Attention across input variables, a different way to use the weather inputs. Encoder with the shared head; the power token is the representation | THUML Time-Series-Library | GPU |
| CNN-BiLSTM-Attention | Classical hybrid reference | Convolution + recurrent + attention | A classical PV hybrid still published in Q1–Q2 journals in 2026. Our own reference implementation, not a reproduction: CNN–BiLSTM as in Nadour 2026 (Energy Reports, Q1), additive attention over time steps our choice (Lei M. 2026 uses squeeze-and-excitation attention instead) | Own PyTorch | CPU or GPU |
| TCN-BiLSTM | Classical hybrid reference | Convolution + recurrent | TCN-LSTM was best of 14 forecasters in a controlled hourly, 24 h-ahead PV benchmark (Husein 2026). The network part of Zhang M. 2024 (Applied Energy, Q1, on DKASC): residual units of its Fig. 3 (dilated causal convolution, weight normalisation, ReLU, dropout; 1×1 shortcut), then BiLSTM. Its decomposition, similar-day clustering, output layers and sizes are not taken over | Own PyTorch | CPU or GPU |
| xLSTM | TRG-Net branch; also run alone | Recurrent (new) | Several 2026 Q1 PV papers, including 1–4 h (Zheng 2026) and State Grid (Chu 2026) | xlstm 2.0.6 (NX-AI) | GPU |
| Mamba | TRG-Net branch; also run alone | State-space | Linear-time long context; several 2026 Q1 PV papers, one on DKASC (Chen 2026) | mambapy 1.2.0 (pure PyTorch, no CUDA build step) | GPU |
| TimeXer | TRG-Net branch; also run alone | Transformer with exogenous inputs | Built for one target series plus measured covariates, which is our setup; our search found no PV journal paper using it. Used as an encoder with the head shared by all experts, not as the original full model | THUML Time-Series-Library | GPU |
| Chronos-2 | Zero-shot reference | Pretrained foundation model | Tests whether a model with no training on our data already does as well (Guarino 2026) | chronos-forecasting 2.3.2 | GPU for speed; inference only |
| Static ensemble | Combiner reference | Validation-weighted average of the three branches | The bar every gate must clear | Own code | CPU |
| B1a hard gate, B1b learnable logistic gate | Combiner rivals | Gating | Iqbal 2026 rules from the full text, rebuilt with our three experts; step counts kept, so windows are three times longer at 15 min | Own code | CPU |
| B2 meta-learner | Combiner rival | Stacking | Sarmas 2023 meta-learner idea, rebuilt with our experts | Own code (LightGBM) | CPU |
| **TRG-Net** | **Proposed model** | Shared encoder + transition-risk head + gate over xLSTM, Mamba and TimeXer | The gate is trained with an auxiliary loss on the future regime-change label (1 h and 4 h) | Own PyTorch | GPU |
| No-BCE control (TRG-Net with λ = 0: risk head kept, the forecast-loss gradient still reaches it, no BCE), two-stage C, C-ramp (Iqbal's realized ramp label, now defined from the full text), Oracle | Ablation | — | The no-BCE control isolates the value of the label supervision; Oracle gives the upper bound | Own code | GPU / CPU |

How the references are reported: every deep model is the encoder as adapted here (same window, targets and training loop, the shared head, no instance normalisation), not the original benchmark configuration. PatchTST and DLinear see only the power history, iTransformer and the others also the weather inputs, so the comparison is under the same window, not the same information; the paper says so wherever power-only and multivariate models are compared.

Optional, if time allows: IFTMC (Chen 2026) or CL-TCN-xLSTM (Zheng 2026) as a recent-hybrid rival. Public code not yet checked; both rely on decomposition, which would have to be redone at every forecast origin to avoid leakage.

Left out on purpose:

- Vision and sky-image models: neither dataset has images.
- Graph models: the DKASC array is one site, and the State Grid stations are modelled separately.
- KAN: the PV papers we found are day-ahead or 1–48 h and show no clear advantage at intraday horizons; adding it would widen the comparison without testing the research question. If a reviewer asks, a small KAN run on DKASC can be added.
- Decomposition hybrids (CEEMDAN, VMD) as experts: offline whole-series decomposition leaks; a causal per-origin version is possible but too costly for this study.
- Probabilistic models: the study is limited to point forecasts. The transition risk is itself a probability and is evaluated with Brier skill and PR-AUC; probabilistic power forecasts are named as a limitation and future work.

## Experiment protocol

Fixed before any deep model is trained, so that the comparison is fair and State Grid stays an independent check.

- **Same data for every model:** the same forecast origins, the same chronological 70/10/20 split with purged boundaries, and the same inputs (past power, clear-sky index, measured weather, time of day, known-ahead clear-sky envelope). No model sees NWP or future values.
- **Same tuning budget:** every trained model gets the same number of hyperparameter trials, scored on DKASC validation nRMSE. Default settings are committed to the repo before tuning starts.
- **Regime thresholds (decided 21 November 2026):** the main protocol uses the 50th / 75th percentiles of the DKASC training split (0.014 / 0.073), applied unchanged to every dataset, so no State Grid value enters a threshold. Percentiles fitted on each station's own training split and the absolute 0.05 / 0.10 are sensitivity checks only. The DKASC capacity proxy also comes from the DKASC training split only.
- **DKASC decides; State Grid is used two ways, with nothing chosen there.** Model choice, hyperparameters, the risk-loss weight λ (lambda) and the gate design are set on DKASC only. Replication: on State Grid stations 1, 2 and 6 the method is retrained on each station's training split with the settings and thresholds locked on DKASC, as the supervisor's rule asks (the same algorithm on 2–3 datasets). Transfer: models trained on DKASC are applied to State Grid without retraining, using only inputs both datasets share. Nothing is changed after seeing State Grid results.
- **Known weak point:** under the main thresholds, LightGBM errors in transition windows are about 22% higher than outside them on DKASC, but between 7% lower and 14% higher on State Grid. The 60–69% DKASC gap seen earlier appears only with the 0.05 / 0.10 thresholds. A transition-aware gate may therefore gain little on State Grid.
- **Gate diagnostics:** for TRG-Net and every gated rival, report branch usage, mean gate entropy, per-branch error inside and outside transition windows, and the no-BCE control. Our working definition of collapse: one branch gets more than 90% of the weight for most samples.
- **Statistics:** three seeds; Diebold–Mariano tests on transition-window errors; results per horizon.
- **Compute plan:** long training runs go to Kaggle's free GPUs, several at once, because the project laptop (RTX 4050, 6 GB) cannot run overnight; the laptop runs the pilot and short jobs. One run covers all three horizons, so the load is 3 seeds × 4 data sets (DKASC and State Grid stations 1, 2 and 6) = 12 runs per GPU model (xLSTM, Mamba, TimeXer, TRG-Net, no-BCE control); transfer runs need inference only. Pilot on DKASC, 22 November 2026 (results/pilot_timing.csv; batch 128, validation pass included): 72.6, 50.2 and 2.5 seconds per epoch and 1.0, 2.6 and 0.1 GB peak GPU memory for xLSTM, Mamba and TimeXer. A linear estimate from these three epochs of one run puts the three experts at about 12.5 GPU hours for all their runs at 30 epochs, at most 25 at the 60-epoch cap (no warm-up, spread or early-stopping effect; the full runs will report measured times); TRG-Net runs all three branches, so it costs about their sum per epoch. If time runs short, State Grid drops to one seed first, then the no-BCE control and the Oracle run on DKASC only.

## Sources

Found with the FastTrack Literature Connector (OpenAlex) on 21 November 2026. Quartiles are SCImago 2025, read from the FastTrack journal profile; the category giving the best quartile is named. "Checked" says whether the abstract or only the title was read; no full text has been read yet. Only Q1–Q2 journal articles may be cited in the paper; rows marked "not for citation" stay in this note, and title-only rows are not cited or used for any claim until at least the abstract has been read.

| # | Reference | Journal · SCImago 2025 | Checked | Cite |
| --- | --- | --- | --- | --- |
| 1 | Asiri, J. M. et al. (2026). [Weather-aware contrastive state-space learning for probabilistic photovoltaic power forecasting under high irradiance variability](https://doi.org/10.1038/s41598-026-78434-0) | Scientific Reports · Q1 (Multidisciplinary) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1038/s41598-026-78434-0) |
| 2 | Chen, F. (2026). [A decompose-reshape-ensemble deep learning framework for multi-scale short-term photovoltaic power forecasting](https://doi.org/10.1038/s41598-026-53170-7) | Scientific Reports · Q1 (Multidisciplinary) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1038/s41598-026-53170-7) |
| 3 | Chu, B. et al. (2026). [A hybrid TimeGAN–xLSTM–Transformer framework for photovoltaic power forecasting under complex environmental conditions](https://doi.org/10.1038/s41598-026-36073-5) | Scientific Reports · Q1 (Multidisciplinary) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1038/s41598-026-36073-5) |
| 4 | Cisse, B. B. et al. (2026). [Optimized hybrid deep learning framework for reliable multi-horizon photovoltaic power forecasting in smart grids](https://doi.org/10.3390/electricity7010004) | Electricity · Q2 (Electrical and Electronic Engineering) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.3390/electricity7010004) |
| 5 | Ding, Z. et al. (2026). [Large-scale distributed photovoltaic power forecasting with incomplete data based on mixture of experts ensemble](https://doi.org/10.1109/tia.2026.3723390) | IEEE Trans. Industry Applications · Q1 (Electrical and Electronic Engineering) | Abstract (full text paywalled) | [Cite](https://literature.researchfasttrack.com/cite?id=10.1109/tia.2026.3723390) |
| 6 | Dube, D. C. et al. (2026). [A survey and benchmark for household electricity forecasting: From statistical to foundation models](https://doi.org/10.1016/j.egyr.2026.109594) | Energy Reports · Q1 (Energy Engineering and Power Technology) | Abstract. Survey: model choice only, not related work | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.egyr.2026.109594) |
| 7 | Guarino, S. et al. (2026). [Photovoltaic power forecasting and anomaly detection: a comparative study of statistical, deep learning, and zero-shot foundation models on seven years of real plant data](https://doi.org/10.1016/j.enconman.2026.122078) | Energy Conversion and Management · Q1 (Renewable Energy, Sustainability and the Environment) | Abstract. R² figure to check in the full text | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.enconman.2026.122078) |
| 8 | Huang, F. et al. (2026). [Ultra-short-term photovoltaic power forecasting based on a hybrid decomposition linear long short-term memory model](https://doi.org/10.3390/en19153571) | Energies · Q1 (Control and Optimization); Q2 in energy categories | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.3390/en19153571) |
| 9 | Husein, M. et al. (2026). [Toward trustworthy AI software evaluation: A controlled benchmark of deep learning architectures for 24-h photovoltaic power forecasting](https://doi.org/10.3390/computers15080474) | Computers · Q1 (Computer Networks and Communications) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.3390/computers15080474) |
| 10 | Iqbal, A. et al. (2026). [Physics-anchored ramp-aware multi-horizon learning for reliable photovoltaic power forecasting](https://doi.org/10.32604/cmes.2026.087379) | CMES · Q2 (Computer Science Applications) | Full text (22 Nov 2026) | [Cite](https://literature.researchfasttrack.com/cite?id=10.32604/cmes.2026.087379) |
| 11 | Lei, M. et al. (2026). [Short-term photovoltaic power forecasting based on CNN–LSTM–attention mechanism](https://doi.org/10.3390/en19071747) | Energies · Q1 (Control and Optimization); Q2 in energy categories | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.3390/en19071747) |
| 12 | Lei, Y. J. et al. (2026). [Fuzzy clustering-based mixture of GRU experts for short-term photovoltaic power forecasting](https://doi.org/10.1088/1742-6596/3229/1/012028) | J. Physics: Conference Series · conference proceedings | Abstract. **Not for citation** (outside the Q1–Q2 rule) | [Cite](https://literature.researchfasttrack.com/cite?id=10.1088/1742-6596/3229/1/012028) |
| 13 | Li, Y. et al. (2025). [Physics-informed Mamba network for ultra-short-term photovoltaic power forecasting: integrating WGAN-GP augmentation and CEEMDAN-SST decomposition](https://doi.org/10.1016/j.renene.2025.124851) | Renewable Energy · Q1 (Renewable Energy, Sustainability and the Environment) | Title only | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.renene.2025.124851) |
| 14 | Nadour, M. et al. (2026). [Deep hybrid CNN–biLSTM model for accurate solar photovoltaic power forecasting](https://doi.org/10.1016/j.egyr.2026.109119) | Energy Reports · Q1 (Energy Engineering and Power Technology) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.egyr.2026.109119) |
| 15 | Ren, F., & Jiang, Z. (2026). [Day-ahead wind power forecasting model based on numerical weather prediction correction and supervised contrastive learning-enhanced Transformer](https://doi.org/10.1088/2631-8695/ae85cc) | Engineering Research Express · Q2 (Engineering, miscellaneous) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1088/2631-8695/ae85cc) |
| 16 | Rong, D. et al. (2025). [Recurrent Fourier-Kolmogorov Arnold Networks for photovoltaic power forecasting](https://doi.org/10.1038/s41598-025-88959-5) | Scientific Reports · Q1 (Multidisciplinary) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1038/s41598-025-88959-5) |
| 17 | Shen, X. et al. (2026). [A two-stage framework for photovoltaic power forecasting: Integrating adaptive hybrid decomposition with a novel predictor](https://doi.org/10.1016/j.engappai.2026.114469) | Eng. Applications of AI · Q1 (Artificial Intelligence) | Title only | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.engappai.2026.114469) |
| 18 | Shi, W. et al. (2026). [HDCF-Mamba: Bridging global dependencies and local dynamics for multi-scale PV forecasting](https://doi.org/10.3390/en19051315) | Energies · Q1 (Control and Optimization); Q2 in energy categories | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.3390/en19051315) |
| 19 | Shi, W., & Zhao, H. (2026). [MDG-Mamba: Evolution-aware selective state-space modeling with macro-micro decoupling for non-stationary photovoltaic power forecasting](https://doi.org/10.1016/j.epsr.2026.114334) | Electric Power Systems Research · Q1 (Electrical and Electronic Engineering) | Title only | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.epsr.2026.114334) |
| 20 | Suemitsu, I. et al. (2026). [From empirical analysis to mixture-of-experts modeling: Zero-shot cross-frequency forecasting in real-time photovoltaic management](https://doi.org/10.1002/aesr.202500355) | Adv. Energy and Sustainability Research · Q1 (Energy Engineering and Power Technology) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1002/aesr.202500355) |
| 21 | Takara, L. A. et al. (2026). [Multi-scale convolutional Chebyshev Kolmogorov-Arnold networks using conformal prediction for photovoltaic power forecasting](https://doi.org/10.1109/access.2026.3694780) | IEEE Access · Q1 (Computer Science, miscellaneous) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1109/access.2026.3694780) |
| 22 | Wan, H. et al. (2025). [Addressing intermittency in medium-term photovoltaic and wind power forecasting using a hybrid xLSTM-TCCNN model with numerical weather predictions](https://doi.org/10.1016/j.renene.2025.123618) | Renewable Energy · Q1 (Renewable Energy, Sustainability and the Environment) | Title only | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.renene.2025.123618) |
| 23 | Wu, S. et al. (2026). [Multi-model stacking ensemble with multi-perspective interpretability analysis for solar power forecasting](https://doi.org/10.3390/en19153539) | Energies · Q1 (Control and Optimization); Q2 in energy categories | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.3390/en19153539) |
| 24 | Yang, M. et al. (2026). [Short-term photovoltaic power forecasting under complex meteorological conditions: a physics-driven classification and hybrid deep learning framework](https://doi.org/10.1016/j.ijepes.2026.111600) | Int. J. Electrical Power & Energy Systems · Q1 (Electrical and Electronic Engineering) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.ijepes.2026.111600) |
| 25 | Zhang, R. et al. (2025). [Interpretable prediction of multi-photovoltaic power stations via spatial-temporal multi-task learning with Transformer-XLSTM](https://doi.org/10.1016/j.rineng.2025.107369) | Results in Engineering · Q1 (Engineering, miscellaneous) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1016/j.rineng.2025.107369) |
| 26 | Zhang, Y. et al. (2026). [Rethinking the use of deep learning methods for photovoltaic power forecasting](https://doi.org/10.1038/s41467-026-73817-3) | Nature Communications · Q1 (Multidisciplinary) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1038/s41467-026-73817-3) |
| 27 | Zheng, W. et al. (2026). [Ultra-short-term photovoltaic power forecasting based on TCN contrastive encoding and xLSTM](https://doi.org/10.1038/s41598-026-60654-z) | Scientific Reports · Q1 (Multidisciplinary) | Abstract | [Cite](https://literature.researchfasttrack.com/cite?id=10.1038/s41598-026-60654-z) |

**[Import all 27 into Zotero](https://literature.researchfasttrack.com/zotero?ids=10.1038/s41598-026-78434-0,10.1038/s41598-026-53170-7,10.1038/s41598-026-36073-5,10.3390/electricity7010004,10.1109/tia.2026.3723390,10.1016/j.egyr.2026.109594,10.1016/j.enconman.2026.122078,10.3390/en19153571,10.3390/computers15080474,10.32604/cmes.2026.087379,10.3390/en19071747,10.1088/1742-6596/3229/1/012028,10.1016/j.renene.2025.124851,10.1016/j.egyr.2026.109119,10.1088/2631-8695/ae85cc,10.1038/s41598-025-88959-5,10.1016/j.engappai.2026.114469,10.3390/en19051315,10.1016/j.epsr.2026.114334,10.1002/aesr.202500355,10.1109/access.2026.3694780,10.1016/j.renene.2025.123618,10.3390/en19153539,10.1016/j.ijepes.2026.111600,10.1016/j.rineng.2025.107369,10.1038/s41467-026-73817-3,10.1038/s41598-026-60654-z)**

Code: [THUML Time-Series-Library](https://github.com/thuml/Time-Series-Library) (TimeXer, DLinear) · [xlstm](https://pypi.org/project/xlstm/) · [mambapy](https://pypi.org/project/mambapy/) · [chronos-forecasting](https://pypi.org/project/chronos-forecasting/) · [lightgbm](https://pypi.org/project/lightgbm/)

