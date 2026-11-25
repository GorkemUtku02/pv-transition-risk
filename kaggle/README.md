# Training on Kaggle

The laptop cannot run overnight, so the long training runs go to Kaggle's free GPUs (about 30 GPU hours a week,
12 hours per session, two T4 GPUs). The package is built from the commit's file list and checked against that list
again on Kaggle before anything runs; the notebook's launcher cell must be the committed one. This catches accidental
changes, not a deliberate edit of a file and the list together: the anchor is the project computer, where the strict
check compares the code hashes in every record written on Kaggle with the committed files.

1. After a commit, `python scripts/make_kaggle_package.py` writes `pvtr-kod.zip` (code) and `pvtr-veri.zip` (data)
   to `Desktop/kaggle_yukle`. It refuses if the code differs from the commit or a file to pack is not the committed
   file. The data files in `pvtr-veri.zip` end in `.pvtr`: Kaggle unpacks `.gz` files on upload (seen in the first
   session, 22 Nov 2026), which would change their bytes; the session removes the ending when it copies them.
2. On Kaggle: upload both zips as **private** datasets `pvtr-kod` and `pvtr-veri` (later sessions: a new version of
   `pvtr-kod` only if the code changed).
3. Import `kaggle/pvtr_train.ipynb` as a notebook, add both datasets as inputs, set *GPU T4 x2* and *Internet on*,
   then *Save Version → Save & Run All*. The session runs in the background; the browser can be closed.
4. When it finishes, download `pvtr-sonuc.zip` from the version's Output tab into `Desktop/kaggle_yukle`. If
   `KANIT_KONTROLU_BASARISIZ.txt` is next to it, a step failed (listed in that file and in the session record; a
   failed run's traceback is in `runs/failed/` inside the zip). Add a line to `kaggle/OTURUMLAR.md` for every session.
   On the project computer `python scripts/import_kaggle_results.py <zip>` brings them into the repository: every
   run must pass the strict check here, otherwise it is set aside in `runs/rejected/`; `runs/` stays local. Do not run `scripts/train_models.py` there before that check: it would set
   aside every run that does not pass on that computer and train it again.
5. If runs remain (the session record lists them under "runs still to do"), add the finished version's output as an
   input of the next version and run again: verified finished runs are carried over, the rest are trained again.

What runs: the notebook holds only the plan (models, datasets, seeds, workers, hours) and a few lines that find the
code package and run its `kaggle/launch.py`, which copies the package and starts `scripts/kaggle_session.py`. That
script checks the package against `PVTR_COMMIT.txt` and the launcher cell against the committed notebook (from the
kernel's input history; the cells as run go into the session record), copies and checks the data, records a test run (`results/tests/linux-cuda.xml`), carries over verified runs from earlier
sessions, trains with `scripts/train_models.py` and, for run names starting with `trgnet`, `scripts/train_trgnet.py`
(four runs at a time, two per GPU), runs `check_provenance.py --strict`, writes the session record `results/kaggle/session-<time>.json` with the plan and every step's exit code,
and packs `pvtr-sonuc.zip`. If the notebook check, the data check or the tests fail, no training starts. Test-split
forecasts are stored without labels and are not scored.
