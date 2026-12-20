"""Gespeicherte Messungen (`data/*.json`) für die App und die Claims-Tests: Urteile, Bestätigungstabelle, „Nicht bestätigt“ und die Kernfragen.

Alle Zahlen kommen aus `data/urteile.json` (aus den Rohdateien in `data/` ausgewertet, `tools/dzo_urteile.py`) und den Rohdateien selbst; der Text entsteht in den
reinen Verdikt-Funktionen von `dzo_evaluation`. Keine Zahl steht hier fest, außer den Schwellen der Knapp-Markierung (aus BAU_HYPOTHESEN.md)."""

import functools
import json
from pathlib import Path

import dzo_evaluation as ev
from dzo_evaluation import zahl, zaehlung

DATEN = Path(__file__).resolve().parent / "data"
# Hypothese -> (Zahl-Schlüssel, Schwelle): „knapp erfüllt“, wenn die gemessene Zählung genau auf der Schwelle liegt
KNAPP = {"Z4": ("z4_verschieden_von_z3", 16), "N1d": ("spanne_ge_20pct", 10), "N1g": ("spearman_ge_09", 10), "N2b": ("lz_a_b_innerhalb_10pp", 4)}


@functools.lru_cache(maxsize=None)
def lade(name):
    """Eine Datei aus data/ (Name mit oder ohne .json)."""
    return json.loads((DATEN / (name if name.endswith(".json") else name + ".json")).read_text(encoding="utf-8"))


def urteile():
    return lade("urteile")


def u(abschnitt, nr):
    """Eintrag (Urteil und Zahlen) einer Hypothese im Abschnitt, z. B. u('zaehlgrenze_haupt', 'Z1')."""
    return urteile()[abschnitt][nr]


def z(abschnitt, nr):
    return u(abschnitt, nr)["zahlen"]


def lage(variante, nr):
    """Eintrag L1 oder L3 der Nachprobe zur Lage: variante z. B. 'lastrang_alle32', 'nummer_haupt8'."""
    return urteile()["lage"][variante][nr]


def zaehlgrenze_je_s(menge):
    """Median über die Einstellungen je s: Verlust der Zählgrenze 3 und 4 gegen keine Grenze in % (aus der Rohdatei, Mittel über die Zufalls-Seeds je Einstellung)."""
    d = lade("raster_zaehlgrenze_%s" % menge)
    out = {}
    for s in ev.S_WERTE:
        zeilen = [e for e in d["einstellungen"] if e["s"] == s]
        x = [{k: sum(v) / len(v) for k, v in e["X"].items()} for e in zeilen]
        out["%.1f" % s] = {"v3": 100 * ev.median([ev.abstand(a["inf"], a["3"]) for a in x]), "v4": 100 * ev.median([ev.abstand(a["inf"], a["4"]) for a in x]),
                           "n": len(zeilen), "seeds": d["kopf"]["seeds"][2]}
    return out


def n_seeds(abschnitt_datei):
    return lade(abschnitt_datei)["kopf"]["seeds"][2]


# ---------------------------------------------------------------- Bestätigungstabelle
def _p(x):
    return zahl(x)


