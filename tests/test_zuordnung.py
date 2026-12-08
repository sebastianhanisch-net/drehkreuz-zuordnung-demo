"""Zuordnung Ziel -> Rutsche: Regeln G, K, Z, P, L, Lr, Kl, Lz gegen Handrechnung, Aufzählung und Eigenschaften; Lastmaß, untere Schranke, Lagen."""

import itertools
from fractions import Fraction as Fr

import pytest

import dzo_zufall as Z
import dzo_zuordnung as U

W36 = {s: Z.gewichte(s) for s in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)}


def test_g_handrechnung_vier_ziele_zwei_rutschen():
    w = [Fr(4, 10), Fr(3, 10), Fr(2, 10), Fr(1, 10)]
    assert U.zuordnung("G", w, C=2) == [0, 1, 1, 0]                      # a, d auf Rutsche 0 (0,5), b, c auf Rutsche 1 (0,5)
    assert U.anteile(U.zuordnung("G", w, C=2), w, 2) == [Fr(1, 2), Fr(1, 2)]
    assert U.zuordnung("K", w, C=2) == [0, 0, 1, 1]
    assert U.anteile(U.zuordnung("K", w, C=2), w, 2) == [Fr(7, 10), Fr(3, 10)]


def test_g_ist_die_lpt_regel_mit_zaehlgrenze_drei_und_l_ohne_grenze_bei_36_zielen():
    for s, w in W36.items():
        g, l_ = U.zuordnung("G", w), U.zuordnung("L", w)
        assert all(g.count(c) == 3 for c in range(12))                    # 12 mal 3 = 36: die Grenze erzwingt die Gleichzahl
        assert max(U.anteile(l_, w, 12)) <= max(U.anteile(g, w, 12)) + 1e-15        # ohne Grenze nie schlechter (größter Anteil)


def test_g_mit_zaehlgrenze_unendlich_ist_l_und_zaehlgrenze_4_ist_ab_s_0_6_gleich_l():
    for w in W36.values():
        assert U.zuordnung("G", w, zaehlgrenze=U.UNENDLICH) == U.zuordnung("L", w)
    # ohne Zählgrenze legt L bei starker Schiefe mehr als 3 Ziele auf eine Rutsche (die schwersten Rutschen bleiben mit wenigen Zielen leicht belastet)
    assert any(max(U.zuordnung("L", W36[s]).count(c) for c in range(12)) > 3 for s in (0.6, 0.8, 1.0))
    # Z4 (Negativkontrolle der Spalte): z = 4 verschieden von z = 3 für mindestens ein s; sonst wäre die Spalte tot
    assert any(U.zuordnung("G", w, zaehlgrenze=4) != U.zuordnung("G", w, zaehlgrenze=3) for w in W36.values())


def test_s_0_alle_regeln_ausser_k_p_z_geben_dieselben_lasten_je_rutsche():
    w = W36[0.0]
    for regel in ("G", "L", "K", "Z", "P"):
        m = U.anteile(U.zuordnung(regel, w, 12200), w, 12)
        assert all(abs(x - 1 / 12) < 1e-12 for x in m), regel
    assert U.zuordnung("G", w) == U.zuordnung("L", w)


