"""Claims-Tests: jede Zahl der README und der Anzeigetexte steht in `data/*.json` (über `dzo_daten`) oder in einer Konstanten des Kerns, und die Texte enthalten keine verbotenen Wörter.

Die Tabelle, die Kernfragen und „Nicht bestätigt“ der README sind wortgleich aus den reinen Verdikt-Funktionen der App und den gespeicherten Messungen (`dzo_daten`).
Eine Zahl in der README, die in keiner dieser Quellen steht, lässt `test_jede_zahl_der_readme_hat_eine_quelle` scheitern."""

import json
import re
from pathlib import Path

import pytest

import dzo_constants as C
import dzo_daten as D
import dzo_live as L
import dzo_ring_hinweis as RH
from dzo_evaluation import zahl
from dzo_zufall import gewichte
from dzo_zuordnung import anteile, zuordnung

DEMO = Path(__file__).resolve().parent.parent
README = (DEMO / "README.md").read_text(encoding="utf-8")
APP = (DEMO / "app.py").read_text(encoding="utf-8")


def _urteil(u):
    return "verfehlt (nicht bestätigt)" if u == "verfehlt" else u


def test_jede_zeile_der_bestaetigungstabelle_steht_mit_zahlen_und_urteil_in_der_readme():
    zeilen = D.bestaetigung()
    assert len(zeilen) == 32
    for r in zeilen:
        erwartet = "| %s | %s | %s | %s | %s / %s |" % (r["nr"], r["aussage"], r["haupt"], r["best"], _urteil(r["urteil_haupt"]), _urteil(r["urteil_best"]))
        assert erwartet in README, r["nr"]


def test_kernfragen_und_nicht_bestaetigt_stehen_wortgleich_in_der_readme():
    for titel, _, text in D.kernfragen():
        assert text in README, titel
    for nr, text in D.nicht_bestaetigt():
        assert "**%s:** %s" % (nr, text) in README, nr


def test_alle_verfehlten_und_knappen_hypothesen_stehen_unter_nicht_bestaetigt_und_nirgends_als_erfuellt():
    abschnitt = README.split("## Nicht bestätigt")[1].split("## Bewusst nicht enthalten")[0]
    for kennung in ("V3", "N3d", "N1b", "N1c", "N1f", "L1 an der Nummer", "Knapp"):
        assert "**%s:**" % kennung in abschnitt, kennung
    knapp = abschnitt.split("**Knapp:**")[1]
    for nr in ("Z4", "N1d", "N1g", "N2b"):
        assert nr in knapp
    for r in D.bestaetigung():
        if "verfehlt" in (r["urteil_haupt"], r["urteil_best"]):
            zeile = next(z for z in README.splitlines() if z.startswith("| %s |" % r["nr"]))
            assert "nicht bestätigt" in zeile, r["nr"]
    # nicht verwässert: die Kernbotschaft nennt die Voraussetzungen
    assert "Voraussetzung" in README.split("## Kern in drei Sätzen")[1].split("## Aufbau")[0]


def test_abschaltpruefung_zahlen_gleich_den_daten_und_der_zaehlung():
    k1 = D.z("abschalt", "K1")
    je = k1["je_baustein_art"]
    assert len(je) == 12 and k1["vergleiche"] == 480 == sum(v[0] for v in je.values()) and k1["abweichungen"] == 0 == sum(v[1] for v in je.values())
    for baustein in ("zaehlgrenze3", "zaehlgrenze_inf", "lage_id", "lr_gleiche_raeumzeit"):
        assert (je[baustein + "|zuordnung"][0], je[baustein + "|lauf"][0], je[baustein + "|strom"][0]) == (24, 48, 48)
    assert "Zuordnungstabelle 24 Vergleiche, Zeitstempel eines Laufs 48 Vergleiche, Hash der Ströme 48 Vergleiche, jeweils 0 Abweichungen" in README
    assert "zusammen 480 Vergleiche, 0 Abweichungen" in README
    assert "in %d von 24 Einstellungen" % D.z("zaehlgrenze_haupt", "Z4")["z4_verschieden_von_z3"] in README


