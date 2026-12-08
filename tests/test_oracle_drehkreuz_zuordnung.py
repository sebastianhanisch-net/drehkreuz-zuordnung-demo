"""Orakel-Tests drehkreuz-zuordnung-demo / drehkreuz_zuordnung: andere Rechenwege als der Kern.

* exakte Markov-Kette (Kern) gegen die unabhängig geschriebene Kette aus Modell V2 (`exakt_kette.py`), gegen Bruchrechnung und gegen die Simulation (Band),
* Ring-Simulator gegen den Simulator aus V2 (`hub_sim.py`) bei gleichen Eingaben und gegen den Vorgänger ohne Rutschenbegrenzung (Lindley-Rekursion, `v0_vorgaenger.py`),
* LPT-Zuordnung gegen vollständige Aufzählung kleiner Instanzen, Grahams Schranke und die untere Schranke u*,
* Vorhersage des Durchsatzes und Lastmaß an Handwerten.

Die V2-Dateien liegen nur im Projektordner (`lagersimulation-planung/vormessung/v2`); fehlen sie (etwa in der CI), werden diese Teile übersprungen, die übrigen laufen immer."""

import importlib.util
import itertools
from fractions import Fraction
from pathlib import Path

import pytest

import dzo_kette as K
import dzo_messung as MS
import dzo_modell as M
import dzo_zufall as Z
import dzo_zuordnung as U

V2 = Path(__file__).resolve().parent.parent.parent / "lagersimulation-planung" / "vormessung" / "v2"


def _v2(name):
    pfad = V2 / (name + ".py")
    if not pfad.is_file():
        pytest.skip("Modell V2 nicht vorhanden (%s)" % pfad.name)
    spec = importlib.util.spec_from_file_location("v2_" + name, str(pfad))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- Kette: drei Wege
KETTEN_FAELLE = [
    (6, [2, 5], 0, 1, 3, [0.5, 0.5]),
    (6, [2, 5], 0, 2, 3, [0.5, 0.5]),
    (6, [2, 5], 0, 1, 3, [0.7, 0.3]),
    (6, [2, 5], 0, 2, 3, [0.9, 0.1]),
    (6, [2, 5], 0, 3, 2, [0.6, 0.4]),
    (6, [2, 5], 0, 6, 3, [0.5, 0.5]),
    (8, [3, 6], 1, 2, 3, [0.6, 0.4]),
]


@pytest.mark.parametrize("fall", KETTEN_FAELLE)
def test_kette_gleich_der_unabhaengigen_kette_aus_v2(fall):
    L, cpos, ps, q, r, ant = fall
    mein = K.durchsatz(L, cpos, ps, q, r, ant)
    x, verp, n, _ = _v2("exakt_kette").exakt(L, cpos, [ps], q, r, ant)
    assert mein["X"] == pytest.approx(x, rel=1e-9, abs=1e-12)
    assert mein["verpasser"] == pytest.approx(verp, rel=1e-9, abs=1e-12)
    assert mein["zustaende"] == n and mein["rest"] < 1e-12


BRUCH_FAELLE = [
    (4, [2, 3], 0, 1, 2, [Fraction(1, 2), Fraction(1, 2)]),
    (4, [2, 3], 0, 1, 2, [Fraction(1, 3), Fraction(2, 3)]),
    (4, [1, 3], 0, 1, 2, [Fraction(3, 4), Fraction(1, 4)]),
]


@pytest.mark.parametrize("fall", BRUCH_FAELLE)
def test_kette_gleitkomma_gleich_bruchrechnung(fall):
    L, cpos, ps, q, r, ant = fall
    xb, n, pi = K.durchsatz_bruch(L, cpos, ps, q, r, ant)
    assert sum(pi) == 1 and all(p >= 0 for p in pi) and n <= 200
    xf = K.durchsatz(L, cpos, ps, q, r, [float(a) for a in ant])
    assert xf["X"] == pytest.approx(float(xb), rel=1e-11) and xf["zustaende"] == n


def test_kette_gegen_simulation_im_band():
    for q, p0 in ((1, 0.5), (2, 0.7), (3, 0.9)):
        k = MS.kette_gegen_simulation(q, p0, seeds=range(13800, 13840), T=20000)
        assert abs(k["z"]) < 4.0 and abs(k["abstand_rel"]) < 0.01, (q, p0, k)


def test_kette_durchsatz_waechst_mit_q_und_bleibt_unter_der_rutschenkapazitaet():
    # gesättigte Stelle, zwei gleich belastete Rutschen mit r = 3: die Rutschen räumen zusammen höchstens 2 / 3 Pakete je Tick; mehr Platz in der Rutsche verringert die Verpasser
    xs = [K.durchsatz(6, [2, 5], 0, q, 3, [0.5, 0.5]) for q in (1, 2, 3, 6)]
    x = [d["X"] for d in xs]
    assert x == sorted(x) and len(set(x)) == 4 and x[-1] < 2 / 3
    v = [d["verpasser"] for d in xs]
    assert v == sorted(v, reverse=True) and min(v) > 0               # auch bei q = 6 bleibt die gesättigte Stelle über der Kapazität: die Rutschen laufen voll


