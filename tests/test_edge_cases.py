"""Randfälle der Kernroutinen (DEMO-PLAYBOOK §12): weniger Ziele als Rutschen, eine Rutsche, Gleichstände, ungültige Eingaben, leere und entartete Läufe,
Zufallstabellen an ihren Enden."""

import pytest

import dzo_algorithm as A
import dzo_modell as M
import dzo_pruefer as P
import dzo_zufall as Z
import dzo_zuordnung as U


# ---------------------------------------------------------------- Zuordnung
def test_ein_ziel_und_eine_rutsche():
    for regel in ("G", "K", "Z", "L", "P"):
        assert U.zuordnung(regel, [1.0], 12200, C=1) == [0], regel


def test_weniger_ziele_als_rutschen_jedes_ziel_bekommt_eine_eigene_rutsche_unter_g_und_l():
    w = Z.gewichte(0.6, 5)
    for regel in ("G", "L"):
        a = U.zuordnung(regel, w, C=12)
        assert sorted(a) == list(range(5)), regel                  # LPT: die fünf leeren Rutschen mit den kleinsten Nummern, schwerstes Ziel zuerst


def test_gleich_viele_ziele_wie_rutschen_ist_eine_permutation():
    w = Z.gewichte(0.8, 12)
    for regel in ("G", "L", "Z"):
        assert sorted(U.zuordnung(regel, w, 12200, C=12)) == list(range(12)), regel
    assert U.zuordnung("K", w, C=12) == list(range(12))


def test_gleichstand_der_gewichte_geht_nach_dem_kleineren_zielindex_und_der_kleineren_rutsche():
    assert U.zuordnung("L", [0.25] * 4, C=2) == [0, 1, 0, 1]
    assert U.zuordnung("L", [0.25] * 4, C=4) == [0, 1, 2, 3]
    assert U.zuordnung("G", [0.25] * 4, C=2, zaehlgrenze=2) == [0, 1, 0, 1]


def test_zaehlgrenze_zu_klein_ist_ein_fehler_und_genau_ausreichend_ist_erlaubt():
    with pytest.raises(ValueError):
        U.zuordnung("G", Z.gewichte(0.6), C=12, zaehlgrenze=2)
    a = U.zuordnung("G", Z.gewichte(0.6), C=12, zaehlgrenze=3)
    assert max(a.count(c) for c in range(12)) == 3 and min(a.count(c) for c in range(12)) == 3


def test_zaehlgrenze_unendlich_gleich_l_und_standard_ist_aufgerundet_d_durch_c():
    w = Z.gewichte(1.0)
    assert U.zuordnung("G", w, zaehlgrenze=U.UNENDLICH) == U.zuordnung("L", w)
    assert U.zuordnung("G", w) == U.zuordnung("G", w, zaehlgrenze=3)
    assert U.je_rutsche(37, 12) == 4 and U.je_rutsche(36, 12) == 3 and U.je_rutsche(1, 12) == 1


def test_unbekannte_regel_p_ohne_teilerfremden_schritt_und_lr_ohne_speeds_sind_fehler():
    with pytest.raises(ValueError):
        U.zuordnung("Q", [1.0])
    with pytest.raises(ValueError):
        U.zuordnung("P", Z.gewichte(0.6), C=10)
    with pytest.raises(ValueError):
        U.zuordnung("Lr", Z.gewichte(0.6))
    with pytest.raises(ValueError):
        U.zuordnung("Kl", Z.gewichte(0.6))


def test_z_ist_fuer_gleichen_zufalls_seed_gleich_und_fuer_andere_meist_anders():
    w = Z.gewichte(0.6)
    assert U.zuordnung("Z", w, 12200) == U.zuordnung("Z", w, 12200)
    assert len({tuple(U.zuordnung("Z", w, sd)) for sd in range(12300, 12310)}) >= 9
    for sd in range(12300, 12310):
        a = U.zuordnung("Z", w, sd)
        assert all(a.count(c) == 3 for c in range(12))


def test_lagen_sind_neun_permutationen_und_die_zufaelligen_haengen_an_der_nummer():
    for nr in (0, 1, 2):
        ls = U.lagen(12, nr)
        assert len(ls) == 9 and all(sorted(p) == list(range(12)) for p in ls)
        assert ls[0] == list(range(12)) and ls[1] == [(5 * i) % 12 for i in range(12)]
    assert U.lagen(12, 0) == U.lagen(12, 0) and U.lagen(12, 0)[2:] != U.lagen(12, 1)[2:]
    assert U.lagen(12, 0, raster_seed=1)[2:] != U.lagen(12, 0)[2:]


# ---------------------------------------------------------------- Zufallsgrößen
def test_gewichte_ein_ziel_und_s_null():
    assert list(Z.gewichte(0.0, 1)) == [1.0] and sum(Z.gewichte(0.6, 1)) == pytest.approx(1.0)
    assert Z.gewichte(0.0, 36) == pytest.approx([1 / 36] * 36)