def test_exakte_kette_gegen_simulation_zahlen():
    x3 = D.z("exakt", "X3")
    for fall, q in (("fall1", 1), ("fall2", 2)):
        satz = "Fall q = %d: Abstand %s %%, z = %s" % (q, zahl(x3[fall]["abstand_pct"], 3), zahl(x3[fall]["z"], 2))
        assert satz in README
    assert "je %d paarweise verschiedene Zufalls-Seeds" % x3["fall1"]["n"] in README and x3["fall1"]["n"] == x3["fall2"]["n"]


def test_modellannahmen_der_readme_gleich_den_konstanten():
    assert (C.RUTSCHEN, C.ZIELE, C.RINGGROESSE) == (12, 36, 60)
    assert "60 Plätze" in README and "12 Rutschen" in README and "36 Ziele" in README and "ρ_nom 1,2" in README and C.RHO_NOM == 1.2
    kopf = D.lade("raster_regeln_haupt")["kopf"]
    assert (kopf["T"], kopf["warm"], kopf["rho_nom"]) == (16000, 4000, 1.2)
    assert "Lauflänge 16000 Ticks, davon 4000 Ticks Einschwingzeit" in README
    kern = (DEMO / "KERN.md").read_text(encoding="utf-8")
    assert "| k | 4 |" in kern and "| g | 4 |" in kern and "Platz 5c + 2" in kern and "Für k = 4: 0, 15, 30, 45" in kern
    assert "mindestens 4 Ticks" in README and "Plätzen 0, 15, 30 und 45" in README and "Plätzen 5c + 2" in README


def test_zufalls_seeds_der_readme_gleich_den_daten():
    assert (C.SEEDS_HAUPT[0], C.SEEDS_HAUPT[-1], C.SEEDS_BESTAETIGUNG[0], C.SEEDS_BESTAETIGUNG[-1]) == (12200, 12207, 12210, 12217)
    ring = [D.lade("lage_ring_%s_%s" % (g, m))["kopf"]["seeds"] for g in "NR" for m in ("haupt", "best")]
    assert {(a, b) for a, b, _ in ring} == {(12200, 12223), (12224, 12247)}
    lage = D.lade("lage_nachprobe_lastrang")["kopf"]["seeds"]
    assert tuple(lage[:2]) == (12200, 12231)
    assert ("Hauptlauf 12200 bis 12207, Bestätigung 12210 bis 12217, Ringfahrzeit 12200 bis 12223 und 12224 bis 12247, Lage-Nachprobe 12200 bis 12231") in README


def test_kern_abgleich_240_konfigurationen_und_vergleich_der_zweitumsetzung():
    assert len(json.loads((DEMO / "kern_abgleich_konfigs.json").read_text(encoding="utf-8"))) == 240
    assert "in 240 von 240 Konfigurationen" in README
    vergleich = DEMO / "kern_zweit" / "VERGLEICH.md"
    if vergleich.exists():
        assert "240 von 240 Konfigurationen identisch" in vergleich.read_text(encoding="utf-8")


def test_handbeispiel_69_pruefungen_und_p4_vergleiche_stehen_in_den_tests():
    assert "== 69" in (DEMO / "tests" / "test_handbeispiele.py").read_text(encoding="utf-8")
    p4 = (DEMO / "tests" / "test_p4_zuordnungstabellen.py").read_text(encoding="utf-8")
    assert "zaehl == 640" in p4 and "verschieden == 160" in p4
    assert "alle 69 Prüfungen" in README
    for name in ("drehkreuz-gesamt-demo", "P4", "P1", "P3", "640"):
        assert name not in README and name not in APP, name   # keine Namen oder Zahlen zu unveröffentlichten Stücken in den öffentlichen Texten


def test_regel_z_satz_steht_wortgleich_in_readme_und_app():
    satz = ("Zufallsbelegung; ein weiteres Stück der Linie nutzt andere Zufallsströme, Tabellen und Zahlen zu Z sind dort nicht Zufalls-Seed für Zufalls-Seed gleich; "
            "G, K, L und P sind gleich (getestet, solange dessen Ordner neben diesem liegt).")
    assert "**Regel Z:** " + satz in README
    assert re.sub(r'"\s*\n\s*"', "", APP).count(satz) == 1
    assert "](https://" not in satz and "github.com" not in satz   # die Demo ist unveröffentlicht: kein Link


