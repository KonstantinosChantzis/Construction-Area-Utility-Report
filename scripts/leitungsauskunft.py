"""Baufeld-Leitungsauskunft: prüft für jedes Baufeld (Anfrage), welche Leitungen
(Strom, Gas, Telekom, Fernwärme) im Baufeld, im Schutzabstand oder in der Nähe liegen.

Ergebnis je Anfrage: Liste der betroffenen Leitungen mit Länge im Baufeld,
kleinstem Abstand und Hinweis, ein PDF-Plan (A4 quer) und eine gemeinsame
Excel-Datei, CSV und GeoPackage.

Aufruf:  python scripts/leitungsauskunft.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
import pandas as pd
from shapely.geometry import Point, box

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RES = ROOT / "results"
IMG = ROOT / "images"
SUCHRADIUS = 5.0          # Leitungen bis 5 m um das Baufeld werden als "in der Nähe" gemeldet
COLORS = {"Strom": "#d4ac0d", "Gas": "#e67e22", "Telekom": "#7f8c8d", "Fernwärme": "#c0392b"}
STATUS = ["im Baufeld", "im Schutzabstand", "in der Nähe"]
HINWEIS = {
    "im Baufeld": "Leitung liegt im Baufeld: Handschachtung, Sicherung, Einweisung durch den Betreiber",
    "im Schutzabstand": "Schutzabstand unterschritten: Handschachtung, Abstand vor Ort festlegen",
    "in der Nähe": "Lage vor Ort prüfen (Suchschlitz), Abstand einhalten",
}


def classify(line, baufeld, abstand, suchradius=SUCHRADIUS):
    """Status einer Leitung zum Baufeld.

    Rückgabe: (status oder None, Länge im Baufeld in m, kleinster Abstand in m)
    - "im Baufeld": Leitung schneidet das Baufeld
    - "im Schutzabstand": Abstand zum Baufeld <= Schutzabstand der Sparte
    - "in der Nähe": Abstand <= Suchradius
    """
    dist = line.distance(baufeld)
    inside = line.intersection(baufeld).length
    if line.intersects(baufeld) and inside > 0:
        return "im Baufeld", inside, 0.0
    if dist <= abstand:
        return "im Schutzabstand", 0.0, dist
    if dist <= suchradius:
        return "in der Nähe", 0.0, dist
    return None, 0.0, dist


def auskunft(baufelder, leitungen, abstaende, suchradius=SUCHRADIUS):
    """Tabelle aller gemeldeten Leitungen je Anfrage."""
    lt = leitungen.merge(abstaende, on=["sparte", "netz"], how="left")
    missing = lt[lt["schutzabstand_m"].isna()]
    if len(missing):
        raise ValueError("Kein Schutzabstand für: " + ", ".join(missing["leitung_id"]))
    rows = []
    for _, bf in baufelder.iterrows():
        for _, ln in lt.iterrows():
            status, inside, dist = classify(ln.geometry, bf.geometry, ln["schutzabstand_m"], suchradius)
            if status is None:
                continue
            rows.append({
                "anfrage": bf["anfrage"], "leitung_id": ln["leitung_id"], "sparte": ln["sparte"],
                "netz": ln["netz"], "betreiber": ln["betreiber"], "dimension": ln["dimension"],
                "tiefe_m": ln["tiefe_m"], "schutzabstand_m": ln["schutzabstand_m"], "status": status,
                "laenge_im_baufeld_m": round(inside, 2), "min_abstand_m": round(dist, 2),
                "hinweis": HINWEIS[status],
            })
    det = pd.DataFrame(rows)
    order = {s: i for i, s in enumerate(STATUS)}
    det["_o"] = det["status"].map(order)
    det = det.sort_values(["anfrage", "_o", "min_abstand_m", "leitung_id"]).drop(columns="_o")
    return det.reset_index(drop=True)


def kennzahlen(baufelder, det):
    rows = []
    for _, bf in baufelder.iterrows():
        d = det[det["anfrage"] == bf["anfrage"]]
        rows.append({
            "anfrage": bf["anfrage"], "bezeichnung": bf["bezeichnung"],
            "flaeche_m2": round(bf.geometry.area, 1),
            "leitungen_gemeldet": len(d),
            "im_baufeld": int((d["status"] == "im Baufeld").sum()),
            "im_schutzabstand": int((d["status"] == "im Schutzabstand").sum()),
            "in_der_naehe": int((d["status"] == "in der Nähe").sum()),
            "laenge_im_baufeld_m": round(d["laenge_im_baufeld_m"].sum(), 2),
            "sparten": ", ".join(sorted(d["sparte"].unique())),
            "betreiber": len(d["betreiber"].unique()),
        })
    return pd.DataFrame(rows)


def plot_plan(ax, bf, leitungen, det, suchradius=SUCHRADIUS, margin=14.0):
    """Lageplan eines Baufelds mit Leitungen, Schutzstreifen und Beschriftung."""
    g = bf.geometry
    minx, miny, maxx, maxy = g.bounds
    span = max(maxx - minx, maxy - miny) / 2 + margin
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    ax.set_xlim(cx - span, cx + span)
    ax.set_ylim(cy - span, cy + span)
    gpd.GeoSeries([g.buffer(suchradius)]).plot(ax=ax, facecolor="none", edgecolor="#2e86c1",
                                               linestyle=":", linewidth=1)
    gpd.GeoSeries([g]).plot(ax=ax, facecolor="#aed6f1", edgecolor="#1f3864", linewidth=2, alpha=.6)
    hit = set(det["leitung_id"])
    for _, ln in leitungen.iterrows():
        on = ln["leitung_id"] in hit
        ax.plot(*ln.geometry.xy, color=COLORS[ln["sparte"]], linewidth=2.6 if on else 1.0,
                alpha=1 if on else .35)
    view = box(cx - span, cy - span, cx + span, cy + span)
    for i, r in enumerate(det.itertuples()):
        geom = leitungen.loc[leitungen["leitung_id"] == r.leitung_id, "geometry"].iloc[0].intersection(view)
        x0, y0, x1, y1 = geom.bounds
        step = span * 0.16
        if x1 - x0 >= y1 - y0:      # eher waagerecht: Beschriftung links, versetzt
            px = x0 + span * 0.04 + (i % 3) * step
            pt = geom.interpolate(geom.project(Point(px, (y0 + y1) / 2)))
            ax.annotate(r.leitung_id, (pt.x, pt.y), xytext=(0, 2), textcoords="offset points", fontsize=6.5,
                        va="bottom", bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=.85))
        else:                        # eher senkrecht: Beschriftung oben, gedreht
            py = y1 - span * 0.04 - (i % 3) * step
            pt = geom.interpolate(geom.project(Point((x0 + x1) / 2, py)))
            ax.annotate(r.leitung_id, (pt.x, pt.y), xytext=(2, 0), textcoords="offset points", fontsize=6.5,
                        rotation=90, va="top", bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=.85))
    ax.set_aspect("equal")
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.text(0.02, 0.02, f"Maßstab ca. 1:{int(round(span * 2 * 1000 / 180, -1))} (A4)  ·  EPSG:25832",
            transform=ax.transAxes, fontsize=7, color="#555555")
    ax.annotate("N", xy=(0.95, 0.95), xytext=(0.95, 0.86), xycoords="axes fraction", ha="center",
                fontsize=10, fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="black"))
    handles = [Patch(facecolor="#aed6f1", edgecolor="#1f3864", label="Baufeld"),
               Line2D([], [], color="#2e86c1", linestyle=":", label=f"Suchradius {suchradius:.0f} m")]
    handles += [Line2D([], [], color=c, linewidth=2.6, label=s) for s, c in COLORS.items()]
    ax.legend(handles=handles, loc="upper left", fontsize=7, framealpha=.9)


def write_pdf(path, bf, leitungen, det):
    """A4 quer: Kopf, Lageplan links, Tabelle rechts, Fußzeile."""
    with PdfPages(path) as pdf:
        fig = plt.figure(figsize=(11.69, 8.27))
        fig.text(0.04, 0.95, f"Leitungsauskunft {bf['anfrage']} – {bf['bezeichnung']}",
                 fontsize=15, fontweight="bold")
        fig.text(0.04, 0.92, f"Auftraggeber: {bf['auftraggeber']}  ·  Baubeginn: {bf['baubeginn']}  ·  "
                 f"Fläche Baufeld: {bf.geometry.area:.1f} m²  ·  gemeldet: {len(det)} Leitungen",
                 fontsize=9, color="#444444")
        ax = fig.add_axes([0.04, 0.09, 0.46, 0.8])
        plot_plan(ax, bf, leitungen, det)
        tx = fig.add_axes([0.53, 0.09, 0.44, 0.8])
        tx.axis("off")
        cells = [[r.leitung_id, r.sparte, r.netz, r.status, f"{r.laenge_im_baufeld_m:.1f}",
                  f"{r.min_abstand_m:.2f}", f"{r.schutzabstand_m:.1f}"] for r in det.itertuples()]
        if cells:
            t = tx.table(cellText=cells, colLabels=["Leitung", "Sparte", "Netz", "Status", "Länge im\nBaufeld m",
                                                    "Abstand\nm", "Schutz-\nabst. m"],
                         loc="upper left", cellLoc="left", colLoc="left",
                         colWidths=[0.13, 0.13, 0.19, 0.21, 0.12, 0.1, 0.1])
            t.auto_set_font_size(False)
            t.set_fontsize(7.5)
            t.scale(1, 1.5)
            for (r, _c), cell in t.get_celld().items():
                cell.set_edgecolor("#d5d8dc")
                if r == 0:
                    cell.set_facecolor("#1f3864")
                    cell.get_text().set_color("white")
                    cell.get_text().set_fontweight("bold")
                elif cells[r - 1][3] == "im Baufeld":
                    cell.set_facecolor("#fadbd8")
                elif cells[r - 1][3] == "im Schutzabstand":
                    cell.set_facecolor("#fdebd0")
        else:
            tx.text(0, 0.95, "Keine Leitungen im Baufeld oder im Suchradius.", fontsize=10)
        y = 0.97 - (len(cells) + 1) * 0.045 - 0.04
        tx.text(0, y, "Hinweise:", fontsize=9, fontweight="bold", transform=tx.transAxes)
        for i, s in enumerate(STATUS):
            tx.text(0, y - 0.05 * (i + 1), f"• {s}: {HINWEIS[s]}", fontsize=7.5, transform=tx.transAxes, wrap=True)
        fig.text(0.04, 0.035, "Fiktive Testdaten für ein Portfolio-Projekt. Schutzabstände sind Beispielwerte, "
                 "keine Normwerte. Vor Baubeginn immer die aktuellen Planauskünfte der Betreiber einholen.",
                 fontsize=7, color="#777777")
        pdf.savefig(fig)
        plt.close(fig)


def main():
    RES.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    gpkg = DATA / "baufeld_leitungen_test.gpkg"
    baufelder = gpd.read_file(gpkg, layer="baufelder")
    leitungen = gpd.read_file(gpkg, layer="leitungen")
    abst = pd.read_csv(DATA / "schutzabstaende.csv", sep=";")
    det = auskunft(baufelder, leitungen, abst)
    kp = kennzahlen(baufelder, det)

    # Excel, CSV
    with pd.ExcelWriter(RES / "leitungsauskunft.xlsx") as xw:
        kp.to_excel(xw, sheet_name="Kennzahlen", index=False)
        det.to_excel(xw, sheet_name="Detail", index=False)
        for a, d in det.groupby("anfrage"):
            d.to_excel(xw, sheet_name=a, index=False)
    det.to_csv(RES / "leitungsauskunft.csv", sep=";", decimal=",", index=False)
    kp.to_csv(RES / "kennzahlen.csv", sep=";", decimal=",", index=False)

    # GeoPackage: gemeldete Leitungen (Teilstück im Umkreis) und Suchbereiche
    out = RES / "leitungsauskunft.gpkg"
    if out.exists():
        out.unlink()
    feats = []
    for _, r in det.iterrows():
        bf = baufelder.loc[baufelder["anfrage"] == r["anfrage"], "geometry"].iloc[0]
        ln = leitungen.loc[leitungen["leitung_id"] == r["leitung_id"], "geometry"].iloc[0]
        feats.append(ln.intersection(bf.buffer(SUCHRADIUS + 10)))
    gpd.GeoDataFrame(det, geometry=feats, crs=leitungen.crs).to_file(out, layer="gemeldete_leitungen")
    zones = baufelder[["anfrage", "bezeichnung"]].copy()
    gpd.GeoDataFrame(zones, geometry=baufelder.geometry.buffer(SUCHRADIUS), crs=baufelder.crs).to_file(
        out, layer="suchbereich")
    baufelder.to_file(out, layer="baufelder")

    # PDF je Anfrage
    for _, bf in baufelder.iterrows():
        write_pdf(RES / f"Leitungsauskunft_{bf['anfrage']}.pdf", bf, leitungen, det[det["anfrage"] == bf["anfrage"]])

    # Bild 1: Übersicht
    fig, ax = plt.subplots(figsize=(11, 7.2))
    for _, ln in leitungen.iterrows():
        ax.plot(*ln.geometry.xy, color=COLORS[ln["sparte"]], linewidth=1.6)
    baufelder.plot(ax=ax, facecolor="#aed6f1", edgecolor="#1f3864", linewidth=2)
    for _, bf in baufelder.iterrows():
        c = bf.geometry.centroid
        k = kp[kp["anfrage"] == bf["anfrage"]].iloc[0]
        ax.annotate(f"{bf['anfrage']}\n{k['leitungen_gemeldet']} Leitungen ({k['im_baufeld']} im Baufeld)",
                    (c.x, c.y), xytext=(14, -26 if bf["anfrage"] != "BF-03" else 0), textcoords="offset points",
                    fontsize=8.5, fontweight="bold", color="#1f3864",
                    bbox=dict(boxstyle="round", fc="white", ec="#1f3864", alpha=.9))
    ax.legend(handles=[Patch(facecolor="#aed6f1", edgecolor="#1f3864", label="Baufeld (Anfrage)")]
              + [Line2D([], [], color=c, linewidth=2, label=s) for s, c in COLORS.items()],
              loc="upper right", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlabel("Ost (m, EPSG:25832)")
    ax.set_ylabel("Nord (m)")
    ax.ticklabel_format(useOffset=False, style="plain")
    ax.set_title("Baufeld-Leitungsauskunft: 3 Anfragen, 23 Leitungen (Strom, Gas, Telekom, Fernwärme)",
                 loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(IMG / "01_uebersicht_baufelder_leitungen.png", dpi=150)
    plt.close(fig)

    # Bild 2: Lageplan BF-02 (wie im PDF)
    bf = baufelder[baufelder["anfrage"] == "BF-02"].iloc[0]
    fig, ax = plt.subplots(figsize=(8, 8))
    plot_plan(ax, bf, leitungen, det[det["anfrage"] == "BF-02"])
    ax.set_title("Lageplan BF-02: Baugrube Hauptstraße/Nebenstraße", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(IMG / "02_lageplan_BF-02.png", dpi=150)
    plt.close(fig)

    # Bild 3: Anzahl je Anfrage und Status
    piv = det.pivot_table(index="anfrage", columns="status", values="leitung_id", aggfunc="count",
                          fill_value=0).reindex(columns=STATUS, fill_value=0)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bottom = None
    for s, col in zip(STATUS, ["#c0392b", "#e67e22", "#5dade2"]):
        ax.bar(piv.index, piv[s], bottom=bottom, color=col, label=s)
        bottom = piv[s] if bottom is None else bottom + piv[s]
    for i, tot in enumerate(piv.sum(axis=1)):
        ax.text(i, tot + 0.15, str(int(tot)), ha="center", fontweight="bold")
    ax.set_ylabel("Anzahl Leitungen")
    ax.set_title("Gemeldete Leitungen je Anfrage und Status", loc="left", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=.3)
    fig.tight_layout()
    fig.savefig(IMG / "03_leitungen_je_anfrage.png", dpi=150)
    plt.close(fig)

    print(kp.to_string(index=False))
    print(det[["anfrage", "leitung_id", "sparte", "netz", "status", "laenge_im_baufeld_m",
               "min_abstand_m"]].to_string(index=False))


if __name__ == "__main__":
    main()
