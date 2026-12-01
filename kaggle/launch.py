"""Started by the second cell of kaggle/pvtr_train.ipynb with runpy, inside the notebook kernel.

Kept in the code package, where scripts/kaggle_session.py checks it against the commit like every other file, so
that the notebook itself holds only the plan and the few lines that find this file. Copies the uploaded code package
to /kaggle/working/pv-transition-risk, writes the notebook cells as the kernel ran them (IPython's input history, when
the kernel keeps one) to /kaggle/working/notebook_cells.json, and starts scripts/kaggle_session.py with the plan
(scripts/kaggle_lr_session.py when the plan is MODELS = ["lrcheck"], decision 20).

Globals passed in by the notebook: PACKAGE (the package folder), MODELS, DATASETS, SEEDS, WORKERS, HOURS, CELLS."""
import json
import shutil
import sys
from pathlib import Path

g = globals()
INP, WORK = Path("/kaggle/input"), Path("/kaggle/working")
REPO = WORK / "pv-transition-risk"
if REPO.exists():
    shutil.rmtree(REPO)
shutil.copytree(g["PACKAGE"], REPO)
cells = WORK / "notebook_cells.json"
cells.write_text(json.dumps([c for c in g.get("CELLS") or [] if c and c.strip()], indent=1), encoding="utf-8")
ip = get_ipython()  # noqa: F821  (the notebook kernel)
try:
    import einops  # noqa: F401
except ImportError:
    ip.system(f"{sys.executable} -m pip install -q einops")
session = "scripts/kaggle_lr_session.py" if list(g["MODELS"]) == ["lrcheck"] else "scripts/kaggle_session.py"
ip.system(f"cd {REPO} && {sys.executable} {session} --input {INP} --cells {cells} "
          f"--models {' '.join(g['MODELS'])} --datasets {' '.join(g['DATASETS'])} "
          f"--seeds {' '.join(map(str, g['SEEDS']))} --workers {g['WORKERS']} --hours {g['HOURS']}")
code = ip.user_ns.get("_exit_code", 0)
print("session exit code", code, "(0: every step passed; otherwise see KANIT_KONTROLU_BASARISIZ.txt)")
if code == 3:  # nothing was trained: fail the version so that Kaggle shows it (nothing is lost)
    raise RuntimeError("the session stopped before training; see the log above and KANIT_KONTROLU_BASARISIZ.txt")