# Zahlen, die in der README stehen und nicht aus den gespeicherten Messungen stammen: je Zahl, woraus sie folgt (oben oder in KERN.md geprüft)
STRUKTUR = {
    "0": "Stelle 0, 0 Abweichungen", "1": "q, Stelle", "2": "q, Platz 5c + 2", "3": "Stellen 0 bis 3, Zählgrenze 3", "4": "q, Mindestabstand, Zählgrenze 4", "5": "Platz 5c + 2",
    "6": "Zählgrenze 6, Ring der Länge 6", "9": "neun Lagen", "12": "Rutschen", "15": "Eingabestelle", "30": "Eingabestelle", "36": "Ziele", "45": "Eingabestelle", "60": "Plätze",
    "24": "Einstellungen, Seeds, Vergleiche", "48": "Vergleiche", "69": "Prüfungen des Handbeispiels", "160": "Vergleiche zu Z", "240": "Konfigurationen", "480": "Vergleiche",
    "640": "Vergleiche zu G, K, L, P", "4000": "Einschwingzeit", "16000": "Lauflänge", "1,2": "ρ_nom", "1969": "Graham, Jahr", "17": "Graham, Band", "416": "Graham, erste Seite", "429": "Graham, letzte Seite",
    "12200": "Zufalls-Seed", "12207": "Zufalls-Seed", "12210": "Zufalls-Seed", "12217": "Zufalls-Seed", "12223": "Zufalls-Seed", "12224": "Zufalls-Seed", "12231": "Zufalls-Seed", "12247": "Zufalls-Seed",
    "5,4": "Zählgrenze 3 bei s = 1,0", "19,2": "Zählgrenze 3 bei s = 0,6", "43,0": "K unter G", "48,2": "K unter L", "28,0": "L unter Lr (A)", "50,9": "L unter Lr (B)", "0,6": "s", "1,0": "s",
    "0,60": "Ankunftsrate beim Paar (12, 36): 1,2 · 12 / 24", "0,67": "Summe der Räumraten 6/12 + 6/36", "0,59": "Schranke über den Durchsatz beim Paar (12, 36), eigener Test unten",
    "400": "Zufalls-Seeds je Fall der Kette", "300": "Ticks des Ausschnitts der Draufsicht (dzo_szene.SZENE_DAUER, geprüft in test_szene)",
}
ZAHL = re.compile(r"(?<![\w,./])\d+(?:,\d+)?(?![\w/])")


def _readme_ohne_code_und_links():
    t = re.sub(r"```.*?```", "", README, flags=re.S)
    t = re.sub(r"`[^`]*`", "", t)
    t = re.sub(r"\]\([^)]*\)", "]", t)
    return t


def _zahlen_aus_den_daten():
    texte = [r[k] for r in D.bestaetigung() for k in ("aussage", "haupt", "best")]
    texte += [t for _, _, t in D.kernfragen()] + [t for _, t in D.nicht_bestaetigt()] + [titel for titel, _, _ in D.kernfragen()]
    x3 = D.z("exakt", "X3")
    texte += [zahl(x3[f][k], n) for f in ("fall1", "fall2") for k, n in (("abstand_pct", 3), ("z", 2))] + [str(x3["fall1"]["n"])]
    return {m for t in texte for m in ZAHL.findall(t)} | {r["nr"] for r in D.bestaetigung()}


def test_jede_zahl_der_readme_hat_eine_quelle():
    quelle = _zahlen_aus_den_daten() | set(STRUKTUR)
    # Zeilen der Dateitabelle und die Testzahl (prüft readme_test_counts.py) gehören nicht zu den Aussagen
    text = "\n".join(z for z in _readme_ohne_code_und_links().splitlines() if not z.startswith("| `") and "Tests" not in z)
    ohne = sorted({m for m in ZAHL.findall(text.replace("−", "-").replace("SHA-256", "SHA")) if m.lstrip("-") not in quelle})
    assert not ohne, "Zahlen ohne Quelle in der README: %s" % ohne


