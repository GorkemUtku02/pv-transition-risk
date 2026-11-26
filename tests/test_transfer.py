"""Transfer (decision 10): DHI-free source frame, same window columns as a target without DHI, applied runs."""
import numpy as np
import pytest
from tests.conftest import CAP, synthetic

from pvtr import transfer as tr
from pvtr.deep import windows
from pvtr.prepare import prepare


def _frames():
    src = prepare(synthetic(days=50, seed=0), CAP)
    src["DHI"] = 0.3 * src["TSI"]  # a DKASC-like frame with DHI
    tgt = prepare(synthetic(days=50, seed=1), CAP)  # a State-Grid-like frame without DHI
    return src, tgt


def test_without_dhi_gives_the_target_columns_and_keeps_attrs():
    src, tgt = _frames()
    assert "dhi" in windows.build(src).columns
    nodhi = tr.without_dhi(src)
    assert "DHI" not in nodhi and nodhi.attrs == src.attrs and "DHI" in src  # the original is untouched
    assert windows.build(nodhi).columns == windows.build(tgt).columns


def test_plan_names_and_targets():
    assert tr.MODELS == ("trgnet-l0.1", "trgnet-l0", "xlstm", "mamba", "timexer")
    assert [tr.target_name(t) for t in tr.TARGETS] == ["sg1-transfer", "sg2-transfer", "sg6-transfer"]


torch = pytest.importorskip("torch")


def test_apply_run_writes_a_verified_run_without_test_labels(tmp_path):
    from pvtr.deep import runner

    src, tgt = _frames()
    nodhi = tr.without_dhi(src)
    data = windows.build(nodhi)
    cache = tmp_path / "cache.npz"
    runner.save_cache(data, cache)
    run_dir, weights = tmp_path / "src" / "timexer" / "seed0", tmp_path / "w.pt"
    tr.run_task(dict(dataset="syn-nodhi", model="timexer", seed=0, cache=str(cache), out=str(run_dir),
                     weights=str(weights), tb=str(tmp_path / "tb"), device="cpu", threads=1, inputs=[],
                     runs_per_gpu=1, train=dict(max_epochs=1, patience=1, limit_batches=2, batch_size=16)))
    out = tmp_path / "tgt" / "timexer" / "seed0"
    s = tr.apply_run(run_dir, weights, data.columns, tgt, "syn", out, [], "cpu", irradiance={"raw column": "x"})
    assert runner.run_status(out) == (True, "ok") and s["transfer"] is True and s["dataset"] == "syn-transfer"
    assert s["source run"] == f"{tr.SOURCE}/timexer/seed0"  # a portable name, not a machine path
    assert s["irradiance input"] == {"raw column": "x"}
    test = np.load(out / runner.TEST_FILE)
    assert set(test.files) == {"row", "time", "forecast", "horizons"}
    assert np.isfinite(np.load(out / "val_predictions.npz")["forecast"]).all()
    with pytest.raises(ValueError):  # a target with other columns is refused (here: the frame with DHI)
        tr.apply_run(run_dir, weights, data.columns, src, "syn", tmp_path / "bad", [], "cpu")


def _sg_file(tmp_path, site=9):
    """A small file in the layout of the original State Grid files (site 2's misspelt column included)."""
    pytest.importorskip("openpyxl")
    import pandas as pd

    t = pd.date_range("2020-06-01", periods=4 * 96, freq="15min")
    rng = np.random.default_rng(3)
    day = np.clip(np.sin(np.pi * ((t.hour + t.minute / 60 - 6) / 12)), 0, None)
    raw = pd.DataFrame({"Time(year-month-day h:m:s)": t,
                        "Total solar irradiance (W/m2)": np.round(900 * day + rng.uniform(0, 5, len(t)), 1),
                        "Direct normal irradiance (W/m2)": np.round(700 * day, 1),
                        "Global horicontal irradiance (W/m2)": np.round(150 * day + 20 * day ** 0.5, 1),
                        "Air temperature  (°C) ": rng.uniform(10, 30, len(t)).round(1),
                        "Atmosphere (hpa)": 900.0, "Relative humidity (%)": 40.0,
                        "Power (MW)": np.round(9 * day, 2)})
    raw.iloc[5, 1] = -99  # a missing-value code
    raw.to_excel(tmp_path / f"Solar station site {site} (Nominal capacity-10MW).xlsx", index=False)
    return raw


def test_irradiance_source_is_the_total_solar_irradiance_column(tmp_path):
    from pvtr.data import load_state_grid

    raw = _sg_file(tmp_path)
    df, cap = load_state_grid(9, tmp_path)
    assert cap == 10.0
    tsi = raw.set_index("Time(year-month-day h:m:s)")["Total solar irradiance (W/m2)"].mask(lambda s: s <= -90)
    assert np.allclose(df["TSI"].reindex(tsi.index).dropna(), tsi.dropna())  # the loader takes TSI from that column
    rec = tr.irradiance_source("sg9", df, tmp_path)
    assert rec["raw column"] == "Total solar irradiance (W/m2)" and rec["rows compared"] == len(raw) - 1
    wrong = df.copy()
    wrong["TSI"] = raw.set_index("Time(year-month-day h:m:s)")["Global horicontal irradiance (W/m2)"]
    with pytest.raises(ValueError):  # a TSI taken from another column is refused
        tr.irradiance_source("sg9", wrong, tmp_path)
