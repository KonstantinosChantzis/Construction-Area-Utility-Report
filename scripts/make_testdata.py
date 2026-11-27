"""Erzeugt fiktive Testdaten (EPSG:25832, Raum Essen): 3 Baufelder (Anfragen),
23 Leitungen (Strom, Gas, Telekom, Fernwärme) und eine Tabelle mit Schutzabständen.
Alle Daten sind erfunden – keine echten Leitungen, keine echten Betreiber."""
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString, Polygon, box

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
X0, Y0 = 366000.0, 5702000.0
CRS = "EPSG:25832"


def p(x, y):
    return (X0 + x, Y0 + y)


def line(*pts):
    return LineString([p(x, y) for x, y in pts])


def main():
    DATA.mkdir(exist_ok=True)
    # Straßen: Hauptstraße West-Ost (y 0..20), Nebenstraße Süd-Nord (x 140..156)
    baufelder = gpd.GeoDataFrame(
        {"anfrage": ["BF-01", "BF-02", "BF-03"],
         "bezeichnung": ["Hausanschluss-Grube Hauptstraße 12", "Baugrube Schacht Hauptstraße/Nebenstraße",
                         "Kabelgraben Nebenstraße"],
         "auftraggeber": ["Tiefbau Muster GmbH (fiktiv)"] * 3,
         "baubeginn": ["2027-02-01", "2027-03-15", "2027-04-01"]},
        geometry=[box(*p(40, 3), *p(46, 7)),
                  box(*p(132, 2), *p(162, 22)),
                  Polygon([p(149.0, 30), p(150.2, 30), p(150.2, 110), p(149.0, 110)])],
        crs=CRS)

    rows = [
        # (id, sparte, netz, betreiber, dimension, tiefe_m, geometrie)
        ("S-NS-01", "Strom", "Niederspannung", "Stadtnetz Strom (fiktiv)", "NAYY 4x150", 0.7,
         line((0, 4.2), (90, 4.6), (200, 5.0))),
        ("S-NS-02", "Strom", "Niederspannung", "Stadtnetz Strom (fiktiv)", "NAYY 4x95", 0.7,
         line((0, 16.5), (200, 17.0))),
        ("S-NS-03", "Strom", "Niederspannung", "Stadtnetz Strom (fiktiv)", "NAYY 4x35", 0.6,
         line((43, 4.4), (43, -6))),
        ("S-MS-01", "Strom", "Mittelspannung", "Stadtnetz Strom (fiktiv)", "NA2XS2Y 3x1x150", 0.9,
         line((0, 9.0), (130, 9.2), (200, 9.5))),
        ("S-MS-02", "Strom", "Mittelspannung", "Stadtnetz Strom (fiktiv)", "NA2XS2Y 3x1x240", 0.9,
         line((152.5, -20), (152.5, 130))),
        ("S-BEL-01", "Strom", "Straßenbeleuchtung", "Stadtnetz Strom (fiktiv)", "NYY 4x10", 0.6,
         line((0, 19.2), (200, 19.6))),
        ("G-ND-01", "Gas", "Niederdruck", "Gasnetz Ruhr (fiktiv)", "PE 110", 1.0,
         line((0, 12.0), (200, 12.4))),
        ("G-ND-02", "Gas", "Niederdruck", "Gasnetz Ruhr (fiktiv)", "PE 63", 1.0,
         line((48, 12.1), (48, 30))),
        ("G-MD-01", "Gas", "Mitteldruck", "Gasnetz Ruhr (fiktiv)", "PE 160", 1.2,
         line((144.0, -20), (144.0, 130))),
        ("G-HD-01", "Gas", "Hochdruck", "Gasnetz Ruhr (fiktiv)", "St 200", 1.5,
         line((0, -2.0), (200, -2.0))),
        ("T-01", "Telekom", "Kupfer", "TeleNet (fiktiv)", "A-2Y(L)2Y 50x2", 0.6,
         line((0, 6.8), (200, 7.2))),
        ("T-02", "Telekom", "Glasfaser", "Glasfaser Ruhr (fiktiv)", "Mikrorohr 7x10", 0.6,
         line((0, 2.5), (200, 2.9))),
        ("T-03", "Telekom", "Glasfaser", "Glasfaser Ruhr (fiktiv)", "Mikrorohr 12x7", 0.6,
         line((147.0, -20), (147.0, 130))),
        ("T-04", "Telekom", "Glasfaser", "Glasfaser Ruhr (fiktiv)", "Mikrorohr 7x10", 0.6,
         line((150.5, 22.6), (150.5, 130))),
        ("T-05", "Telekom", "Kupfer", "TeleNet (fiktiv)", "A-2Y(L)2Y 20x2", 0.6,
         line((46.2, 7.1), (46.2, 30))),
        ("F-01", "Fernwärme", "Vorlauf", "Wärme Essen (fiktiv)", "KMR DN 150", 1.1,
         line((0, 14.0), (200, 14.4))),
        ("F-02", "Fernwärme", "Rücklauf", "Wärme Essen (fiktiv)", "KMR DN 150", 1.1,
         line((0, 14.8), (200, 15.2))),
        ("F-03", "Fernwärme", "Vorlauf", "Wärme Essen (fiktiv)", "KMR DN 80", 1.0,
         line((158.0, 14.5), (158.0, 130))),
        ("F-04", "Fernwärme", "Rücklauf", "Wärme Essen (fiktiv)", "KMR DN 80", 1.0,
         line((159.0, 14.9), (159.0, 130))),
        ("S-NS-04", "Strom", "Niederspannung", "Stadtnetz Strom (fiktiv)", "NAYY 4x50", 0.7,
         line((154.5, 40), (154.5, 130))),
        ("T-06", "Telekom", "Glasfaser", "Glasfaser Ruhr (fiktiv)", "Mikrorohr 7x10", 0.6,
         line((0, 40), (100, 40))),
        ("S-NS-05", "Strom", "Niederspannung", "Stadtnetz Strom (fiktiv)", "NAYY 4x35", 0.6,
         line((140, 70), (165, 70))),
        ("G-ND-03", "Gas", "Niederdruck", "Gasnetz Ruhr (fiktiv)", "PE 63", 1.0,
         line((60, 30), (60, 60))),
    ]
    leitungen = gpd.GeoDataFrame(
        [r[:6] for r in rows], columns=["leitung_id", "sparte", "netz", "betreiber", "dimension", "tiefe_m"],
        geometry=[r[6] for r in rows], crs=CRS)

    # Schutzabstände (Beispielwerte für die Planung, keine Normwerte)
    abst = pd.DataFrame([
        ("Strom", "Niederspannung", 0.5), ("Strom", "Straßenbeleuchtung", 0.5),
        ("Strom", "Mittelspannung", 1.0), ("Gas", "Niederdruck", 1.0), ("Gas", "Mitteldruck", 1.0),
        ("Gas", "Hochdruck", 4.0), ("Telekom", "Kupfer", 0.3), ("Telekom", "Glasfaser", 0.3),
        ("Fernwärme", "Vorlauf", 1.0), ("Fernwärme", "Rücklauf", 1.0)],
        columns=["sparte", "netz", "schutzabstand_m"])

    gpkg = DATA / "baufeld_leitungen_test.gpkg"
    if gpkg.exists():
        gpkg.unlink()
    baufelder.to_file(gpkg, layer="baufelder", driver="GPKG")
    leitungen.to_file(gpkg, layer="leitungen", driver="GPKG")
    abst.to_csv(DATA / "schutzabstaende.csv", sep=";", index=False)
    print(f"{len(baufelder)} Baufelder, {len(leitungen)} Leitungen, {len(abst)} Schutzabstände")


if __name__ == "__main__":
    main()
