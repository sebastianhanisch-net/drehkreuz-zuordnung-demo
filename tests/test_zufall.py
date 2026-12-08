"""Zufall des Kerns: Ströme je (Zufalls-Seed, Zweck, Nummer), Zipf-Gewichte, Poisson-Ankünfte je Tick, geometrische Räumzeiten, Ziele (Orakel: exakte Brüche)."""

import math
from fractions import Fraction

import pytest

import dzo_zufall as Z


def test_strom_ist_deterministisch_und_je_zweck_und_nummer_verschieden():
    a = [Z.strom(12200, Z.ZWECK_ANKUNFT, 0).next_u64() for _ in range(2)]
    assert a[0] == a[1]
    erste = {Z.strom(12200, zw, nr).next_u64() for zw in range(1, 9) for nr in range(12)}
    assert len(erste) == 8 * 12                                   # alle 96 Ströme beginnen verschieden
    assert Z.strom(12200, 1, 0).next_u64() != Z.strom(12201, 1, 0).next_u64()


def test_strome_sind_unkorreliert_genug_gleiche_haelfte_unter_0_5():
    # Zwei Ströme mit benachbarten Nummern: Anteil der Ziehungen unter 0,5 nahe 0,5 (grober Plausibilitätstest, keine Zufallsgütetest)
    for nr in (0, 1, 2):
        g = Z.strom(12200, Z.ZWECK_RAEUMZEIT, nr)
        u = [g.random() for _ in range(4000)]
        assert abs(sum(x < 0.5 for x in u) / 4000 - 0.5) < 0.03


def test_gewichte_summe_eins_und_monoton_und_gleichverteilt_bei_s_0():
    for s in (0.0, 0.2, 0.6, 1.0):
        w = Z.gewichte(s)
        assert len(w) == 36 and abs(sum(w) - 1.0) < 1e-15
        assert all(w[i] >= w[i + 1] for i in range(35))
    assert set(Z.gewichte(0.0)) == {1 / 36}
    w1 = Z.gewichte(1.0)
    harm = sum(Fraction(1, d + 1) for d in range(36))
    for d in (0, 1, 5, 35):
        assert abs(w1[d] - float(Fraction(1, d + 1) / harm)) < 1e-15     # Orakel: exakte Brüche bei s = 1
    assert abs(Z.gewichte(0.6)[0] - 1 / sum((d + 1) ** -0.6 for d in range(36))) < 1e-12   # Gleitkomma als grobe Gegenprobe


def test_gewichte_s_als_ganze_zahl_und_float_gleich():
    assert Z.gewichte(1) == Z.gewichte(1.0) and Z.gewichte(0) == Z.gewichte(0.0)


def test_ziele_haeufigkeiten_folgen_den_gewichten():
    w = Z.gewichte(0.8)
    zd = Z.zieh_ziele(12200, 60000, w)
    assert min(zd) >= 0 and max(zd) <= 35
    for d in (0, 1, 10, 35):
        p = w[d]
        n = zd.count(d)
        assert abs(n - 60000 * p) < 5 * math.sqrt(60000 * p * (1 - p))      # 5 Standardabweichungen


def test_ziele_randfall_u_gleich_obere_grenze_landet_beim_letzten_ziel():
    # Schwellen enden bei der Summe der Gewichte (kann knapp unter 1 liegen): ein Wert darüber geht auf das letzte Ziel
    cum = Z.ziel_schwellen(Z.gewichte(0.6))
    assert cum[-1] <= 1.0 + 1e-12
    from bisect import bisect_right

    assert min(bisect_right(cum, 1.0), 35) == 35


def test_poisson_tabelle_ist_aufsteigend_und_endet_bei_2_hoch_53():
    for lam in (0.0, 0.05, 0.6, 1.2, 3.0):
        tab = Z.poisson_tabelle(lam)
        assert all(a <= b for a, b in zip(tab, tab[1:])) and tab[-1] == 1 << 53
    assert Z.poisson_tabelle(0.0) == (1 << 53,)
    p0 = Z.poisson_tabelle(0.6)[0] / (1 << 53)
    assert abs(p0 - math.exp(-0.6)) < 1e-15                                  # Orakel: exp aus der C-Bibliothek, nur zur Gegenprobe im Test


def test_ankuenfte_mittel_und_streuung_je_tick_wie_poisson():
    for lam in (0.2, 0.6, 1.2):
        T = 40000
        arr = Z.ankuenfte(12200, T, lam)
        assert arr == sorted(arr) and (not arr or (0 <= arr[0] and arr[-1] < T))
        zaehl = [0] * T
        for a in arr:
            zaehl[a] += 1
        m = sum(zaehl) / T
        var = sum((c - m) ** 2 for c in zaehl) / (T - 1)
        assert abs(m - lam) < 4 * math.sqrt(lam / T)                        # Mittel je Tick
        assert 0.93 < var / m < 1.07                                         # Dispersion (Fano) nahe 1: Poisson


def test_ankuenfte_ohne_last_sind_leer_und_nummern_trennen_die_stroeme():
    assert Z.ankuenfte(12200, 1000, 0.0) == []
    assert Z.ankuenfte(12200, 1000, 0.3, nr=0) != Z.ankuenfte(12200, 1000, 0.3, nr=1)


def test_raeum_tabelle_geometrische_verteilung_gegen_exakte_brueche():
    for r in (1, 2, 3, 16, 24, 36):
        tab = Z.raeum_tabelle(r)
        assert tab[-1] == 1 << 53 and all(a <= b for a, b in zip(tab, tab[1:]))
        for j in (0, 1, 4):
            if j < len(tab) - 1:
                exakt = (1 << 53) * (1 - (1 - Fraction(1, r)) ** (j + 1))
                assert abs(tab[j] - exakt) <= 1                              # auf eine Einheit der letzten Stelle genau
    assert Z.raeum_tabelle(1) == (1 << 53,)


def test_raeumzeiten_mittel_mindestens_eins_und_det_konstant():
    for r in (1, 4, 16, 24, 32):
        x = Z.raeumzeiten(12200, 3, r, "geo", 30000)
        assert min(x) >= 1
        mean = sum(x) / len(x)
        sd = math.sqrt(r * (r - 1)) if r > 1 else 0.0                        # Standardabweichung der geometrischen Verteilung: sqrt(1 - p) / p
        assert abs(mean - r) <= 5 * sd / math.sqrt(len(x)) + 1e-12, (r, mean)
    assert Z.raeumzeiten(12200, 0, 24, "det", 5) == [24] * 5
    with pytest.raises(ValueError):
        Z.raeumzeiten(12200, 0, 24, "xyz", 5)
    with pytest.raises(ValueError):
        Z.raeum_tabelle(0)


def test_raeumzeiten_prefix_haengt_nicht_an_der_laenge():
    assert Z.raeumzeiten(12200, 2, 24, "geo", 10) == Z.raeumzeiten(12200, 2, 24, "geo", 50)[:10]
    assert Z.raeumzeiten(12200, 2, 24, "geo", 10) != Z.raeumzeiten(12200, 3, 24, "geo", 10)
