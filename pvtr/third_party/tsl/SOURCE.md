# Time-Series-Library (TimeXer, PatchTST, iTransformer, DLinear)

| Item | Value |
| --- | --- |
| Repository | https://github.com/thuml/Time-Series-Library |
| Commit | `4e938a1767106324dd753b2a44832bf870a0252e` (2026-04-18) |
| Copied | 22 November 2026 |
| Licence | MIT (`LICENSE`, unchanged) |
| Architecture papers to cite | TimeXer: Wang, Y. et al. (2024), NeurIPS 2024. PatchTST: Nie, Y. et al. (2023), ICLR 2023. iTransformer: Liu, Y. et al. (2024), ICLR 2024. DLinear: Zeng, A. et al. (2023), AAAI 2023 (decision 3 in `docs/kararlar.md`) |
| Why this copy | The authors' own repository (https://github.com/thuml/TimeXer) has no licence file. The same group publishes the model in the MIT-licensed Time-Series-Library. Checked on 22 November 2026: `models/TimeXer.py` at the commit above is byte-identical to `models/TimeXer.py` of thuml/TimeXer at commit `76011909357972bd55a27adba2e1be994d81b327`, so the copied code is the authors' code, distributed under MIT by the copyright holder (THUML, Tsinghua University). |

Files copied: `models/TimeXer.py`, `models/PatchTST.py`, `models/iTransformer.py`, `models/DLinear.py`,
`layers/Embed.py`, `layers/SelfAttention_Family.py`, `layers/Transformer_EncDec.py`, `layers/Autoformer_EncDec.py`,
`utils/masking.py`.

Changes (marked `# pvtr change:`):

- `TimeXer.py`, `PatchTST.py`, `iTransformer.py`, `DLinear.py`: imports of `layers.…` became relative imports.
- `SelfAttention_Family.py`: `utils.masking` import made relative; `reformer_pytorch` (used only by ReformerLayer,
  not by TimeXer) is imported only if installed.
- `__init__.py` is ours and empty.

How we use them is in `pvtr/deep/experts.py` (TimeXer) and `pvtr/deep/references.py` (the other three): embeddings
and encoders are used as they are; the original output heads are replaced by the head shared by all models.

File-level record: `MANIFEST.json` gives, for every file here, the source path, the git blob id at the commit above,
the SHA-256 of the original and of our copy, and whether we changed it. `tests/test_third_party.py` fails if a copied
file changes without being recorded, or if a change is not marked `# pvtr change`.
