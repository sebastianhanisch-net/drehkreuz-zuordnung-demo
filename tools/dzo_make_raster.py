"""Vorrechnen der Raster-Messungen (M1 Zählgrenze, M4 Regeln und Lastmaß, M2 gemischte Räumzeiten, Abschaltprüfung) auf dem Hauptlauf und auf frischen Zufalls-Seeds.

Zufalls-Seeds: Hauptlauf 12200 bis 12207, Bestätigung 12210 bis 12217 (je 8), Abschaltprüfung 12200 und 12201; Raster A und B aus dem Raster-Zufalls-Seed 12250
(`dzo_evaluation.RASTER_SEED`); Zufalls-Seeds der Zuordnung Z für die Vorhersage N4a: dieselben acht je Menge (Strom Zweck „Zuordnung“). ρ_nom 1,2, T = 16 000, Einschwingzeit 4 000.
Ergebnis: data/raster_<abschnitt>_<menge>.json, nur Rohwerte je Einstellung (Urteile: tools/dzo_urteile.py). Rechenzeit je Teil: unter 3 Minuten.
Aufruf siehe dzo_vorrechnen_lib.py (<teil> [--check])."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzo_vorrechnen_lib as V  # noqa: E402

import dzo_evaluation as ev  # noqa: E402
import dzo_messung as ms  # noqa: E402
from dzo_zufall import gewichte  # noqa: E402
from dzo_zuordnung import UNENDLICH, anteile, zuordnung  # noqa: E402

MENGEN = {"haupt": ms.SEEDS_HAUPT, "best": ms.SEEDS_BESTAETIGUNG}
REGELN = ("G", "K", "Z", "P", "L")
ZS = (3, 4, 6, UNENDLICH)
RHO = 1.2


def _einst(c):
    return {"s": c["s"], "q": c["q"], "art": c["art"], "r": c["r"]}


def zaehlgrenze_einstellung(c, seeds):
    e = ms.m1_zaehlgrenze(c, seeds, ZS, RHO)
    d = _einst(c)
    d.update({"X": {V.ZKEY[z]: e["X"][z] for z in ZS}, "m_max": {V.ZKEY[z]: e["m_max"][z] for z in ZS},
              "zuordnung": {V.ZKEY[z]: e["assign"][z] for z in ZS}, "hash_abweichungen": e["hash_abweichungen"]})
    return d


def regeln_einstellung(c, seeds):
    e = ms.m4_regeln(c, seeds, REGELN, RHO)
    d = _einst(c)
    d.update({"X": e["X"], "X_vor": e["X_vor"]})
    return d


def gemischt_zelle(b, anordnung, basis, seeds):
    z = dict(b, anordnung=anordnung)
    e = ms.m2_gemischt(z, seeds, RHO)
    return {"basis": basis, "anordnung": anordnung, "s": b["s"], "paar": list(b["paar"]), "q": b["q"], "art": b["art"],
            "X": e["X"], "umax": e["umax"], "u_stern": e["u_stern"]}


def z_lastmass(seeds):
    """Größter Rutschenanteil von G und von Z (je Zufalls-Seed) für s = 0,6; 0,8; 1,0: Grundlage der Vorhersage N4a (Z unter G = 1 - m_G * Mittel(1 / m_Z))."""
    out = {}
    for s in (0.6, 0.8, 1.0):
        w = gewichte(s)
        mg = max(anteile(zuordnung("G", w, 0, 12), w, 12))
        out["%.1f" % s] = {"m_G": mg, "m_Z": [max(anteile(zuordnung("Z", w, sd, 12), w, 12)) for sd in seeds]}
    return out


def rechne_einstellung(abschnitt, menge, idx):
    """Eine Einstellung (Raster A) bzw. eine Zelle (Raster B, idx 0 bis 23) neu gerechnet; für die Stichprobe der Tests."""
    seeds = MENGEN[menge]
    if abschnitt == "zaehlgrenze":
        return zaehlgrenze_einstellung(ev.raster_a()[idx], seeds)
    if abschnitt == "regeln":
        return regeln_einstellung(ev.raster_a()[idx], seeds)
    if abschnitt == "gemischt":
        return gemischt_zelle(ev.raster_b()[idx // 2], "AB"[idx % 2], idx // 2, seeds)
    raise ValueError(abschnitt)


def teil(abschnitt, menge):
    def f():
        seeds = MENGEN[menge]
        kopf = V.kopf(seeds, abschnitt=abschnitt, menge=menge, rho_nom=RHO, T=16000, warm=4000, tail=2000, raster_seed=ev.RASTER_SEED)
        if abschnitt == "zaehlgrenze":
            kopf["zaehlgrenzen"] = [V.ZKEY[z] for z in ZS]
            return {"kopf": kopf, "einstellungen": [zaehlgrenze_einstellung(c, seeds) for c in ev.raster_a()]}
        if abschnitt == "regeln":
            kopf["regeln"] = list(REGELN)
            kopf["z_lastmass"] = z_lastmass(seeds)
            return {"kopf": kopf, "einstellungen": [regeln_einstellung(c, seeds) for c in ev.raster_a()]}
        zellen = [gemischt_zelle(b, an, bi, seeds) for bi, b in enumerate(ev.raster_b()) for an in "AB"]
        kopf["regeln"] = ["G", "L", "Lr", "Kl", "Lz"]
        return {"kopf": kopf, "zellen": zellen}
    return f


def abschalt():
    """Abschaltprüfung je Baustein und Prüfart über Raster A: [Vergleiche, Abweichungen]."""
    seeds = (12200, 12201)
    z = ms.abschaltpruefung(ev.raster_a(), seeds=seeds)
    return {"kopf": V.kopf(seeds, abschnitt="abschalt", raster_seed=ev.RASTER_SEED, T_kurz=1500, warm_kurz=300),
            "zaehlung": {"%s|%s" % k: v for k, v in sorted(z.items())}}


TEILE = {}
for _a in ("zaehlgrenze", "regeln", "gemischt"):
    for _m in MENGEN:
        TEILE["%s_%s" % (_a, _m)] = (teil(_a, _m), "raster_%s_%s.json" % (_a, _m))
TEILE["abschalt"] = (abschalt, "raster_abschalt.json")

if __name__ == "__main__":
    V.cli(TEILE, __doc__)
