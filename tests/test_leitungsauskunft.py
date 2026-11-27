"""Tests der Prüflogik mit eingebauten Fällen: pytest tests/"""
import importlib.util
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString, box

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("la", ROOT / "scripts" / "leitungsauskunft.py")
la = importlib.util.module_from_spec(spec)
spec.loader.exec_module(la)

BF = box(0, 0, 10, 10)


def test_classify_cases():
    assert la.classify(LineString([(-5, 5), (15, 5)]), BF, 0.5)[:2] == ("im Baufeld", 10.0)
    st, _l, d = la.classify(LineString([(-5, 10.3), (15, 10.3)]), BF, 0.5)
    assert st == "im Schutzabstand" and round(d, 2) == 0.3
    assert la.classify(LineString([(-5, 13), (15, 13)]), BF, 0.5)[0] == "in der Nähe"
    assert la.classify(LineString([(-5, 20), (15, 20)]), BF, 0.5)[0] is None


def test_testdata_result():
    gpkg = ROOT / "data" / "baufeld_leitungen_test.gpkg"
    bf = gpd.read_file(gpkg, layer="baufelder")
    lt = gpd.read_file(gpkg, layer="leitungen")
    ab = pd.read_csv(ROOT / "data" / "schutzabstaende.csv", sep=";")
    det = la.auskunft(bf, lt, ab)
    kp = la.kennzahlen(bf, det).set_index("anfrage")
    assert len(det) == 29
    assert kp.loc["BF-01", ["im_baufeld", "im_schutzabstand", "in_der_naehe"]].tolist() == [3, 1, 3]
    assert kp.loc["BF-02", ["im_baufeld", "im_schutzabstand", "in_der_naehe"]].tolist() == [14, 1, 1]
    assert kp.loc["BF-03", ["im_baufeld", "im_schutzabstand", "in_der_naehe"]].tolist() == [1, 1, 4]
    assert round(kp.loc["BF-02", "laenge_im_baufeld_m"], 1) == 344.6
    # Hochdruck-Gas genau am Schutzabstand 4,0 m von BF-02
    hd = det[(det.anfrage == "BF-02") & (det.leitung_id == "G-HD-01")].iloc[0]
    assert hd.status == "im Schutzabstand" and hd.min_abstand_m == 4.0


def test_missing_distance_raises():
    lt = gpd.GeoDataFrame({"leitung_id": ["X"], "sparte": ["Wasser"], "netz": ["?"], "betreiber": ["-"],
                           "dimension": ["-"], "tiefe_m": [1.0]}, geometry=[LineString([(0, 0), (1, 1)])])
    ab = pd.DataFrame({"sparte": ["Strom"], "netz": ["Niederspannung"], "schutzabstand_m": [0.5]})
    try:
        la.auskunft(gpd.GeoDataFrame({"anfrage": ["A"]}, geometry=[BF]), lt, ab)
    except ValueError as exc:
        assert "X" in str(exc)
    else:
        raise AssertionError("ValueError erwartet")