def test_ankuenfte_bei_rate_null_sind_leer_und_bei_hoher_rate_nicht_leer():
    assert Z.ankuenfte(12200, 1000, 0.0) == []
    a = Z.ankuenfte(12200, 1000, 3.0)
    assert len(a) > 2500 and a == sorted(a) and min(a) >= 0 and max(a) < 1000


def test_raeumzeit_eins_ist_immer_eins_und_det_ist_konstant():
    assert set(Z.raeumzeiten(12200, 0, 1, "geo", 200)) == {1}
    assert set(Z.raeumzeiten(12200, 0, 24, "det", 200)) == {24}
    geo = Z.raeumzeiten(12200, 0, 24, "geo", 20000)
    assert min(geo) >= 1 and sum(geo) / len(geo) == pytest.approx(24, rel=0.05)


def test_ziele_im_letzten_schwellenintervall_werden_nicht_ueber_das_ende_hinausgezogen():
    d = Z.zieh_ziele(12200, 5000, Z.gewichte(1.0))
    assert min(d) >= 0 and max(d) <= 35


# ---------------------------------------------------------------- Läufe
def test_eine_rutsche_eine_stelle_q_gleich_1():
    par = {"L": 6, "C": 1, "k": 1, "g": 1, "q": 1, "cpos": [3], "spos": [0]}
    E = M.eingaben(12200, T=500, assign=[0], w=(1.0,), r=2, art="geo", C=1, lam=0.2)
    res = M.lauf(E, par, 500, bis_leer=True, kappe=100000)
    assert res["leer"] and P.pruefe(E, par, res) == []
    assert all(res["disc"][i] - res["ind"][i] == 3 + 6 * res["miss"][i] for i in range(len(E["arr"])))


def test_ein_paket_ohne_wartezeit_geht_in_der_ersten_gelegenheit_in_den_ring():
    par = M.std_par()
    E = {"arr": [10], "chute": [3], "svc": [[5]] * 12, "zd": [0]}
    res = M.lauf(E, par, 200, bis_leer=True, kappe=200)
    assert res["ind"] == [10] and res["stat"][0] in range(4)
    d = (par["cpos"][3] - par["spos"][res["stat"][0]]) % 60
    assert res["disc"] == [10 + d] and res["loaded"] == [10 + d + 5] and res["miss"] == [0]


def test_ankunft_im_letzten_tick_wird_noch_eingegeben_aber_nicht_entnommen():
    par = M.std_par()
    E = {"arr": [99], "chute": [11], "svc": [[3]] * 12, "zd": [0]}
    res = M.lauf(E, par, 100)
    assert res["ind"][0] == 99 and res["disc"][0] == -1 and res["loaded"][0] == -1 and res["in_ring"] == 1 and res["queue"] == 0
    assert P.pruefe(E, par, res) == []


def test_kennzahlen_f_ring_und_verpasser_an_einem_handlauf():
    res = {"ind": [10, 20, 30], "disc": [15, 90, -1], "miss": [0, 1, 0], "fenster": 6, "t_ende": 100}
    kz = M.kennzahlen_offen(res, warm=0, T=100, tail=0)
    assert kz["X"] == 0.06 and kz["n_fenster"] == 3
    assert kz["f"] == pytest.approx(1 / 3) and kz["verpasser"] == pytest.approx(1 / 3) and kz["ring"] == pytest.approx((5 + 70) / 2)
    kz = M.kennzahlen_offen(res, warm=15, T=100, tail=15)                        # Fenster [15, 85] enthält nur das Paket mit Eingabe 20 und 30
    assert kz["n_fenster"] == 2


def test_simuliere_liefert_alle_felder_und_ist_reproduzierbar():
    k = {"seed": 14001, "s": 0.6, "T": 1200, "warm": 300, "tail": 100}
    a, b = A.simuliere(k), A.simuliere(k)
    assert a == b and len(a["zuordnung"]) == 36 and a["lam"] == pytest.approx(1.2 * 12 / 24)
    for feld in ("ankuenfte_hash", "ziele_hash", "raeumzeiten_hash", "ind_hash", "disc_hash", "loaded_hash", "miss_hash", "stat_hash"):
        assert len(a[feld]) == 64
    assert A.simuliere(dict(k, seed=14002)) != a
    assert A.simuliere(dict(k, regel="K"))["ankuenfte_hash"] == a["ankuenfte_hash"]            # Stromtrennung: andere Zuordnung, gleiche Ankünfte
    assert A.simuliere(dict(k, regel="K"))["ziele_hash"] == a["ziele_hash"]


def test_hash_liste_geschachtelt_und_stabil():
    assert A.hash_liste([1, 2, 3]) == A.hash_liste((1, 2, 3))
    assert A.hash_liste([[1, 2], [3]]) != A.hash_liste([[1], [2, 3]])
    assert A.hash_liste_text([1, [2, 3]]) == "[1,[2,3]]" and A.hash_liste_text(7) == "7" and A.hash_liste_text(True) == "1"
    assert A.hash_liste([]) == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"                  # SHA-256 der leeren Zeichenkette
