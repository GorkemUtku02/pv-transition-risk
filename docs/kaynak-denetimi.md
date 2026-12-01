# Source audit

Rule (`incelemeler/KURALLAR.md` 1–2; `docs/kararlar.md`, decisions 3 and 15):
- Every source of the related-work section and of a literature-based claim comes from a Q1 or Q2 journal (SCImago). No review or arXiv paper is used there.
- The original sources of the models and of the statistical methods used in this study are cited wherever they appeared, only as the source of that model or method (decision 15, owner's decision of 29 November 2026).
- The sources of the data (the DKASC data page and the State Grid data descriptor) are cited as the source of the data; the quartile rule does not apply to a data page (decision 18, owner's decision of 29 November 2026).

Status (29 November 2026, after inspection 34): every source is listed, the seven sources added for the Solar Energy submission are in Q1 journals (inspection 34), and the data sources are cited under decision 18. Before that (after inspection 33): every source is listed, and every journal source of the related work, the introduction and the data is in a Q1 or Q2 journal. The last three quartiles (Advanced Engineering Informatics, Stochastic Environmental Research and Risk Assessment, IEEE Transactions on Industry Applications) were checked by the project owner in a browser on 29 November 2026, because SCImago asks for a human verification on every page, which an automated check must not pass. The owner reported them as Q1 or Q2. Codex's live search in inspection 33 then found the three SCImago profiles: all three are Q1 in 2025.

How the quartiles were checked: SCImago journal profiles, latest year shown there. 2026 papers are checked against the latest SCImago year available (2025); the 2026 values are not published yet. The cloud environment cannot open SCImago, so the values come from:
- Codex's live web search (inspections 30, 32 and 33, with links), or
- the project owner's check in a browser (marked as such).

## Journal sources of the related work, the introduction and the data

| Source | DOI | Journal | Quartile (year, category) and how it was checked | Content check | Used for |
| --- | --- | --- | --- | --- | --- |
| Zhang, M. et al. (2024) | 10.1016/j.apenergy.2024.124085 | Applied Energy 375, 124085 | Q1 (2024, Renewable Energy, Sustainability and the Environment; Codex inspection 32). SJR 2025: Q1 (SCImago profile opened in the browser, 29 Nov 2026) | Full text (project PDF), Table 5: TCN-BiLSTM MAPE 3.219% sunny, 10.589% intermittent; matches introduction and related work | Introduction, related work, TCN-BiLSTM reference |
| Hathat, A. et al. (2026) | 10.3390/en19225404 | Energies 19(22), 5404 | Q1 (2025, Control and Optimization; SCImago, Codex inspection 32) | Abstract (MDPI page, 29 Nov 2026): higher error inside transition windows in 43 of 50 cells; cross-dataset reversal of one degradation pattern; matches the text | Introduction, related work |
| Iqbal, A. et al. (2026) | 10.32604/cmes.2026.087379 | Computer Modeling in Engineering & Sciences 149(2), 26 | Q2 (2025, Computer Science Applications; SCImago, Codex inspection 32) | Full text (inspection 11): deployed gate on the ramp ending at the origin, diagnostic logistic gate on realised future ramps | Introduction, related work, baselines B1a/B1b |
| Wang, W. et al. (2026), ADrift | 10.1016/j.aei.2026.104781 | Advanced Engineering Informatics 74, 104781 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=23640&tip=sid), Codex inspection 33). Project owner's check in a browser, 29 Nov 2026: Q1 or Q2 | Full text (project PDF; inspection 11): weather-pattern experts, online adaptation, DKASC/Uluru/Chinese data with NWP, tuned per dataset | Introduction, related work |
| Abdellatif, A. et al. (2026) | 10.1007/s00477-026-03216-z | Stochastic Environmental Research and Risk Assessment 40(5), 101 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=19010&tip=sid), Codex inspection 33). Project owner's check in a browser, 29 Nov 2026: Q1 or Q2 | Abstract and method (Springer page, 29 Nov 2026): TA-GMM-HMM soft regime probabilities as inputs to a regressor. Whether they are causal at forecast time is not shown, so the text no longer says "at forecast time" | Introduction, related work |
| Chen, F. (2026) | 10.1038/s41598-026-53170-7 | Scientific Reports 16, 22372 | Q1 (2025 SCImago ranking, Codex inspection 32) | Abstract (Nature page, 29 Nov 2026): decomposition, TimesNet and Mamba branches fused by cross-attention; no gate or mixture of experts, so the text now says "attention-based fusion of parallel branches" | Introduction, related work |
| Ding, Z. et al. (2026) | 10.1109/tia.2026.3723390 | IEEE Transactions on Industry Applications | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=17361&tip=sid), Codex inspection 33). Project owner's check in a browser, 29 Nov 2026: Q1 or Q2 | Title and abstract (Codex inspection 32): mixture of experts for distributed PV with incomplete data | Introduction, related work |
| Sarmas, E. et al. (2023) | 10.1016/j.renene.2023.118997 | Renewable Energy 216, 118997 | Q1 (2023, Renewable Energy, Sustainability and the Environment; SCImago, Codex inspection 32) | Abstract (OpenAlex, 29 Nov 2026): four NWP-free LSTMs blended by a meta-learner, one hour ahead, three plants in Lisbon. Details not in the abstract (profiles, six hours, SVM) were removed from the text | Introduction, related work, baseline B2 |
| Dai, H. et al. (2025) | 10.1016/j.enconman.2025.119501 | Energy Conversion and Management 326, 119501 | Q1 (2025, Energy Engineering and Power Technology; SCImago, Codex inspection 32) | Title only (no abstract in OpenAlex; publisher page not readable here). The text now says only what the title states | Related work |
| Nadour, M. et al. (2026) | 10.1016/j.egyr.2026.109119 | Energy Reports | Q1 (SCImago profile; inspections 13 and 32) | Abstract (inspection 13) | Related work, CNN-BiLSTM-Attention reference |
| Chen, Y., Xu, J. (2022) | 10.1038/s41597-022-01696-6 | Scientific Data | Q1 (SJR 2025; #9 of 296 in Library and Information Sciences; SCImago profile opened in the browser on 29 Nov 2026 after the owner's human verification) | Data descriptor of the State Grid dataset | Data |
| Zhu, C. et al. (2025) | 10.1016/j.solener.2025.113819 | Solar Energy 300, 113819 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=13333&tip=sid), Codex inspection 34) | Full text (project PDF, read 29 Nov 2026): LSTM-XGBoost hybrid, one proprietary plant in Canada (9.5 years, 5 min), 80/20 split; hybrid RMSE 0.252 against 1.189 (LSTM) and 1.153 (XGBoost); no significance test of the differences | Introduction, discussion (added 29 Nov 2026 for Solar Energy) |
| Yan, X., Ta, H., Lu, J. (2026) | 10.1016/j.solener.2025.114108 | Solar Energy 303, 114108 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=13333&tip=sid), Codex inspection 34) | Full text (project PDF): TabNet-TCN network with multi-head attention fusion; 50 MW plant in Hami (Xinjiang), 2019, 15 min; evaluated by season and by weather type; second 35 MW station for generalization; no significance test of the differences | Introduction, discussion |
| Liu, J. et al. (2026) | 10.1016/j.solener.2026.114505 | Solar Energy 310, 114505 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=13333&tip=sid), Codex inspection 34) | Full text (project PDF): LSTM with double-diode parameters mapped into its gates; NREL PVDAQ system 2 (2018, 5 min); 80/20 split; one seed; no significance test of the differences | Introduction, discussion |
| Liu, Y., Wang, Z. (2025) | 10.1016/j.solener.2025.114077 | Solar Energy 302, 114077 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=13333&tip=sid), Codex inspection 34) | Full text (project PDF): dilated multi-scale Transformer; DKASC sites 32, 18 and 9A; 5 min to 12 h; 70/10/20 chronological split; five repeated runs, no significance test of the differences between models | Introduction, discussion |
| Zheng, W. et al. (2026) | 10.1038/s41598-026-60654-z | Scientific Reports | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=21100200805&tip=sid), inspections 32 and 34) | Abstract (OpenAlex via FastTrack, 29 Nov 2026): CL-TCN-xLSTM; two years, eight plants, 1-4 h; lowest MAE and RMSE at all horizons; strongest cross-site generalization | Introduction |
| Guarino, S., Buscemi, A., Lo Brano, V. (2026) | 10.1016/j.enconman.2026.122078 | Energy Conversion and Management, 122078 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=29372&tip=sid), Codex inspection 34) | Abstract (OpenAlex via FastTrack, 29 Nov 2026): seven years, one plant; Prophet, SARIMAX, BiLSTM and zero-shot Chronos-2; covariates matter more than architecture; zero-shot foundation models judged ready for plants without history | Introduction, discussion |
| Mauladdawilah, H. et al. (2026) | 10.3390/computers15080474 | Computers 15(8), 474 | Q1 (2025; [SCImago profile](https://www.scimagojr.com/journalsearch.php?q=21100886391&tip=sid), Codex inspection 34). The first author's family name was corrected on 29 Nov 2026 from the MDPI article page (byline: Husein Mauladdawilah); the BibTeX key `husein2026benchmark` is kept | Abstract (OpenAlex via FastTrack, 29 Nov 2026): fourteen forecasters, one split, Bayesian hyperparameter optimisation; best three within 0.09 points of NMAE; LightGBM fourth with fixed hyperparameters; superiority not established without significance testing | Introduction, discussion |

## Sources of models and methods (decision 15; quartile rule does not apply)

| Source | Venue | Used for |
| --- | --- | --- |
| Beck et al. 2024 | NeurIPS 2024 | xLSTM |
| Gu and Dao 2023 | arXiv:2312.00752 (no published venue found, 22 Nov 2026) | Mamba |
| Wang et al. 2024 | NeurIPS 2024 | TimeXer |
| Nie et al. 2023 | ICLR 2023 | PatchTST |
| Liu et al. 2024 | ICLR 2024 | iTransformer |
| Zeng et al. 2023 | AAAI 2023, 10.1609/aaai.v37i9.26317 | DLinear |
| Ke et al. 2017 | NeurIPS 2017 | LightGBM |
| Ansari et al. 2025 | arXiv:2510.15821 | Chronos-2 |
| Yang 2020 | Solar Energy, 10.1016/j.solener.2020.04.019 | Smart persistence |
| Künsch 1989 | The Annals of Statistics, 10.1214/aos/1176347265 | Block bootstrap |
| Davison and Hinkley 1997 | Book, Cambridge University Press | Bootstrap |
| Diebold and Mariano 1995 | Journal of Business & Economic Statistics | Diebold–Mariano test |
| Harvey, Leybourne and Newbold 1997 | International Journal of Forecasting | HLN correction |
| Newey and West 1994 | The Review of Economic Studies | Lag selection |
| Holm 1979 | Scandinavian Journal of Statistics | Holm correction |
| Hansen, Lunde and Nason 2011 | Econometrica, 10.3982/ECTA5771 (Q1; inspection 30) | Model confidence set |
| DKASC (2026) | Data, web page (accessed 1 Oct 2026) | Data source (decision 18) |

Not cited: Lei, M. et al. (2026), Energies, 10.3390/en19071747. Its quartile was not checked, and it is not used.

Added 29 November 2026 for the Solar Energy submission: seven journal sources above (four Solar Energy papers read in full from the project PDFs, three checked by their abstracts). Inspection 34 found all four journals (Solar Energy, Scientific Reports, Energy Conversion and Management, Computers) in Q1 in 2025, with the SCImago links given in the rows. Statements based on an abstract or a title say only what the abstract or title states (Dai 2025: title only).
