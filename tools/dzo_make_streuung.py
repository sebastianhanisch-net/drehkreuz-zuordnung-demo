"""Vorrechnen von N4 „Z als Zufallsgröße“: Streuung von „Z unter G“ aus dem Lastmaß, reine Rechnung aus den Zuordnungen (keine Simulation).

Wo die heißeste Rutsche den Durchsatz begrenzt, ist X proportional zu 1 / m_max (größter Rutschenanteil); damit ist „Z unter G“ = 1 - m_G / m_Z je Zuordnung Z und
= 1 - m_G * Mittel(1 / m_Z) für ein Mittel über mehrere (Vorhersage N4a). Zufalls-Seeds der Zuordnung Z (Strom Zweck „Zuordnung“):
  * 12200 bis 12249 (50 Zuordnungen): Mittel und 5-/95-%-Bereich der Einzelwerte (die Angabe der App „Z unter G“ nennt immer Mittel und Bereich, nie eine Einzelzahl);
  * 100000 bis 115999 (16 000 Zuordnungen, 2000 Gruppen zu je 8): Verteilung des 8er-Mittels (N4b, Breite des 5-bis-95-%-Bereichs je s). Diese Zufalls-Seeds sind
    nur Zufalls-Seeds der Zuordnung, es wird mit ihnen nichts simuliert (sie sind dieselben Zahlen wie in der Vormessung, anderer Strom und anderes Modell).
Quantile: lineare Interpolation zwischen Ordnungsstatistiken (wie numpy-Standard), in reiner Python-Rechnung. Aufruf siehe dzo_vorrechnen_lib.py (<teil> [--check])."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzo_vorrechnen_lib as V  # noqa: E402

from dzo_zufall import gewichte  # noqa: E402
from dzo_zuordnung import anteile, zuordnung  # noqa: E402

S_LISTE = (0.6, 0.8, 1.0)
SEEDS_50 = tuple(range(12200, 12250))
SEED0_VERTEILUNG, N_GRUPPEN, GRUPPE = 100000, 2000, 8


def quantil(x, p):
    """p-Quantil (0..100) mit linearer Interpolation zwischen Ordnungsstatistiken."""
    s = sorted(x)
    pos = (len(s) - 1) * p / 100.0
    i = int(pos)
    f = pos - i
    return s[i] if i + 1 >= len(s) else s[i] + (s[i + 1] - s[i]) * f


def mmax(a, w):
    return max(anteile(a, w, 12))


def streuung():
    je_s = {}
    for s in S_LISTE:
        w = gewichte(s)
        mg = mmax(zuordnung("G", w, 0, 12), w)
        ml = mmax(zuordnung("L", w, 0, 12), w)
        m50 = [mmax(zuordnung("Z", w, sd, 12), w) for sd in SEEDS_50]
        einzel50 = [100.0 * (1.0 - mg / m) for m in m50]
        inv = [1.0 / mmax(zuordnung("Z", w, SEED0_VERTEILUNG + k, 12), w) for k in range(N_GRUPPEN * GRUPPE)]
        gruppen = [sum(inv[g * GRUPPE:(g + 1) * GRUPPE]) / GRUPPE for g in range(N_GRUPPEN)]
        zg = [100.0 * (1.0 - mg * x) for x in gruppen]
        zl = [100.0 * (1.0 - ml * x) for x in gruppen]
        einzel = [100.0 * (1.0 - mg * x) for x in inv]
        q = {n: [quantil(v, p) for p in (5, 50, 95)] for n, v in (("zg", zg), ("zl", zl), ("einzel", einzel))}
        je_s["%.1f" % s] = {
            "m_G": mg, "m_L": ml, "m_Z_50": m50,
            "z_unter_g_50_mittel_pct": 100.0 * (1.0 - mg * sum(1.0 / m for m in m50) / len(m50)),
            "z_unter_g_50_einzel_q05_q95_pct": [quantil(einzel50, 5), quantil(einzel50, 95)],
            "z_unter_g_50_einzel_min_max_pct": [min(einzel50), max(einzel50)],
            "gruppen_q05_q50_q95_pct": {"z_unter_g": q["zg"], "z_unter_l": q["zl"]},
            "breite_q05_q95_pp": q["zg"][2] - q["zg"][0],
            "einzel_q05_q50_q95_pct": q["einzel"], "einzel_min_max_pct": [min(einzel), max(einzel)],
        }
    kopf = V.kopf(SEEDS_50, abschnitt="streuung", seed0_verteilung=SEED0_VERTEILUNG, gruppen=N_GRUPPEN, gruppengroesse=GRUPPE, kommentar="reine Rechnung aus den Zuordnungen")
    return {"kopf": kopf, "je_s": je_s}


TEILE = {"streuung": (streuung, "streuung.json")}

if __name__ == "__main__":
    V.cli(TEILE, __doc__)
