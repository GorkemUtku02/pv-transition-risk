# mambapy (Mamba in pure PyTorch)

| Item | Value |
| --- | --- |
| Repository | https://github.com/alxndrTL/mamba.py |
| Commit | `5c4136c2c28bc10d5d6655aa81b7a60051b50f00` (2026-05-03) |
| Copied | 22 November 2026 |
| Licence | MIT (`LICENSE`, unchanged) |
| Architecture paper to cite | Gu, A. & Dao, T. (2023). Mamba: Linear-time sequence modeling with selective state spaces. arXiv:2312.00752 (decision 3 in `docs/kararlar.md`) |
| Why this implementation | The official `mamba-ssm` package needs CUDA kernels that are not supported on Windows. mamba.py computes the same selective scan in plain PyTorch with a parallel scan. |

Files copied from `mambapy/`: `mamba.py`, `pscan.py`, `checkpointing.py`.

Changes (marked `# pvtr change:`):

- `mamba.py`: the two imports `from mambapy.pscan …` and `from mambapy.checkpointing …` became relative imports.
- `__init__.py` is ours and empty (the package `__init__` was not copied).

File-level record: `MANIFEST.json` gives, for every file here, the source path, the git blob id at the commit above,
the SHA-256 of the original and of our copy, and whether we changed it. `tests/test_third_party.py` fails if a copied
file changes without being recorded, or if a change is not marked `# pvtr change`.