def _fmt():
    """Nr -> (Abschnittsart, Text-Funktion der Zahlen)."""
    return {
        "Z1": ("zaehlgrenze", lambda a: "Median %s %% (je s 0,6 / 0,8 / 1,0: %s / %s / %s %%)" % (_p(a["median_verlust_z3_pct"]), _p(a["je_s_pct"]["0.6"]), _p(a["je_s_pct"]["0.8"]), _p(a["je_s_pct"]["1.0"]))),
        "Z2": ("zaehlgrenze", lambda a: "Median %s %%, %d von %d höchstens 3 %%" % (_p(a["median_verlust_z4_pct"]), a["hoechstens_3pct"], a["von"])),
        "Z3": ("zaehlgrenze", lambda a: "%d von %d monoton (Toleranz 1 %%)" % (a["monoton"], a["von"])),
        "Z4": ("zaehlgrenze", lambda a: "%d von %d verschieden; s = 0: %d von %d bitgleich" % (a["z4_verschieden_von_z3"], a["von"], a["s0_alle_gleich_bitgleich"], a["s0_von"])),
        "S": ("zaehlgrenze", lambda a: "%d Abweichungen in %d Konfigurationen" % (a["abweichungen"], a["konfigurationen"])),
        "V1": ("regeln", lambda a: "%d von %d Paaren im Band (Median %s)" % (a["im_band"], a["von"], zahl(a["median"], 2))),
        "V2": ("regeln", lambda a: "%d von %d Einstellungen mit Rangkorrelation ≥ 0,8" % (a["rang_ge_08"], a["von"])),
        "V3": ("regeln", lambda a: "%d von %d Paaren unter 0,85 (Median %s)" % (a["unter_085"], a["von"], zahl(a["median"], 2))),
        "N3a": ("regeln", lambda a: "K unter G %s %%, K unter L %s %%" % (_p(a["k_unter_g_pct"]), _p(a["k_unter_l_pct"]))),
        "N3b": ("regeln", lambda a: "%d von %d Einstellungen" % (a["k_unter_l_groesser"], a["von"])),
        "N3c": ("regeln", lambda a: "G unter L %s %%" % _p(a["g_unter_l_pct"])),
        "N3d": ("regeln", lambda a: "Z unter G %s %%, Z unter L %s %%" % (_p(a["z_unter_g_pct"]), _p(a["z_unter_l_pct"]))),
        "N4a": ("regeln", lambda a: "größter Abstand %s Pp" % _p(a["groesster_abstand_pp"])),
        "R1": ("gemischt", lambda a: "L unter Lr %s %% (A %s %%, B %s %%)" % (_p(a["l_unter_lr_pct"]), _p(a["anordnung_a_pct"]), _p(a["anordnung_b_pct"]))),
        "R2": ("gemischt", lambda a: "G unter Lr %s %%; Lr mindestens 99 %% von G in %d von %d" % (_p(a["g_unter_lr_pct"]), a["lr_ge_99pct_von_g"], a["von"])),
        "R3": ("gemischt", lambda a: "%d von %d (Abfall %s bis %s %%)" % (a["l_b_le_097_l_a"], a["von"], _p(a["abfall_min_max_pct"][0]), _p(a["abfall_min_max_pct"][1]))),
        "R4": ("gemischt", lambda a: "%d von %d" % (a["lr_a_b_innerhalb_3pct"], a["von"])),
        "N2a": ("gemischt", lambda a: "Lz unter Lr %s %% zwischen A %s und B %s %%" % (_p(a["lz_pct"]), _p(a["l_a_pct"]), _p(a["l_b_pct"]))),
        "N2b": ("gemischt", lambda a: "%d von %d innerhalb 10 Pp; L(B) höchstens 0,97 L(A) in %d von %d" % (a["lz_a_b_innerhalb_10pp"], a["von"], a["l_b_le_097_l_a"], a["von"])),
    }


def _fmt_ring():
    return {
        "N1a": lambda a: "%d von %d nachweisbar" % (a["nachweisbar"], a["von"]),
        "N1b": lambda a: "%d von %d nachweisbar (Median der Spanne %s %%)" % (a["nachweisbar"], a["von"], _p(a["median_spanne_pct"])),
        "N1c": lambda a: "%d von %d nachweisbar (Median der Spanne %s %%)" % (a["nachweisbar"], a["von"], _p(a["median_spanne_pct"])),
        "N1d": lambda a: "Spanne ≥ 20 %% in %d von %d, nachweisbar in %d von %d; Median %s %% (%s bis %s %%)" % (
            a["spanne_ge_20pct"], a["von"], a["nachweisbar"], a["von"], _p(a["median_spanne_pct"]), _p(a["kleinste_pct"]), _p(a["groesste_pct"])),
        "N1e": lambda a: "%d von %d höchstens 5 %% (größte %s %%)" % (a["spanne_le_5pct"], a["von"], _p(a["groesste_pct"])),
        "N1f": lambda a: "Median des Anteils an Stelle 0: %s" % zahl(a["median_anteil_stelle0"], 3),
        "N1g": lambda a: "%d von %d mit Rangkorrelation ≥ 0,9 (kleinster %s)" % (a["spearman_ge_09"], a["von"], zahl(a["kleinster"], 2)),
    }


