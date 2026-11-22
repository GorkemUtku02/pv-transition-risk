"""Fixed settings. Change them here, not inside the modules."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # repository root

SLOTS_PER_DAY = 96  # 15-min resolution
HORIZONS = {"15 min": 1, "1 h": 4, "4 h": 16}  # steps of 15 min
RISK_HORIZONS = {"1 h": 4, "4 h": 16}  # at 15 min the regime label overlaps the inputs (see README)
ABS_THRESHOLDS = (0.05, 0.10)  # std of the clear-sky index over 60 min: stable | variable | highly variable
SENSITIVITY_THRESHOLDS = [(0.04, 0.08), (0.05, 0.10), (0.06, 0.12)]
VAR_WINDOW = 4  # 60 min trailing window
STICKY_STEPS = 2  # a new regime counts only after 30 min
DAY_FRACTION = 0.02  # daytime = clear-sky power above 2% of capacity
MAX_POWER_FRACTION = 1.3  # power above 130% of capacity is treated as a measurement error
TRAIN_FRAC, VAL_FRAC = 0.7, 0.1

DKASC_ARRAY = "78_DKA_M11_3_Phase_Active_Power"
DKASC_WEATHER = "101_DKA_WeatherStation_"


def data_dir() -> Path:
    """Folder with dkasc_kesit_2019.csv.gz and dkasc_kesit_2020.csv.gz (env PVTR_DATA_DIR; default data/raw in the
    repository, which git ignores). Sources and checksums: docs/data-sources.md."""
    return Path(os.environ.get("PVTR_DATA_DIR", str(ROOT / "data" / "raw")))


def sg_dir() -> Path:
    """Folder with the State Grid 'Solar station site N (Nominal capacity-XMW).xlsx' files (env PVTR_SG_DIR)."""
    return Path(os.environ.get("PVTR_SG_DIR", str(data_dir() / "solar_stations")))