def test_k_und_p_haben_dieselbe_last_je_rutsche_aber_andere_lage():
    for w in W36.values():
        k, p = U.zuordnung("K", w), U.zuordnung("P", w)
        assert sorted(U.anteile(k, w, 12)) == sorted(U.anteile(p, w, 12))
        assert k != p and sorted(p) == sorted(k)
        assert p == [(5 * (d // 3)) % 12 for d in range(36)]


def test_z_ist_je_seed_eine_gleichzahl_permutation_und_haengt_am_seed():
    w = W36[0.6]
    z1, z2, z1b = U.zuordnung("Z", w, 12200), U.zuordnung("Z", w, 12201), U.zuordnung("Z", w, 12200)
    assert z1 == z1b and z1 != z2
    assert all(z1.count(c) == 3 for c in range(12)) and all(z2.count(c) == 3 for c in range(12))
    assert len({tuple(U.zuordnung("Z", w, s)) for s in range(12200, 12250)}) == 50     # 50 Zufalls-Seeds, 50 verschiedene Zuordnungen


def test_z_verteilung_jedes_ziel_landet_gleich_oft_auf_jeder_rutsche():
    zaehl = [[0] * 12 for _ in range(36)]
    n = 2400
    for s in range(n):
        for d, c in enumerate(U.zuordnung("Z", W36[0.6], s)):
            zaehl[d][c] += 1
    for d in (0, 17, 35):
        for c in range(12):
            assert abs(zaehl[d][c] - n / 12) < 5 * (n / 12 * 11 / 12) ** 0.5


def test_regeln_geben_fuer_jedes_ziel_genau_eine_gueltige_rutsche():
    rv = [16, 32] * 6
    for regel in U.REGELN:
        a = U.zuordnung(regel, W36[0.6], 12200, 12, None, rv)
        assert len(a) == 36 and all(0 <= c < 12 for c in a), regel
        assert abs(sum(U.anteile(a, W36[0.6], 12)) - 1.0) < 1e-12, regel


def test_zaehlgrenze_je_rutsche_wird_nie_ueberschritten():
    for z in (3, 4, 6, 9):
        for w in W36.values():
            a = U.zuordnung("G", w, zaehlgrenze=z)
            assert max(a.count(c) for c in range(12)) <= z


def test_untere_schranke_gilt_fuer_jede_zuordnung_kleiner_instanzen_vollaufzaehlung():
    w = [Fr(4, 10), Fr(3, 10), Fr(2, 10), Fr(1, 10)]
    for rv in ([Fr(2), Fr(4)], [Fr(3), Fr(3)], [Fr(1), Fr(5)]):
        ustern = U.untere_schranke(w, rv)
        u_alle = [U.lastmass(U.anteile(list(a), w, 2), rv) for a in itertools.product(range(2), repeat=4)]
        assert min(u_alle) >= ustern
        lr = U.zuordnung("Lr", w, C=2, speeds=rv)
        assert U.lastmass(U.anteile(lr, w, 2), rv) >= min(u_alle)


def test_lpt_ist_nicht_schlechter_als_4_drittel_des_optimums_bei_gleichen_rutschen_aufzaehlung():
    # Graham-Schranke der LPT-Regel (4/3 - 1/(3m)) als Gegenprobe der Regel L auf kleinen Instanzen (Aufzählung des Optimums)
    import random

    rng = random.Random(5)
    for _ in range(60):
        D, C = rng.randint(3, 7), rng.randint(2, 3)
        w = [Fr(rng.randint(1, 9)) for _ in range(D)]
        opt = min(max(sum(w[d] for d in range(D) if a[d] == c) for c in range(C)) for a in itertools.product(range(C), repeat=D))
        lpt = max(U.anteile(U.zuordnung("L", w, C=C), w, C))
        assert lpt >= opt
        assert lpt <= (Fr(4, 3) - Fr(1, 3 * C)) * opt


def test_lr_mit_gleichen_raeumzeiten_gleich_l_und_kl_legt_schwerste_auf_langsamste():
    for w in W36.values():
        assert U.zuordnung("Lr", w, speeds=[24] * 12) == U.zuordnung("L", w)
    rv = [16, 32] * 6
    kl = U.zuordnung("Kl", W36[0.6], speeds=rv)
    schwerste = [d for d in range(3)]
    assert all(rv[kl[d]] == 32 for d in schwerste)                        # die drei schwersten Ziele liegen auf langsamen Rutschen
    assert kl[0] == kl[1] == kl[2] == 11                                  # Gleichstand der Räumzeit: größere Nummer zuerst


def test_lz_zufaelliger_gleichstand_haengt_am_seed_und_aendert_die_last_nicht_beim_s_0():
    w = W36[0.0]
    zuord = {tuple(U.zuordnung("Lz", w, s)) for s in range(12200, 12216)}
    assert len(zuord) > 1                                                 # bei s = 0 entscheidet nur der Gleichstand
    assert all(abs(max(U.anteile(list(a), w, 12)) - 1 / 12) < 1e-12 for a in zuord)
    assert U.zuordnung("Lz", W36[0.6], 12200) == U.zuordnung("Lz", W36[0.6], 12200)


def test_gleichstand_rang_ist_permutation():
    for s in (12200, 12201):
        r = U.gleichstand_rang(12, s)
        assert sorted(r) == list(range(12))


def test_lagen_sind_neun_permutationen_mit_id_und_p_vorn_und_unabhaengig_von_nummer_zu_nummer():
    for nr in (0, 5):
        lg = U.lagen(12, nr)
        assert len(lg) == 9 and lg[0] == list(range(12)) and lg[1] == [(5 * i) % 12 for i in range(12)]
        assert all(sorted(p) == list(range(12)) for p in lg)
    assert U.lagen(12, 0)[2:] != U.lagen(12, 1)[2:] and U.lagen(12, 0) == U.lagen(12, 0)


def test_lage_id_bei_k_ist_k_und_jede_lage_erhaelt_die_lastprofile():
    w = W36[0.8]
    k = U.zuordnung("K", w)
    assert U.lage_zuordnung(k, list(range(12))) == k
    for perm in U.lagen(12, 3):
        a = U.lage_zuordnung(k, perm)
        assert sorted(U.anteile(a, w, 12)) == sorted(U.anteile(k, w, 12))


def test_lastmass_vorhersage_und_zweiter_weg_ueber_ausgezaehlte_ziele():
    w = W36[0.6]
    a = U.zuordnung("G", w)
    m = U.anteile(a, w, 12)
    assert U.lastmass(m, 24) == pytest.approx(max(m) * 24)
    assert U.lastmass(m, [24] * 12) == pytest.approx(max(m) * 24)
    # zweiter Weg (Orakel gegen die Definition): größter Anteil aus gezogenen Zielen eines langen Laufs, als Band
    zd = Z.zieh_ziele(12200, 80000, w)
    gez = [0] * 12
    for d in zd:
        gez[a[d]] += 1
    assert abs(max(gez) / 80000 - max(m)) < 4 * (max(m) * (1 - max(m)) / 80000) ** 0.5
    assert U.vorhersage(0.6, 12, 24, 0.12) == pytest.approx(min(0.6, 0.5, 1 / (0.12 * 24)))


def test_randfaelle_fehler_statt_stiller_loesung():
    w = W36[0.6]
    with pytest.raises(ValueError):
        U.zuordnung("G", w, zaehlgrenze=2)                                 # 2 * 12 = 24 < 36 Ziele
    with pytest.raises(ValueError):
        U.zuordnung("Lr", w)                                               # Räumzeiten fehlen
    with pytest.raises(ValueError):
        U.zuordnung("Kl", w)
    with pytest.raises(ValueError):
        U.zuordnung("X", w)
    with pytest.raises(ValueError):
        U.nachbar(36, 10)                                                  # Schritt 5 und 10 Rutschen nicht teilerfremd
    assert U.zuordnung("G", w, zaehlgrenze=3) == U.zuordnung("G", w)       # 3 * 12 = 36: Grenze genau gleich der Zielzahl ist erlaubt (inklusive)


def test_ein_ziel_und_eine_rutsche():
    assert U.zuordnung("G", [1.0], C=1) == [0]
    assert U.zuordnung("L", [Fr(1)], C=3) == [0]
    assert U.zuordnung("K", [0.5, 0.5], C=1) == [0, 0]