AUSSAGEN = {
    "Z1": "Zählgrenze 3 kostet Durchsatz gegen keine Grenze (Median über 12 Einstellungen, s ≥ 0,6)",
    "Z2": "Zählgrenze 4 kostet nichts (12 Einstellungen, s ≥ 0,6)",
    "Z3": "Durchsatz steigt mit der Grenze (3, 4, 6, ∞; 16 Einstellungen, s ≥ 0,4)",
    "Z4": "Grenze 4 gibt andere Zuordnung als 3 (24 Einstellungen)",
    "S": "Stromtrennung: Ankünfte und Zielfolge gleich über alle Grenzen",
    "V1": "Lastmaß sagt den Durchsatz voraus (s ≥ 0,6, Paare aus Einstellung und Regel)",
    "V2": "Rangfolge der fünf Regeln folgt der Vorhersage (s ≥ 0,4)",
    "V3": "Formel gilt bei s ≤ 0,2 nicht (erwartet: mindestens die Hälfte der Paare unter 0,85)",
    "N3a": "K liegt weit unter G und noch weiter unter L (12 Einstellungen)",
    "N3b": "K unter L größer als K unter G",
    "N3c": "Kosten der Zählgrenze (G unter L)",
    "N3d": "Z unter G in 10 bis 25 % und Z unter L in 18 bis 32 %",
    "N4a": "Vorhersage von „Z unter G“ aus dem Lastmaß auf höchstens 3 Pp genau",
    "R1": "Lastblinde Regel L unter der r-bewussten Lr (16 Zellen, s ≥ 0,4)",
    "R2": "G unter Lr (24 Zellen)",
    "R3": "L fällt von Anordnung A zu B (s ≥ 0,6, 6 Grund-Einstellungen)",
    "R4": "Lr ändert sich zwischen A und B höchstens 3 %",
    "N2a": "Zufälliger Gleichstand liegt zwischen A und B",
    "N2b": "Mit zufälligem Gleichstand schrumpft der Unterschied zwischen A und B, ohne ganz zu verschwinden (Schwelle: höchstens 10 Pp)",
    "N1a": "Ringfahrzeit bei s = 0: Lage nicht nachweisbar (Null)",
    "N1b": "Überlast, konstante Räumzeit, s ≥ 0,6: Lage nachweisbar in mindestens 5 Einstellungen",
    "N1c": "Überlast, geometrische Räumzeit, s ≥ 0,6: Lage nachweisbar in höchstens 2 Einstellungen",
    "N1d": "Ohne Überlast, s ≥ 0,6: Spanne der Ringfahrzeit mindestens 20 % und nachweisbar",
    "N1e": "Ohne Überlast, s = 0: Spanne höchstens 5 %",
    "N1f": "Anteil der Pakete an Stelle 0: mindestens 0,8 ohne Überlast, unter 0,5 bei Überlast",
    "N1g": "Ohne Überlast: Rangkorrelation Fahrstrecke gegen Ringfahrzeit mindestens 0,9",
}
RING_NR = {"N1a": ("ring_R", "ring_N"), "N1b": ("ring_R",), "N1c": ("ring_R",), "N1d": ("ring_N",), "N1e": ("ring_N",), "N1f": ("ring_N",), "N1g": ("ring_N",)}


def _urteil_text(abschnitt, nr, a):
    urt = u(abschnitt, nr)["urteil"]
    if nr in KNAPP and urt == "erfüllt" and a[KNAPP[nr][0]] == KNAPP[nr][1]:
        return "knapp erfüllt"
    return urt


def bestaetigung():
    """Zeilen der Tabelle „Bestätigung auf frischen Zufalls-Seeds“: je Hypothese Hauptlauf (Zufalls-Seeds 12200 bis 12207, bei der Ringfahrzeit 12200 bis 12223) und Bestätigung
    (12210 bis 12217, bei der Ringfahrzeit 12224 bis 12247). Jede Zeile: nr, aussage, haupt, best, urteil_haupt, urteil_best."""
    rows = []
    fmt = _fmt()
    for nr, (art, f) in fmt.items():
        a_h, a_b = z(art + "_haupt", nr), z(art + "_best", nr)
        rows.append({"nr": nr, "aussage": AUSSAGEN[nr], "haupt": f(a_h), "best": f(a_b), "urteil_haupt": _urteil_text(art + "_haupt", nr, a_h), "urteil_best": _urteil_text(art + "_best", nr, a_b)})
    ff = _fmt_ring()
    for nr, regime in RING_NR.items():
        for reg in regime:
            if nr == "N1f" and reg == "ring_R":
                continue
            a_h, a_b = z(reg + "_haupt", nr), z(reg + "_best", nr)
            label = nr + (" (Regime %s)" % reg[-1] if nr in ("N1a",) else "")
            rows.append({"nr": label, "aussage": AUSSAGEN[nr], "haupt": ff[nr](a_h), "best": ff[nr](a_b), "urteil_haupt": _urteil_text(reg + "_haupt", nr, a_h),
                         "urteil_best": _urteil_text(reg + "_best", nr, a_b)})
    a_h, a_b = z("ring_R_haupt", "N1f"), z("ring_R_best", "N1f")
    rows.append({"nr": "N1f (Regime R)", "aussage": "Anteil der Pakete an Stelle 0 unter 0,5 bei Überlast", "haupt": ff["N1f"](a_h), "best": ff["N1f"](a_b),
                 "urteil_haupt": u("ring_R_haupt", "N1f")["urteil"], "urteil_best": u("ring_R_best", "N1f")["urteil"]})
    for nr, kurz in (("L1", "Durchsatz über 9 Lagen höchstens 2 % Abweichung in mindestens 10 von 12 Einstellungen"), ("L3", "s = 0: Spanne des Durchsatzes höchstens 2 % in 4 von 4")):
        for strom, name in (("lastrang", "Räumzeitstrom am Lastrang"), ("nummer", "Räumzeitstrom an der Rutschennummer")):
            a_h, a_b = lage(strom + "_haupt8", nr)["zahlen"], lage(strom + "_best8", nr)["zahlen"]
            f = (lambda a: "%d von %d, größte Abweichung %s %%" % (a["abweichung_le_2pct"], a["von"], _p(a["groesste_pct"]))) if nr == "L1" else (
                lambda a: "%d von %d, größte Spanne %s %%" % (a["spanne_le_2pct"], a["von"], _p(a["groesste_pct"])))
            rows.append({"nr": "%s (%s)" % (nr, strom), "aussage": "%s; %s; 8 Zufalls-Seeds" % (kurz, name), "haupt": f(a_h), "best": f(a_b),
                         "urteil_haupt": lage(strom + "_haupt8", nr)["urteil"], "urteil_best": lage(strom + "_best8", nr)["urteil"]})
    return rows


