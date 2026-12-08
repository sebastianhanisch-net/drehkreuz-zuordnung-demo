"""Handbeispiele des Plans (`handbeispiele_P2.py`, 69 Prüfungen, Teile A bis E) als Tests des Kerns. Die Erwartungswerte stehen als Rechnung oder Tabelle da
(von Hand abgeleitet, Plan §5), geprüft wird der Kern (`dzo_zuordnung`, `dzo_modell.lauf`, `dzo_kette`). Eine eigene Mini-Umsetzung der Tick-Regeln (`spur`) und die
Brüche des Handbeispiels sind das unabhängige Gegenstück; jede Prüfung des Handbeispiels ist hier eine Prüfung, `test_alle_69_pruefungen_abgedeckt` zählt sie."""

import itertools
from fractions import Fraction as Fr

import pytest

import dzo_kette as K
import dzo_modell as M
import dzo_zuordnung as U

GEPRUEFT = [0]


def pruefe(bedingung, text):
    assert bedingung, text
    GEPRUEFT[0] += 1


def _zaehle(block):
    vorher = GEPRUEFT[0]
    block()
    return GEPRUEFT[0] - vorher


# ---------------------------------------------------------------- A, B, C: Zuordnung mit Brüchen
W4 = [Fr(4, 10), Fr(3, 10), Fr(2, 10), Fr(1, 10)]
W6 = [Fr(5, 10)] + [Fr(1, 10)] * 5
RV = [Fr(2), Fr(4)]


def teil_a():
    g4 = U.zuordnung("G", W4, C=2)
    k4 = U.zuordnung("K", W4, C=2)
    pruefe(g4 == [0, 1, 1, 0], "G legt a, d auf Rutsche 0 und b, c auf Rutsche 1")
    pruefe(U.anteile(g4, W4, 2) == [Fr(1, 2), Fr(1, 2)], "G: Anteile 0,5 und 0,5")
    pruefe(U.anteile(k4, W4, 2) == [Fr(7, 10), Fr(3, 10)], "K: Anteile 0,7 und 0,3")
    alle = sorted(sum(W4[d] for d in s) for s in itertools.combinations(range(4), 2))
    pruefe(alle == [Fr(3, 10), Fr(4, 10), Fr(5, 10), Fr(5, 10), Fr(6, 10), Fr(7, 10)], "sechs Zuordnungen: Anteile von Rutsche 0")


def teil_b():
    pruefe(max(U.anteile(U.zuordnung("G", W6, C=2, zaehlgrenze=3), W6, 2)) == Fr(7, 10), "Zählgrenze 3: größter Anteil 0,7")
    pruefe(max(U.anteile(U.zuordnung("L", W6, C=2), W6, 2)) == Fr(5, 10), "ohne Zählgrenze: größter Anteil 0,5")


def teil_c():
    blind = U.zuordnung("L", W4, C=2)
    bewusst = U.zuordnung("Lr", W4, C=2, speeds=RV)

    def umax(a):
        return U.lastmass(U.anteile(a, W4, 2), RV)

    pruefe(U.anteile(blind, W4, 2) == [Fr(1, 2), Fr(1, 2)] and umax(blind) == Fr(2), "r-blind: Anteile 0,5 / 0,5, größte Auslastung 2,0 Ticks je Paket")
    pruefe(U.anteile(bewusst, W4, 2) == [Fr(7, 10), Fr(3, 10)] and umax(bewusst) == Fr(14, 10), "r-bewusst: 0,7 auf die schnelle Rutsche, größte Auslastung 1,4")
    beste = min(umax(list(a)) for a in itertools.product(range(2), repeat=4))
    pruefe(umax(bewusst) == beste == Fr(14, 10), "Vollaufzählung (16 Zuordnungen): 1,4 ist das Minimum")
    untere = U.untere_schranke(W4, RV)
    pruefe(untere == Fr(4, 3) and untere < beste, "untere Schranke 4/3 liegt unter dem Optimum der unteilbaren Ziele")


# ---------------------------------------------------------------- D: Tick-Spur von Hand
def spur(ch, L=6, cpos=(2, 5), ps=0, q=1, r=3):
    """Eigene Mini-Umsetzung der Tick-Regeln des Handbeispiels (unabhängig von dzo_modell): alle Pakete liegen bei t = 0 bereit."""
    n = len(ch)
    ring = [None] * L
    ind, disc, loaded, miss = [None] * n, [None] * n, [None] * n, [0] * n
    inch = [[] for _ in cpos]
    nxt = 0
    for t in range(500):
        ring = [ring[-1]] + ring[:-1]
        for c in range(len(cpos)):
            if inch[c] and inch[c][0][1] == t:
                p, _ = inch[c].pop(0)
                loaded[p] = t
                if inch[c]:
                    inch[c][0] = (inch[c][0][0], t + r)
        for c, pc in enumerate(cpos):
            p = ring[pc]
            if p is not None and ch[p] == c:
                if len(inch[c]) < q:
                    ring[pc] = None
                    disc[p] = t
                    inch[c].append((p, t + r if not inch[c] else None))
                else:
                    miss[p] += 1
        if ring[ps] is None and nxt < n:
            ring[ps] = nxt
            ind[nxt] = t
            nxt += 1
        if all(x is not None for x in loaded):
            break
    return dict(ind=ind, disc=disc, loaded=loaded, miss=miss)


