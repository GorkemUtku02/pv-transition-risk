# Third-party code

Code written by others lives here, never mixed into our own modules, so it is always clear what we wrote and what we
took. How we use it is in `pvtr/deep/experts.py`.

| Folder | What | Source | Licence |
| --- | --- | --- | --- |
| `xlstm/` | xLSTM block stack (official code) | NX-AI/xlstm, commit `ab22ead` | Apache 2.0 |
| `mambapy/` | Mamba in pure PyTorch | alxndrTL/mamba.py, commit `5c4136c` | MIT |
| `tsl/` | TimeXer | thuml/Time-Series-Library, commit `4e938a1` | MIT |

Each folder's `SOURCE.md` lists the files copied and every change; `grep -rn "pvtr change" pvtr/third_party` shows them
in the code.

Rules for every folder added here:

1. One folder per source, for example `timexer/`.
2. The original licence file, copied unchanged (`LICENSE`). Code without a licence that allows reuse is not copied;
   it is re-implemented from the paper and the re-implementation goes in our own modules, citing the paper.
3. A `SOURCE.md` with: repository URL, the exact commit or release, the date it was copied, the paper to cite, the
   list of files copied, and every change we made (or "none").
4. Our changes are kept small and marked in the code with a `# pvtr change:` comment that says why.
5. The paper cites the original architecture paper for each model (decision 3 in `docs/kararlar.md`).
