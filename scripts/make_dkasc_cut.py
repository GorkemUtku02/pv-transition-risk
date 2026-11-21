"""Cut the yearly DKASC Alice Springs CSV (all arrays, ~200 MB) down to array power and weather columns.
Usage: python scripts/make_dkasc_cut.py Alice_Springs_2019.csv data/raw/dkasc_kesit_2019.csv.gz"""
import sys

import pandas as pd

WEATHER = ["Temperature", "Humidity", "Global_Horizontal", "Diffuse_Horizontal", "Global_Tilted", "Rainfall"]


def keep(c: str) -> bool:
    if c == "timestamp":
        return True
    if "WeatherStation" in c:
        return any(k in c for k in WEATHER)
    return c.endswith("_Active_Power") and "MasterMeter" not in c and "Archived" not in c


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    df = pd.read_csv(sys.argv[1], usecols=keep)
    df.to_csv(sys.argv[2], index=False, float_format="%.4f", compression="gzip")
    print(df.shape)