ZIELE = ["a", "a", "b", "d", "c", "b", "a", "c"]
D_INDEX = {"a": 0, "b": 1, "c": 2, "d": 3}


def kern_spur(ch):
    E = {"arr": [0] * 8, "chute": ch, "svc": [[3] * 400, [3] * 400], "zd": [0] * 8}
    par = {"L": 6, "C": 2, "k": 1, "g": 1, "q": 1, "cpos": [2, 5], "spos": [0]}
    return M.lauf(E, par, 400, bis_leer=True, kappe=400)


def teil_d():
    g4, k4 = U.zuordnung("G", W4, C=2), U.zuordnung("K", W4, C=2)
    ch_g = [g4[D_INDEX[z]] for z in ZIELE]
    ch_k = [k4[D_INDEX[z]] for z in ZIELE]
    pruefe(ch_g == [0, 0, 1, 0, 1, 1, 0, 1], "Rutschen je Paket unter G")
    pruefe(ch_k == [0, 0, 0, 1, 1, 0, 0, 1], "Rutschen je Paket unter K")
    sg, sk = spur(ch_g), spur(ch_k)
    pruefe(sg["ind"] == [0, 1, 2, 3, 4, 5, 6, 8], "G: Eingabezeitpunkte")
    pruefe(sg["disc"] == [2, 15, 7, 5, 21, 10, 8, 13], "G: Entnahmezeitpunkte")
    pruefe(sg["loaded"] == [5, 18, 10, 8, 24, 13, 11, 16], "G: Verladezeitpunkte")
    pruefe(sg["miss"] == [0, 2, 0, 0, 2, 0, 0, 0], "G: Verpasser")
    pruefe(sk["ind"] == [0, 1, 2, 3, 4, 5, 6, 9], "K: Eingabezeitpunkte")
    pruefe(sk["disc"] == [2, 21, 10, 8, 21, 7, 14, 14], "K: Entnahmezeitpunkte")
    pruefe(sk["loaded"] == [5, 24, 13, 11, 24, 10, 17, 17], "K: Verladezeitpunkte")
    pruefe(sk["miss"] == [0, 3, 1, 0, 2, 0, 1, 0], "K: Verpasser")
    pruefe(sum(sg["miss"]) == 4 and sum(sk["miss"]) == 7, "Verpasser gesamt 4 gegen 7")
    pruefe(max(sg["loaded"]) == max(sk["loaded"]) == 24, "Maßfalle: die letzte Verladung ist in beiden Fällen 24")
    pruefe(sum(sg["loaded"]) == 105 and sum(sk["loaded"]) == 121, "Summe der Verladezeitpunkte 105 gegen 121")
    for s in (sg, sk):
        pruefe(all(s["ind"][i] < s["disc"][i] < s["loaded"][i] for i in range(8)), "Bilanz je Paket: Eingabe < Entnahme < Verladung")
        pruefe(all(s["loaded"][i] - s["disc"][i] >= 3 for i in range(8)), "Räumzeit mindestens 3")
    for s, ch in ((sg, ch_g), (sk, ch_k)):
        for i in range(8):
            fahrt = s["disc"][i] - s["ind"][i]
            ort = 2 if ch[i] == 0 else 5
            pruefe(fahrt % 6 == ort % 6 and fahrt == ort + 6 * s["miss"][i], "Entnahme nach Fahrt = Ort + 6 * Verpasser")
    # Gegenprobe mit dem Kern-Simulator statt hub_sim aus V2 (diese beiden Prüfungen heißen im Handbeispiel „hub_sim liefert dieselbe Spur“)
    for ch, s in ((ch_g, sg), (ch_k, sk)):
        res = kern_spur(ch)
        pruefe(res["ind"] == s["ind"] and res["disc"] == s["disc"] and res["loaded"] == s["loaded"] and res["miss"] == s["miss"], "Kern-Simulator liefert dieselbe Spur")