# ---------------------------------------------------------------- Nicht bestätigt
def nicht_bestaetigt():
    """Punkte, die verfehlt, widerlegt oder knapp sind: Liste von (Nr, Text) mit Zahlen aus den Messungen (Hauptlauf und Bestätigung)."""
    zh, zb = z("zaehlgrenze_haupt", "Z4"), z("zaehlgrenze_best", "Z4")
    v3h, v3b = z("regeln_haupt", "V3"), z("regeln_best", "V3")
    n3h, n3b = z("regeln_haupt", "N3d"), z("regeln_best", "N3d")
    b_h, b_b = z("ring_R_haupt", "N1b"), z("ring_R_best", "N1b")
    c_h, c_b = z("ring_R_haupt", "N1c"), z("ring_R_best", "N1c")
    f_h, f_b = z("ring_N_haupt", "N1f"), z("ring_N_best", "N1f")
    d_h, d_b = z("ring_N_haupt", "N1d"), z("ring_N_best", "N1d")
    g_h, g_b = z("ring_N_haupt", "N1g"), z("ring_N_best", "N1g")
    n2b = z("gemischt_best", "N2b")
    l1h, l1b = lage("nummer_haupt8", "L1")["zahlen"], lage("nummer_best8", "L1")["zahlen"]
    l1a = lage("nummer_alle32", "L1")["zahlen"]
    return [
        ("V3", "Die Vorhersage gilt bei s ≤ 0,2 nicht durchgängig schlechter: nur %d von %d Paaren (Hauptlauf) und %d von %d (Bestätigung) liegen unter dem 0,85-fachen der Vorhersage, erwartet war "
               "mindestens die Hälfte (Median %s und %s)." % (v3h["unter_085"], v3h["von"], v3b["unter_085"], v3b["von"], zahl(v3h["median"], 2), zahl(v3b["median"], 2))),
        ("N3d", "„Z unter G“ liegt im Median bei %s %% (Hauptlauf) und %s %% (Bestätigung), erwartet war 10 bis 25 %%; „Z unter L“ bei %s %% und %s %% (erwartet 18 bis 32 %%). "
                "Z ist eine Zufallsgröße; die Zahl hängt an den 8 Zufalls-Permutationen und am Bezugsverfahren." % (_p(n3h["z_unter_g_pct"]), _p(n3b["z_unter_g_pct"]), _p(n3h["z_unter_l_pct"]), _p(n3b["z_unter_l_pct"]))),
        ("N1b", "Bei Überlast und konstanter Räumzeit ist der Lage-Effekt auf die Ringfahrzeit nur in %d von %d (Hauptlauf) und %d von %d (Bestätigung) Einstellungen nachweisbar, erwartet waren "
                "mindestens 5." % (b_h["nachweisbar"], b_h["von"], b_b["nachweisbar"], b_b["von"])),
        ("N1c", "Bei Überlast und geometrischer Räumzeit ist der Lage-Effekt in %d von %d Einstellungen nachweisbar (beide Mengen), erwartet waren höchstens 2: „im Rauschen“ gilt dafür nicht; "
                "der Effekt ist klein (Median der Spanne %s %% und %s %%)." % (c_h["nachweisbar"], c_h["von"], _p(c_h["median_spanne_pct"]), _p(c_b["median_spanne_pct"]))),
        ("N1f", "Der Mechanismus „Stelle 0 wird zuerst bedient“ ist ungeprüft: Der Median des Anteils der Pakete an Stelle 0 ohne Überlast beträgt %s (Hauptlauf) und %s (Bestätigung), gefordert waren "
                "mindestens 0,8." % (zahl(f_h["median_anteil_stelle0"], 3), zahl(f_b["median_anteil_stelle0"], 3))),
        ("L1 an der Nummer", "Hängt der Räumzeitstrom an der Rutschennummer, ist die Abweichung des Durchsatzes über die Lagen nur in %d von %d (Hauptlauf, größte %s %%) und %d von %d "
                             "(Bestätigung, größte %s %%) Einstellungen höchstens 2 %% (8 Zufalls-Seeds); mit 32 Zufalls-Seeds %d von %d, größte %s %%."
                             % (l1h["abweichung_le_2pct"], l1h["von"], _p(l1h["groesste_pct"]), l1b["abweichung_le_2pct"], l1b["von"], _p(l1b["groesste_pct"]), l1a["abweichung_le_2pct"], l1a["von"], _p(l1a["groesste_pct"]))),
        ("Knapp", "Genau auf der Schwelle, ohne Spielraum, liegen Z4 (%d von %d in beiden Mengen, Schwelle 16), N1d (%d von %d, Schwelle 10, in beiden), N1g (%d von %d, Schwelle 10, in beiden; kleinster Wert %s und %s) "
                  "und N2b in der Bestätigung (%d von %d, Schwelle 4)." % (zh["z4_verschieden_von_z3"], zh["von"], d_h["spanne_ge_20pct"], d_h["von"], g_h["spearman_ge_09"], g_h["von"],
                                                                         zahl(g_h["kleinster"], 2), zahl(g_b["kleinster"], 2), n2b["lz_a_b_innerhalb_10pp"], n2b["von"])),
    ]


