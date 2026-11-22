# Time-Series-Library (TimeXer only)

| Item | Value |
| --- | --- |
| Repository | https://github.com/thuml/Time-Series-Library |
| Commit | `4e938a1767106324dd753b2a44832bf870a0252e` (2026-04-18) |
| Copied | 22 November 2026 |
| Licence | MIT (`LICENSE`, unchanged) |
| Architecture paper to cite | Wang, Y. et al. (2024). TimeXer: Empowering Transformers for Time Series Forecasting with Exogenous Variables. NeurIPS 2024 (decision 3 in `docs/kararlar.md`) |
| Why this copy | The authors' own repository (https://github.com/thuml/TimeXer) has no licence file. The same group publishes the model in the MIT-licensed Time-Series-Library. Checked on 22 November 2026: `models/TimeXer.py` at the commit above is byte-identical to `models/TimeXer.py` of thuml/TimeXer at commit `76011909357972bd55a27adba2e1be994d81b327`, so the copied code is the authors' code, distributed under MIT by the copyright holder (THUML, Tsinghua University). |

Files copied: `models/TimeXer.py`, `layers/Embed.py`, `layers/SelfAttention_Family.py`, `utils/masking.py`.

Changes (marked `# pvtr change:`):

- `TimeXer.py`: imports of `layers.…` became relative imports.
- `SelfAttention_Family.py`: `utils.masking` import made relative; `reformer_pytorch` (used only by ReformerLayer,
  not by TimeXer) is imported only if installed.
- `__init__.py` is ours and empty.

How we use it is in `pvtr/deep/experts.py`: the TimeXer embeddings and encoder are used as they are; its output head
is replaced by the head shared by all experts (see the docstring there).

File-level record: `MANIFEST.json` gives, for every file here, the source path, the git blob id at the commit above,
the SHA-256 of the original and of our copy, and whether we changed it. `tests/test_third_party.py` fails if a copied
file changes without being recorded, or if a change is not marked `# pvtr change`.