def test_keine_verbotenen_woerter_in_readme_app_und_modulen():
    dateien = [DEMO / "README.md", DEMO / "app.py", DEMO / "KERN.md"] + sorted(DEMO.glob("dzo_*.py"))
    for datei in dateien:
        t = datei.read_text(encoding="utf-8")
        assert not re.search(r"(trägt|tragen|tragend|Saatwert)", t, flags=re.I), datei.name
        assert not re.search(r"(?<!Zufalls-)Seeds?", t), datei.name


def test_digitaler_zwilling_nur_als_verneinung_und_keine_neuheitsaussage():
    for name, t in (("README", README), ("app", APP)):
        for m in re.finditer(r"digitale[rn]? Zwilling", t):
            assert t[max(0, m.start() - 5):m.start()] == "kein ", name
        assert not re.search(r"\b(erstmals|erstmalig|neuartig|als erste[rs]?|noch nie|einzigartig|bahnbrechend)\b", t, flags=re.I), name


def test_beim_paar_12_36_liegt_der_zufluss_unter_der_summe_der_raeumraten_und_der_durchsatz_unter_dem_zufluss():
    zufluss = C.RHO_NOM * 12 / 24                                              # 0,60 Pakete je Tick
    assert zufluss == pytest.approx(0.6) and 6 / 12 + 6 / 36 == pytest.approx(2 / 3) and zufluss < 6 / 12 + 6 / 36
    assert zufluss > 6 / 16 + 6 / 32                                           # beim Paar (16, 32) kommt mehr an, als geräumt werden kann
    for name in ("raster_gemischt_haupt", "raster_gemischt_best"):
        zellen = json.loads((DEMO / "data" / (name + ".json")).read_text(encoding="utf-8"))["zellen"]
        werte = [x for z in zellen if z["paar"] == [12, 36] for v in z["X"].values() for x in v]
        assert werte and max(werte) < 0.59 < zufluss
    assert "0,60 gegen 0,67 Pakete je Tick" in APP and "unter 0,59" in APP and "unter 0,59" in README


def test_in_der_live_rechnung_kann_lr_beim_paar_12_36_die_ankunftsrate_erreichen():
    """App und README: s = 0,6, konstante Räumzeit, q = 4, voreingestellte 4 Zufalls-Seeds; der Durchsatz ist dann durch den Zufluss begrenzt."""
    e = L.gemischt_live(0.6, (12, 36), 4, "det", 4)
    assert e["A"]["X"]["Lr"] == pytest.approx(C.RHO_NOM * 12 / 24, abs=0.01)
    assert "die Ankunftsrate erreichen" in APP and "in der Live-Rechnung kann er sie erreichen" in README


def test_ab_welcher_zipf_schiefe_die_heisseste_rutsche_im_regime_r_ueberlastet_ist():
    ab = {}
    for regel in ("G", "K", "Z", "P", "L"):
        heiss = [s for s in C.S_WERTE if max(anteile(zuordnung(regel, gewichte(s), C.LIVE_SEEDS[0], 12), gewichte(s), 12)) > 1 / 6]
        assert heiss == [s for s in C.S_WERTE if s >= heiss[0]]
        ab[regel] = heiss[0]
    assert ab == {"G": 0.8, "K": 0.4, "Z": 0.6, "P": 0.4, "L": 0.8}
    assert "bei den Zuordnungen K und P ab s = 0,4, bei Z ab 0,6, bei G und L ab 0,8" in APP


def _ring_ergebnis(lam, m_max):
    return {"lam": lam, "m_max": m_max, "spanne_ring_pct": 3.1, "ring_nachweisbar": False}


def test_ringfahrzeit_regime_r_nennt_ueberlast_nur_bei_ueberlasteter_rutsche():
    r = 16
    art, text = RH.verdikt_ring_live(0.6, _ring_ergebnis(0.5 * 12 / r, 0.116), "R", r, 1.7)      # Auslastung 70 %
    assert art == "info" and "nicht überlastet" in text and "Bei Überlast" not in text and "70 %" in text and "3,1 %" in text
    art, text = RH.verdikt_ring_live(0.6, _ring_ergebnis(0.5 * 12 / r, 0.254), "R", r, 1.7)      # Auslastung 152 %
    assert art == "info" and "Bei Überlast der heißesten Rutsche" in text