# ---------------------------------------------------------------- Kernfragen (Verdikte aus den gespeicherten Messungen)
def kernfragen():
    """Verdikte der Kernfragen aus dem Hauptlauf: Liste von (Überschrift, Art, Text); die Texte bilden die Verdikt-Funktionen aus `dzo_evaluation`."""
    out = []
    l1 = lage("lastrang_alle32", "L1")["zahlen"]
    out.append(("Last oder Lage?", *ev.verdikt_lage_durchsatz("s ≥ 0,6", l1["groesste_pct"], 9, 32, "lastrang", n_einstellungen=l1["von"], regel="K")))
    nd, rd = z("ring_N_haupt", "N1d"), z("ring_N_haupt", "N1g")
    null = z("ring_N_haupt", "N1e")["groesste_pct"]
    out.append(("Ringfahrzeit und Lage", *ev.verdikt_lage_ring("s ≥ 0,6", nd["median_spanne_pct"], null, "N", nd["nachweisbar"], nd["von"], rang=(rd["spearman_ge_09"], rd["von"]), im_median=True)))
    for s, d in zaehlgrenze_je_s("haupt").items():
        if s in ("0.6", "0.8", "1.0"):
            out.append(("Zählgrenze bei s = %s" % zahl(float(s)), *ev.verdikt_zaehlgrenze(float(s), d["v3"], d["v4"], d["n"], d["seeds"])))
    a, b = z("regeln_haupt", "N3a"), z("regeln_haupt", "N3b")
    out.append(("K gegen G und L", *ev.verdikt_k_abstand(a["k_unter_g_pct"], a["k_unter_l_pct"], b["von"], b["k_unter_l_groesser"])))
    r1 = z("gemischt_haupt", "R1")
    out.append(("Gemischte Räumzeiten", *ev.verdikt_gemischt(r1["anordnung_a_pct"], r1["anordnung_b_pct"], r1["lz_pct"], r1["zellen"], n_seeds("raster_gemischt_haupt"))))
    v1, v3 = z("regeln_haupt", "V1"), z("regeln_haupt", "V3")
    out.append(("Lastmaß als Vorhersage", *ev.verdikt_vorhersage(v1["median"], v1["im_band"], v1["von"])))
    out.append(("Lastmaß bei geringer Schiefe", *ev.verdikt_vorhersage_flach(v3["median"], v3["unter_085"], v3["von"])))
    return out
