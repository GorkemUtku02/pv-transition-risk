import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import data, prepare  # noqa: E402

DATASETS = ["dkasc", "sg1", "sg2", "sg6"]


def load_prepared(name: str, threshold_mode: str = "absolute", threshold_values=None):
    if name == "dkasc":
        return prepare.prepare(data.load_dkasc(), None, threshold_mode, threshold_values)
    if name.startswith("sg"):
        df, cap = data.load_state_grid(int(name[2:]))
        return prepare.prepare(df, cap, threshold_mode, threshold_values)
    raise ValueError(f"unknown dataset {name!r}; choose from {DATASETS}")
