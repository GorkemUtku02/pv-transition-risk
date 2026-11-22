# xlstm (official xLSTM code, block stack only)

| Item | Value |
| --- | --- |
| Repository | https://github.com/NX-AI/xlstm (package version 2.0.6) |
| Commit | `ab22eadbd245f293dd8dec38ed29963d73758a12` (2026-09-07) |
| Copied | 22 November 2026 |
| Licence | Apache License 2.0 (`LICENSE`, unchanged) |
| Architecture paper to cite | Beck, M. et al. (2024). xLSTM: Extended Long Short-Term Memory. NeurIPS 2024 (decision 3 in `docs/kararlar.md`) |
| Backend used | sLSTM `backend="vanilla"` (pure PyTorch); mLSTM parallel form in pure PyTorch. The CUDA sLSTM kernel is not copied. |

Files copied from `xlstm/`: `xlstm_block_stack.py`, `utils.py`, `components/*.py`, `blocks/__init__.py`,
`blocks/xlstm_block.py`, `blocks/mlstm/*.py`, `blocks/slstm/*.py`, `blocks/slstm/src/__init__.py`,
`blocks/slstm/src/cuda_init.py`, `blocks/slstm/src/vanilla/*.py`. Not copied: the language model (`xlstm_lm_model.py`),
xLSTM-7B (`xlstm_large/`) and the CUDA sources (`blocks/slstm/src/cuda/`, `blocks/slstm/src/util/`).

Changes (marked `# pvtr change:`):

- `__init__.py`: replaced; exports only the block stack and its configs (the original also imports the files not
  copied).
- `blocks/slstm/src/cuda_init.py`: the CUDA include-path lookup that runs at import time is wrapped in try/except. On a
  machine with a GPU but no CUDA toolkit it raises, although only the CUDA backend uses it.

File-level record: `MANIFEST.json` gives, for every file here, the source path, the git blob id at the commit above,
the SHA-256 of the original and of our copy, and whether we changed it. `tests/test_third_party.py` fails if a copied
file changes without being recorded, or if a change is not marked `# pvtr change`.