# ---------------------------------------------------------------- E: exakte Kette
def teil_e():
    for q, (x_g, x_k) in ((1, (0.484395, 0.439317)), (2, (0.561101, 0.471729))):
        g = K.durchsatz(6, [2, 5], 0, q, 3, [Fr(1, 2), Fr(1, 2)])
        k = K.durchsatz(6, [2, 5], 0, q, 3, [Fr(7, 10), Fr(3, 10)])
        k2 = K.durchsatz(6, [2, 5], 0, q, 3, [Fr(3, 10), Fr(7, 10)])
        xg, xk, xk2 = g["X"], k["X"], k2["X"]
        pruefe(abs(xg - x_g) < 5e-7 and abs(xk - x_k) < 5e-7, "q = %d: Kette trifft die V2-Zahlen (G %.6f, K %.6f)" % (q, xg, xk))
        pruefe(g["rest"] < 1e-10 and k["rest"] < 1e-10, "Restfehler der stationären Gleichung klein")
        pruefe(abs(xk - xk2) < 1e-12, "q = %d: Anteil 0,7 und 0,3 geben denselben Durchsatz" % q)
        pruefe(xg > xk, "q = %d: G schlägt K" % q)
        vor_g = min(1.0 / (0.5 * 3), 2 / 3.0)
        vor_k = min(1.0 / (0.7 * 3), 2 / 3.0)
        pruefe(xg <= vor_g and xk <= vor_k, "Das Lastmaß ist hier eine obere Schranke")
    xa, na, pia = K.durchsatz_bruch(3, [1, 2], 0, 1, 2, [Fr(7, 10), Fr(3, 10)])
    xb, nb, pib = K.durchsatz_bruch(3, [1, 2], 0, 1, 2, [Fr(3, 10), Fr(7, 10)])
    xc, nc, pic = K.durchsatz_bruch(3, [1, 2], 0, 1, 2, [Fr(1, 2), Fr(1, 2)])
    for pi in (pia, pib, pic):
        pruefe(sum(pi) == 1 and all(p >= 0 for p in pi), "stationäre Verteilung (Brüche): Summe 1, nichtnegativ")
    pruefe(isinstance(xa, Fr) and xa == xb, "exakt (Brüche): Durchsatz bei 0,7/0,3 gleich dem bei 0,3/0,7")
    pruefe(xc > xa, "exakt: gleichmäßige Zuordnung schlägt die schiefe")
    xf = K.durchsatz(3, [1, 2], 0, 1, 2, [Fr(7, 10), Fr(3, 10)])["X"]
    pruefe(abs(float(xa) - xf) < 1e-12, "Bruch- und Gleitkommalösung stimmen überein")
    x_lage = {}
    for cp in ((1, 2), (1, 3), (2, 3)):
        for ant in ([Fr(7, 10), Fr(3, 10)], [Fr(3, 10), Fr(7, 10)]):
            x, _, pi = K.durchsatz_bruch(4, list(cp), 0, 1, 2, ant)
            pruefe(sum(pi) == 1 and all(p >= 0 for p in pi), "stationäre Verteilung (Brüche): Summe 1, nichtnegativ")
            x_lage[(cp, tuple(ant))] = x
    pruefe(len(set(x_lage.values())) == 1, "L = 4, q = 1: sechs Fälle geben denselben Bruch")
    pruefe(next(iter(x_lage.values())) == Fr(12946758541256130007773030337, 20966268774506302178515377902), "der gemeinsame Bruch (L = 4, q = 1)")
    return xa, xc


def test_teil_a_zuordnung_mit_bruechen():
    assert _zaehle(teil_a) == 4


def test_teil_b_zaehlgrenze():
    assert _zaehle(teil_b) == 2


def test_teil_c_gemischte_raeumzeiten():
    assert _zaehle(teil_c) == 4


def test_teil_d_tick_spur_g_und_k():
    assert _zaehle(teil_d) == 2 + 8 + 3 + 4 + 16 + 2


def test_teil_e_exakte_kette_und_brueche():
    n = _zaehle(teil_e)
    assert n == 2 * 5 + 3 + 3 + 6 + 2


def test_teil_e_bruchwerte_des_plans():
    xa, xc = teil_e()
    assert xa == Fr(2554037536807, 4146846702050)             # X(0,7 / 0,3) = X(0,3 / 0,7), L = 3, q = 1, Mittel 2
    assert xc == Fr(6093, 9334)                                # X(0,5 / 0,5)
    assert (float(xa), float(xc)) == pytest.approx((0.615899, 0.652775), abs=5e-7)


def test_alle_69_pruefungen_abgedeckt():
    GEPRUEFT[0] = 0
    for block in (teil_a, teil_b, teil_c, teil_d, teil_e):
        block()
    assert GEPRUEFT[0] == 69                                   # letzte Zeile von handbeispiele_P2.py: GESAMT: 69 Prüfungen, 0 Fehler


def test_handbeispiel_gegenprobe_mit_hub_sim_aus_v2_wenn_vorhanden():
    import sys
    from pathlib import Path

    v2 = Path(__file__).resolve().parent.parent.parent / "lagersimulation-planung" / "vormessung" / "v2"
    if not v2.is_dir():
        pytest.skip("vormessung/v2 nicht vorhanden (nur im Projektordner)")
    sys.path.insert(0, str(v2))
    try:
        import hub_sim as H
    finally:
        sys.path.remove(str(v2))
    g4, k4 = U.zuordnung("G", W4, C=2), U.zuordnung("K", W4, C=2)
    for a in (g4, k4):
        ch = [a[D_INDEX[z]] for z in ZIELE]
        E = {"arr": [0] * 8, "chute": ch, "svc": [[3] * 400, [3] * 400], "zd": [0] * 8}
        par = {"L": 6, "C": 2, "k": 1, "g": 1, "q": 1, "cpos": [2, 5], "spos": [0]}
        res = H.lauf(E, par, 400, bis_leer=True, kappe=400)
        mine = kern_spur(ch)
        assert all(res[k] == mine[k] for k in ("ind", "disc", "loaded", "miss"))
