import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import config, data, prepare  # noqa: E402
from pvtr.provenance import write_manifest  # noqa: E402,F401  (re-exported for the run scripts)

DATASETS = ["dkasc", "sg1", "sg2", "sg6"]
# Regime-threshold protocols. dkasc-locked is the main one: the 50th / 75th percentiles of the DKASC training
# split, applied unchanged to every dataset, so no State Grid value enters a threshold.
PROTOCOLS = ["dkasc-locked", "percentile", "absolute"]
_locked = None


def dkasc_locked_thresholds():
    """(lo, hi) = 50th / 75th percentile of daytime std_k on the DKASC TRAINING split."""
    global _locked
    if _locked is None:
        ref = load_prepared("dkasc", "percentile")
        _locked = (ref.attrs["lo"], ref.attrs["hi"])
    return _locked


def load_protocol(name: str, protocol: str):
    """dkasc-locked (main), percentile (each dataset's own training split: replication check) or
    absolute (common 0.05 / 0.10, chosen after seeing State Grid: sensitivity only)."""
    if protocol == "dkasc-locked":
        return load_prepared(name, "absolute", dkasc_locked_thresholds())
    if protocol in ("percentile", "absolute"):
        return load_prepared(name, protocol)
    raise ValueError(f"unknown protocol {protocol!r}; choose from {PROTOCOLS}")


def input_files(name: str) -> list:
    """Data files a dataset is read from; their SHA-256 goes into each result's .meta.json."""
    if name == "dkasc":
        return [config.data_dir() / f"dkasc_kesit_{y}.csv.gz" for y in (2019, 2020)]
    if name.startswith("sg"):
        return [data.find_state_grid(int(name[2:]))]
    raise ValueError(f"unknown dataset {name!r}; choose from {DATASETS}")


def inputs_for(names, protocol: str) -> list:
    """Input files behind a run. dkasc-locked thresholds come from DKASC, so DKASC is always an input then."""
    names = list(names)
    if protocol == "dkasc-locked" and "dkasc" not in names:
        names = ["dkasc", *names]
    return [p for n in names for p in input_files(n)]


def load_prepared(name: str, threshold_mode: str = "absolute", threshold_values=None):
    if name == "dkasc":
        return prepare.prepare(data.load_dkasc(), None, threshold_mode, threshold_values)
    if name.startswith("sg"):
        df, cap = data.load_state_grid(int(name[2:]))
        return prepare.prepare(df, cap, threshold_mode, threshold_values)
    raise ValueError(f"unknown dataset {name!r}; choose from {DATASETS}")
