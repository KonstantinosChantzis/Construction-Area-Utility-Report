# Construction Area Utility Report

[English](#construction-area-utility-report) | [Deutsch](#deutsch)

Automatic utility check for construction areas with Python: **construction area (request) → utility lines (power, gas, telecom, district heating) → protection distances per network → status per line (inside / within protection distance / nearby) → PDF plan and Excel list per request**.

![Overview: 3 construction areas and 23 utility lines](images/01_uebersicht_baufelder_leitungen.png)

---

## Key results

| | |
|---|---|
| Requests (construction areas) | 3: house connection pit 24 m², excavation pit 600 m², cable trench 96 m² |
| Utility lines checked | 23 (power, gas, telecom, district heating – fictitious operators) |
| Lines reported | **29** in total (a line can be reported for several requests) |
| Inside the construction area | 18 lines, 359.2 m of line inside the areas |
| Within protection distance | 3 (e.g. high-pressure gas exactly 4.00 m from BF-02, protection distance 4.0 m) |
| Nearby (search radius 5 m) | 8 |
| BF-01 / BF-02 / BF-03 | 7 / 16 / 6 lines reported (3 / 14 / 1 inside) |
| Output per request | PDF plan A4 landscape + Excel sheet; all lines in Excel, CSV and GeoPackage |

**Interpretation:** the large excavation pit at the crossing (BF-02) touches almost every utility in the street – 14 lines run through it, so hand excavation and briefings by several operators are needed. The small house connection pit (BF-01) has 3 lines inside and a copper cable only 0.22 m away. The cable trench (BF-03) crosses one low-voltage service cable and runs 0.30 m next to a fibre duct – exactly at the protection distance.

![Plan of BF-02 as in the PDF](images/02_lageplan_BF-02.png)

![Reported lines per request and status](images/03_leitungen_je_anfrage.png)

---

## Workflow

| Step | Content |
|---|---|
| 1. Input | Construction areas (polygons with request number, client, start date), utility lines (network, voltage/pressure, operator, dimension, depth), table of protection distances per network |
| 2. Check | For each area and line: intersection length inside the area, smallest distance to the area, comparison with the protection distance and a search radius of 5 m |
| 3. Status | *inside* → hand excavation, protection, operator briefing; *within protection distance* → hand excavation; *nearby* → check position on site (trial hole) |
| 4. Output | One PDF plan per request (plan with lines, search radius, north arrow, table, notes), Excel (key figures, detail, one sheet per request), CSV, GeoPackage (reported lines, search areas, construction areas) |
| 5. Tests | 3 pytest tests with built-in cases (inside, at protection distance, nearby, outside, missing distance) |

## Limitations

- All data are **fictitious** (EPSG:25832, area of Essen): no real lines and no real operators. There are no open data for utility lines; for real use the plans from the operators are loaded instead of `data/baufeld_leitungen_test.gpkg`.
- Protection distances are **example values** for planning, not values from standards. Before construction the current information from the operators always applies.
- Water lines are not part of this project.

---

## Repository structure

```
Construction-Area-Utility-Report/
├── data/
│   ├── baufeld_leitungen_test.gpkg   # 3 construction areas, 23 lines (fictitious)
│   └── schutzabstaende.csv           # protection distance per network
├── scripts/
│   ├── make_testdata.py              # creates the test data
│   └── leitungsauskunft.py           # check, PDF, Excel, CSV, GeoPackage, images
├── results/
│   ├── Leitungsauskunft_BF-01.pdf    # one PDF plan per request
│   ├── Leitungsauskunft_BF-02.pdf
│   ├── Leitungsauskunft_BF-03.pdf
│   ├── leitungsauskunft.xlsx         # key figures, detail, one sheet per request
│   ├── leitungsauskunft.csv
│   ├── kennzahlen.csv
│   └── leitungsauskunft.gpkg
├── images/
├── tests/
│   └── test_leitungsauskunft.py
├── requirements.txt
├── LICENSE
└── README.md
```

**Run:**
```
pip install -r requirements.txt
python scripts/make_testdata.py
python scripts/leitungsauskunft.py
pytest tests
```

## Tools

Python · GeoPandas · Shapely · pandas · Matplotlib (PDF) · openpyxl · GeoPackage · pytest

## Data sources

Fictitious test data created with `scripts/make_testdata.py` (no real utility data).

## License

MIT License – see [LICENSE](LICENSE)

---
---

# Deutsch

[English](#construction-area-utility-report) | [Deutsch](#deutsch)

Automatische Leitungsauskunft für Baufelder mit Python: **Baufeld (Anfrage) → Leitungen (Strom, Gas, Telekom, Fernwärme) → Schutzabstände je Netz → Status je Leitung (im Baufeld / im Schutzabstand / in der Nähe) → PDF-Plan und Excel-Liste je Anfrage**.

![Übersicht: 3 Baufelder und 23 Leitungen](images/01_uebersicht_baufelder_leitungen.png)

---

## Wichtigste Ergebnisse

| | |
|---|---|
| Anfragen (Baufelder) | 3: Hausanschluss-Grube 24 m², Baugrube 600 m², Kabelgraben 96 m² |
| Geprüfte Leitungen | 23 (Strom, Gas, Telekom, Fernwärme – fiktive Betreiber) |
| Gemeldete Leitungen | **29** insgesamt (eine Leitung kann für mehrere Anfragen gemeldet werden) |
| Im Baufeld | 18 Leitungen, 359,2 m Leitung innerhalb der Baufelder |
| Im Schutzabstand | 3 (z. B. Hochdruck-Gas genau 4,00 m von BF-02, Schutzabstand 4,0 m) |
| In der Nähe (Suchradius 5 m) | 8 |
| BF-01 / BF-02 / BF-03 | 7 / 16 / 6 Leitungen gemeldet (3 / 14 / 1 im Baufeld) |
| Ergebnis je Anfrage | PDF-Plan A4 quer + Excel-Blatt; alle Leitungen in Excel, CSV und GeoPackage |

**Bewertung:** Die große Baugrube an der Kreuzung (BF-02) betrifft fast alle Leitungen in der Straße – 14 Leitungen laufen hindurch, deshalb sind Handschachtung und Einweisungen durch mehrere Betreiber nötig. Die kleine Hausanschluss-Grube (BF-01) hat 3 Leitungen im Baufeld und ein Kupferkabel nur 0,22 m entfernt. Der Kabelgraben (BF-03) kreuzt ein Niederspannungs-Anschlusskabel und läuft 0,30 m neben einem Glasfaser-Rohr – genau am Schutzabstand.

![Lageplan BF-02 wie im PDF](images/02_lageplan_BF-02.png)

![Gemeldete Leitungen je Anfrage und Status](images/03_leitungen_je_anfrage.png)

---

## Ablauf

| Schritt | Inhalt |
|---|---|
| 1. Eingabe | Baufelder (Polygone mit Anfrage-Nr., Auftraggeber, Baubeginn), Leitungen (Netz, Spannung/Druck, Betreiber, Dimension, Tiefe), Tabelle der Schutzabstände je Netz |
| 2. Prüfung | Für jedes Baufeld und jede Leitung: Länge im Baufeld, kleinster Abstand zum Baufeld, Vergleich mit Schutzabstand und Suchradius 5 m |
| 3. Status | *im Baufeld* → Handschachtung, Sicherung, Einweisung durch den Betreiber; *im Schutzabstand* → Handschachtung; *in der Nähe* → Lage vor Ort prüfen (Suchschlitz) |
| 4. Ausgabe | Ein PDF-Plan je Anfrage (Lageplan mit Leitungen, Suchradius, Nordpfeil, Tabelle, Hinweise), Excel (Kennzahlen, Detail, ein Blatt je Anfrage), CSV, GeoPackage (gemeldete Leitungen, Suchbereiche, Baufelder) |
| 5. Tests | 3 pytest-Tests mit eingebauten Fällen (im Baufeld, am Schutzabstand, in der Nähe, außerhalb, fehlender Abstand) |

## Grenzen

- Alle Daten sind **fiktiv** (EPSG:25832, Raum Essen): keine echten Leitungen und keine echten Betreiber. Für Leitungen gibt es keine offenen Daten; im echten Einsatz werden statt `data/baufeld_leitungen_test.gpkg` die Pläne der Betreiber geladen.
- Die Schutzabstände sind **Beispielwerte** für die Planung, keine Normwerte. Vor Baubeginn gelten immer die aktuellen Auskünfte der Betreiber.
- Wasserleitungen sind nicht Teil dieses Projekts.

**Ausführen:**
```
pip install -r requirements.txt
python scripts/make_testdata.py
python scripts/leitungsauskunft.py
pytest tests
```

## Werkzeuge

Python · GeoPandas · Shapely · pandas · Matplotlib (PDF) · openpyxl · GeoPackage · pytest

## Datenquellen

Fiktive Testdaten, erzeugt mit `scripts/make_testdata.py` (keine echten Leitungsdaten).

## Lizenz

MIT-Lizenz – siehe [LICENSE](LICENSE)
