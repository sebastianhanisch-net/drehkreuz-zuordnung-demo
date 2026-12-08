"""Vorrechnen von Experiment E5 „Kleiner Fall von Hand und exakt“ und der Eingangsprüfung Kette gegen Simulation.

Teile:
  kette   exakte Markov-Kette (`dzo_kette`): (a) M5: L = 6, eine gesättigte Eingabestelle (Ort 0), 3 Rutschen, q = 1, Räumzeit geometrisch mit Mittel 3, Anteile 0,6 / 0,3 / 0,1
          auf alle 6 Anordnungen, Rutschenorte {1,3,5} und {2,3,4}; (b) Teil E des Handbeispiels: L = 6, Rutschen 2 und 5, q = 1 und 2, Anteile 0,5 / 0,5, 0,7 / 0,3 und 0,3 / 0,7;
          (c) Brüche: L = 3 (q = 1) und L = 4 (q = 1, drei Rutschenorte-Paare, beide Lastverteilungen). Kein Zufall.
  x3      Kette gegen Simulation (X3): je Fall 400 paarweise verschiedene Zufalls-Seeds (Fall 1 q = 1, Anteile 0,5 / 0,5: 13000 bis 13399; Fall 2 q = 2, Anteile 0,7 / 0,3:
          13400 bis 13799), 60 000 Ticks, Einschwingzeit 2 000, Rutschen 2 und 5, Räumzeit geometrisch mit Mittel 3. Zufalls-Seeds außerhalb von 12200 bis 12249.
Rechenzeit: kette rund 1 Minute, x3 rund 1 Minute. Aufruf siehe dzo_vorrechnen_lib.py (<teil> [--check])."""

import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzo_vorrechnen_lib as V  # noqa: E402

import dzo_messung as ms  # noqa: E402
from dzo_kette import durchsatz, durchsatz_bruch  # noqa: E402

ANTEILE = (0.6, 0.3, 0.1)
ORTE = {"verteilt_1_3_5": [1, 3, 5], "benachbart_2_3_4": [2, 3, 4]}
R = 3


def bruch_text(x):
    return "%d/%d" % (x.numerator, x.denominator)


def kette():
    m5 = {}
    for name, cpos in ORTE.items():
        werte, zust, rest = [], 0, 0.0
        for perm in itertools.permutations(range(3)):
            ant = [ANTEILE[perm[c]] for c in range(3)]
            e = durchsatz(6, cpos, 0, 1, R, ant)
            werte.append({"anteile": ant, "X": e["X"]})
            zust = max(zust, e["zustaende"])
            rest = max(rest, e["rest"])
        xs = [w["X"] for w in werte]
        m5[name] = {"werte": werte, "zustaende_max": zust, "rest_max": rest, "spannweite_rel": (max(xs) - min(xs)) / (sum(xs) / len(xs)),
                    "mittel": sum(xs) / len(xs)}
    hand = {}
    for q in (1, 2):
        for name, ant in (("G_0.5_0.5", [0.5, 0.5]), ("K_0.7_0.3", [0.7, 0.3]), ("K_0.3_0.7", [0.3, 0.7])):
            e = durchsatz(6, [2, 5], 0, q, R, ant)
            hand["q%d_%s" % (q, name)] = {"X": e["X"], "zustaende": e["zustaende"], "rest": e["rest"]}
    brueche = {}
    for name, ant in (("0.7_0.3", ["7/10", "3/10"]), ("0.3_0.7", ["3/10", "7/10"]), ("0.5_0.5", ["1/2", "1/2"])):
        x, n, _ = durchsatz_bruch(3, [1, 2], 0, 1, 2, ant)
        brueche["L3_q1_r2_%s" % name] = {"bruch": bruch_text(x), "X": float(x), "zustaende": n}
    l4 = {}
    for cp in ((1, 2), (1, 3), (2, 3)):
        for name, ant in (("0.7_0.3", ["7/10", "3/10"]), ("0.3_0.7", ["3/10", "7/10"])):
            x, n, _ = durchsatz_bruch(4, list(cp), 0, 1, 2, ant)
            l4["L4_q1_r2_orte%d%d_%s" % (cp[0], cp[1], name)] = {"bruch": bruch_text(x), "X": float(x), "zustaende": n}
    return {"kopf": V.kopf(None, abschnitt="exakt_kette", anteile_m5=list(ANTEILE), raeumzeit_m5=R, kommentar="kein Zufall"),
            "m5": m5, "handbeispiel_L6": hand, "brueche_L3": brueche, "brueche_L4": l4}


def x3():
    faelle = {}
    for fall, (q, p0, s0) in enumerate(((1, 0.5, 13000), (2, 0.7, 13400)), 1):
        e = ms.kette_gegen_simulation(q, p0, 3, range(s0, s0 + 400))
        e.update({"q": q, "p0": p0, "seeds": [s0, s0 + 399, 400], "T": 60000, "warm": 2000})
        faelle["fall%d" % fall] = e
    return {"kopf": V.kopf(None, abschnitt="exakt_x3", band_rel=0.003), "faelle": faelle}


TEILE = {"kette": (kette, "exakt_kette.json"), "x3": (x3, "exakt_x3.json")}

if __name__ == "__main__":
    V.cli(TEILE, __doc__)
