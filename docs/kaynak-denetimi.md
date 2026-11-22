# Source audit

Rule (decision 3, `docs/kararlar.md`): every source in the related-work section comes from a Q1 or Q2 journal
(SCImago), and no review or arXiv paper is used there. Original architecture papers are exempt, but are cited only as
the source of an architecture.

Status (22 November 2026): started with the sources the code cites. The full table, one row for every source of the
related-work section, is to be completed before the first draft (target 15 December 2026). A source without a checked
row is not cited.

| Source | DOI | Journal | Quartile and how it was checked | Read | Used for |
| --- | --- | --- | --- | --- | --- |
| Zhang, M., Han, Y., Wang, C., Yang, P., Wang, C., Zalhaf, A. S. (2024). Ultra-short-term photovoltaic power prediction based on similar day clustering and temporal convolutional network with bidirectional long short-term memory model: A case study using DKASC data | 10.1016/j.apenergy.2024.124085 | Applied Energy 375, 124085 | Q1. SCImago 2024: Q1 in all five categories; SJR 2025: 2.864, Q1. Read from journal-metrics pages that copy SCImago data (22 Nov 2026), not from the SCImago page itself | Full text (project file `1-s2.0-S0306261924014685-main.pdf`); Fig. 3 and Section 2.3 compared with our code on 22 Nov 2026 | TCN-BiLSTM network (`pvtr/deep/references.py`); related work (DKASC, weather types) |
| Nadour, M., et al. (2026). Deep hybrid CNN–biLSTM model for accurate solar photovoltaic power forecasting | 10.1016/j.egyr.2026.109119 | Energy Reports | Q1, SCImago 2025 (checked in review 13) | Abstract only | CNN-BiLSTM part of the CNN-BiLSTM-Attention reference |
| Lei, M., et al. (2026) | 10.3390/en19071747 | Energies | Not checked yet | Abstract only | Not used for the code (squeeze-and-excitation attention, not ours). Related work only after the quartile check |

Architecture papers (exempt; architecture source only, not related work): Beck et al. 2024, xLSTM (NeurIPS 2024);
Gu and Dao 2023, Mamba (arXiv:2312.00752; no published venue found, 22 Nov 2026); Wang et al. 2024, TimeXer (NeurIPS
2024); Nie et al. 2023, PatchTST (ICLR 2023); Liu et al. 2024, iTransformer (ICLR 2024); Zeng et al. 2023, DLinear
(AAAI 2023); Bai, Kolter and Koltun 2018, TCN (arXiv:1803.01271).