# ---------------------------------------------------------------- Simulator gegen V2
def _konfigs(n):
    regeln = ("G", "K", "Z", "L", "P")
    out = []
    for i in range(n):
        s = (0.0, 0.4, 0.8, 1.0)[i % 4]
        w = Z.gewichte(s)
        a = U.zuordnung(regeln[i % 5], w, 12400 + i)
        par = M.std_par(k=(1, 2, 4)[i % 3], g=(1, 4)[i % 2], q=1 + (i * 3) % 4)
        E = M.eingaben(12400 + i, T=900, assign=a, w=w, r=(8, 16, 24)[i % 3], art=("geo", "det")[(i // 2) % 2], lam=(0.2, 0.5, 0.9)[i % 3])
        out.append((E, par))
    return out


def test_simulator_gleich_hub_sim_aus_v2_bei_gleichen_eingaben_30_konfigurationen():
    H = _v2("hub_sim")
    for E, par in _konfigs(30):
        a = M.lauf(E, par, 900)
        b = H.lauf(E, par, 900)
        for key in ("ind", "disc", "loaded", "miss"):
            assert a[key] == b[key], key


def test_simulator_ohne_rutschenbegrenzung_gleich_dem_vorgaenger_aus_v2():
    v0 = _v2("v0_vorgaenger")
    for E, par in _konfigs(30):
        par = dict(par, q=10 ** 6)
        res = M.lauf(E, par, 900, bis_leer=True, kappe=10 ** 6)
        assert sum(res["miss"]) == 0
        assert res["loaded"] == v0.v0_lauf(E, par)


# ---------------------------------------------------------------- Zuordnung gegen Aufzählung
def _beste_aufzaehlung(w, C):
    """Kleinstes größtes Lastmaß (Summe der Gewichte je Rutsche) über alle C^D Zuordnungen."""
    best = None
    for a in itertools.product(range(C), repeat=len(w)):
        last = [0.0] * C
        for d, c in enumerate(a):
            last[c] += w[d]
        m = max(last)
        best = m if best is None or m < best else best
    return best


@pytest.mark.parametrize("s", (0.0, 0.5, 1.0, 1.5))
def test_lpt_gegen_aufzaehlung_und_grahams_schranke(s):
    for D, C in ((6, 3), (7, 3), (8, 2), (8, 4)):
        w = Z.gewichte(s, D)
        a = U.zuordnung("L", w, C=C)
        last = U.anteile(a, w, C)
        opt = _beste_aufzaehlung(w, C)
        assert max(last) >= opt - 1e-12
        assert max(last) <= (4 / 3 - 1 / (3 * C)) * opt + 1e-12                    # Graham 1969
        assert U.zuordnung("L", w, C=C) == MS.lpt_referenz(w, C)


def test_untere_schranke_gilt_fuer_jede_zuordnung_und_wird_von_lpt_naeher_erreicht_als_von_k():
    D, C = 6, 3
    for s in (0.0, 0.6, 1.2):
        w = Z.gewichte(s, D)
        u_stern = U.untere_schranke(w, [24] * C)
        for a in itertools.product(range(C), repeat=D):
            assert U.lastmass(U.anteile(list(a), w, C), 24) >= u_stern - 1e-9
        assert U.lastmass(U.anteile(U.zuordnung("L", w, C=C), w, C), 24) <= U.lastmass(U.anteile(U.zuordnung("K", w, C=C), w, C), 24) + 1e-12


def test_gewichte_summe_eins_und_zipf_verhaeltnis_an_handwerten():
    w = Z.gewichte(1.0, 4)
    assert sum(w) == pytest.approx(1.0, abs=1e-15)
    assert [x / w[0] for x in w] == pytest.approx([1.0, 1 / 2, 1 / 3, 1 / 4], rel=1e-12)
    assert Z.gewichte(0.0, 5) == pytest.approx([0.2] * 5)


# ---------------------------------------------------------------- Vorhersage und Lastmaß
def test_vorhersage_an_handwerten():
    assert U.vorhersage(0.6, 12, 24, 0.4) == pytest.approx(1 / (0.4 * 24))        # heißeste Rutsche begrenzt
    assert U.vorhersage(0.6, 12, 24, 0.05) == pytest.approx(0.5)                  # Rutschenkapazität C / r
    assert U.vorhersage(0.3, 12, 24, 0.05) == pytest.approx(0.3)                  # Ankünfte
    assert U.lastmass([0.4, 0.3, 0.3], 24) == pytest.approx(9.6) and U.lastmass([0.4, 0.3], [24, 40]) == pytest.approx(12.0)


def test_gemessener_durchsatz_der_gesaettigten_heissen_rutsche_liegt_bei_der_vorhersage():
    """Unabhängig nachgerechnet: unter K, s = 1 und Überlast ist die Rutsche 0 gesättigt, ihre Räumungen je Tick sind nahe 1 / r (Band der Vormessung nicht benutzt)."""
    kz, res, E = M.lauf_offen(12300, s=1.0, regel="K", q=4, r=24, art="det", rho=1.2, T=16000)
    raeum0 = sum(1 for i, c in enumerate(res["chute_of"]) if c == 0 and 4000 <= res["loaded"][i] < 16000) / 12000.0
    assert raeum0 == pytest.approx(1 / 24, rel=0.03)
