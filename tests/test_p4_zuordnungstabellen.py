"""Kante P2 -> P4 (PLAN-P4 §6a): die Zuordnungstabellen der Regeln G, K, L und P aus `drehkreuz-gesamt-demo` (Datei `dkg_scenario.py`, Funktion
`zuordnung(regel, w, seed, zaehlgrenze, n_rutschen)`) stimmen mit denen dieses Kerns exakt überein: Zipf-Schiefe s in {0; 0,5; 1; 1,5}, je 40 Zufalls-Seeds (12200 bis 12239),
G mit der Standard-Zählgrenze 3. Regel Z ist eine Zufallsbelegung mit anderen Zufallsströmen: dort wird nur der Aufbau geprüft (Permutation der Ziele, drei Ziele je Rutsche),
und dass die Tabellen Zufalls-Seed für Zufalls-Seed NICHT gleich sind, ist erwartet.

Die Datei von P4 wird nur gelesen (importlib), nie geändert. Fehlt der Ordner `drehkreuz-gesamt-demo` (etwa in der CI), überspringt sich der Test.
Die Hilfsmodule von P4 heißen `dkg_*` und kollidieren nicht mit den Namen dieses Kerns; der Importpfad wird nur für die Dauer des Ladens erweitert."""

import importlib.util
import sys
from pathlib import Path

import pytest

import dzo_zufall as Z
import dzo_zuordnung as U

P4 = Path(__file__).resolve().parent.parent.parent / "drehkreuz-gesamt-demo"
S_WERTE = (0.0, 0.5, 1.0, 1.5)
SEEDS = range(12200, 12240)


def _p4():
    datei = P4 / "dkg_scenario.py"
    if not datei.is_file():
        pytest.skip("drehkreuz-gesamt-demo/dkg_scenario.py nicht vorhanden (Kante P2 -> P4 wird dann nicht geprüft)")
    vorher = set(sys.modules)
    sys.path.insert(0, str(P4))
    try:
        spec = importlib.util.spec_from_file_location("p4_dkg_scenario", str(datei))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(P4))
        for name in set(sys.modules) - vorher:
            if name.startswith("dkg_"):
                sys.modules.pop(name, None)
    return mod


@pytest.fixture(scope="module")
def p4():
    return _p4()


def test_g_k_l_p_gleich_der_p4_fassung_640_vergleiche(p4):
    zaehl = 0
    for s in S_WERTE:
        w2, w4 = Z.gewichte(s), p4.gewichte(s)
        for sd in SEEDS:
            for regel in ("G", "K", "L", "P"):
                assert list(p4.zuordnung(regel, w4, sd)) == U.zuordnung(regel, w2, sd), (s, sd, regel)
                zaehl += 1
    assert zaehl == 640


def test_z_ist_in_beiden_kernen_eine_zufallsbelegung_mit_drei_zielen_je_rutsche_aber_nicht_zufalls_seed_gleich(p4):
    verschieden = 0
    for s in S_WERTE:
        w2, w4 = Z.gewichte(s), p4.gewichte(s)
        for sd in SEEDS:
            a, b = list(U.zuordnung("Z", w2, sd)), list(p4.zuordnung("Z", w4, sd))
            for t in (a, b):
                assert len(t) == 36 and sorted(t.count(c) for c in range(12)) == [3] * 12
            verschieden += a != b
    assert verschieden == 160          # erwartet: andere Zufallsströme, also in jedem der 160 Vergleiche verschieden
