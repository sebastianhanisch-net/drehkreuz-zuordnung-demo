"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Schwelle an ihrer Grenze (inklusive), jede genannte Zahl und Zähleinheit im Text, jeder Zweig.
Die Verdikte sind reine Funktionen in `dzo_evaluation.py` (Eingabe Zahlen, nie Zufalls-Seeds)."""

import math

import pytest

import dzo_evaluation as ev


# ---------------------------------------------------------------- Lage: Durchsatz
def test_lage_durchsatz_schwelle_2_prozent_ist_inklusive():
    assert ev.verdikt_lage_durchsatz(0.6, 2.0, 9, 8)[0] == "success"
    assert ev.verdikt_lage_durchsatz(0.6, 2.0000001, 9, 8)[0] == "warning"
    assert ev.verdikt_lage_durchsatz(0.6, 0.0, 9, 8)[0] == "success"


def test_lage_durchsatz_nennt_s_lagen_abweichung_und_zufalls_seeds():
    art, text = ev.verdikt_lage_durchsatz(0.8, 1.3, 9, 8)
    assert art == "success"
    assert "s = 0,8" in text and "9 Lagen" in text and "1,3 %" in text
    assert "8 Zufalls-Seeds" in text


def test_lage_durchsatz_mit_strom_an_der_rutschennummer_ist_nur_info_und_nennt_rauschen():
    art, text = ev.verdikt_lage_durchsatz(0.8, 5.8, 9, 8, strom_an="rutschennummer")
    assert art == "info" and "Zufallsrauschen" in text and "kein Lage-Effekt" in text and "5,8 %" in text


def test_lage_durchsatz_warnung_nennt_die_schwelle_als_ganze_zahl():
    art, text = ev.verdikt_lage_durchsatz(1.0, 3.0, 9, 8)
    assert art == "warning" and "mehr als 2 %" in text and "3,0 %" in text


# ---------------------------------------------------------------- Lage: Ringfahrzeit
def test_lage_ring_bei_s_null_ist_info_mit_der_null_des_rauschens():
    art, text = ev.verdikt_lage_ring(0.0, 7.5, 7.5, "N", 0, 4)
    assert art == "info" and "Null des Rauschens" in text and "7,5 %" in text and "9 Lagen" in text


def test_lage_ring_regime_n_schwelle_20_prozent_ist_inklusive_und_zaehleinheit_steht_dabei():
    art, text = ev.verdikt_lage_ring(0.8, 20.0, 3.0, "N", 5, 12)
    assert art == "success" and "5 von 12 Einstellungen" in text and "20,0 %" in text and "3,0 %" in text
    assert ev.verdikt_lage_ring(0.8, 19.99, 3.0, "N", 5, 12)[0] == "info"
    art, text = ev.verdikt_lage_ring(0.8, 12.3, 3.0, "N", 5, 12)
    assert art == "info" and "nur 12,3 %" in text and "5 von 12 Einstellungen" in text


def test_lage_ring_regime_r_ist_immer_info_und_nennt_die_ueberlast():
    for spanne in (0.0, 5.0, 50.0):
        art, text = ev.verdikt_lage_ring(0.8, spanne, 3.0, "R", 1, 12)
        assert art == "info" and "Überlast" in text and "1 von 12 Einstellungen" in text


# ---------------------------------------------------------------- Zählgrenze
def test_zaehlgrenze_schwelle_5_prozent_ist_inklusive():
    assert ev.verdikt_zaehlgrenze(0.8, 5.0, 1.0, 24, 8)[0] == "warning"
    art, text = ev.verdikt_zaehlgrenze(0.8, 4.99, 1.0, 24, 8)
    assert art == "info" and "unter 5 %" in text


def test_zaehlgrenze_text_nennt_alle_zahlen_und_einheiten():
    art, text = ev.verdikt_zaehlgrenze(0.4, 6.3, 2.5, 24, 8)
    assert art == "warning" and "s = 0,4" in text and "24 Einstellungen" in text and "8 Zufalls-Seeds" in text
    assert "6,3 %" in text
    assert "2,5 %" in text and "3 Ziele" in text and "4 kostet" in text


# ---------------------------------------------------------------- K gegen G und L
def test_k_abstand_info_nur_wenn_der_abstand_gegen_l_echt_groesser_ist():
    assert ev.verdikt_k_abstand(30.0, 30.1, 24, 12)[0] == "info"
    assert ev.verdikt_k_abstand(30.0, 30.0, 24, 12)[0] == "warning"      # gleich: die Grenze erklärt (einen Teil von) den Abstand
    assert ev.verdikt_k_abstand(30.0, 29.0, 24, 12)[0] == "warning"


def test_k_abstand_text_nennt_beide_abstaende_und_die_zaehlung():
    _, text = ev.verdikt_k_abstand(28.0, 35.5, 24, 17)
    assert "28,0 %" in text and "35,5 %" in text and "17 von 24 Einstellungen" in text and "Zählgrenze" in text


# ---------------------------------------------------------------- gemischte Räumzeiten
def test_gemischt_nennt_a_b_und_zufaelligen_gleichstand_mit_zellen_und_zufalls_seeds():
    art, text = ev.verdikt_gemischt(28.0, 50.9, 35.8, 12, 8)
    assert art == "info"
    for teil in ("28,0 %", "50,9 %", "35,8 %", "Anordnung A", "Anordnung B", "12 Zellen", "8 Zufalls-Seeds"):
        assert teil in text, teil


# ---------------------------------------------------------------- Vorhersage durch das Lastmaß
def test_vorhersage_schwelle_80_prozent_der_paare_ist_inklusive():
    assert ev.verdikt_vorhersage(0.98, 16, 20)[0] == "success"       # genau 0,8
    assert ev.verdikt_vorhersage(0.98, 15, 20)[0] == "warning"
    assert ev.verdikt_vorhersage(0.98, 20, 20)[0] == "success"


def test_vorhersage_ohne_paare_ist_eine_warnung_und_keine_division_durch_null():
    assert ev.verdikt_vorhersage(float("nan"), 0, 0)[0] == "warning"


def test_vorhersage_text_nennt_median_zaehlung_und_band():
    _, text = ev.verdikt_vorhersage(0.98, 48, 60)
    assert "0,98" in text and "48 von 60 Paaren" in text and "0,85" in text and "1,05" in text
    art, text = ev.verdikt_vorhersage(0.7, 47, 60)
    assert art == "warning" and "80 %" in text and "47 von 60 Paaren" in text


def test_vorhersage_48_von_60_ist_genau_die_schwelle():
    assert 48 / 60 >= ev.SCHWELLE_VORHERSAGE_ANTEIL
    assert ev.verdikt_vorhersage(1.0, 48, 60)[0] == "success" and ev.verdikt_vorhersage(1.0, 47, 60)[0] == "warning"


# ---------------------------------------------------------------- exakter kleiner Fall und Z
def test_exakt_gleichstand_ist_eine_warnung_und_nennt_drei_stellen():
    assert ev.verdikt_exakt(0.484, 0.470, 1)[0] == "success"
    art, text = ev.verdikt_exakt(0.470, 0.470, 2)
    assert art == "warning" and "q = 2" in text and "0,470" in text
    art, text = ev.verdikt_exakt(0.4844, 0.4701, 1)
    assert art == "success" and "0,484" in text and "0,470" in text and "q = 1" in text


def test_z_ist_immer_info_und_nennt_mittel_und_bereich_nie_als_einzelzahl():
    art, text = ev.verdikt_z(12.34, 3.0, 25.5, 200)
    assert art == "info" and "200 zufälligen Zuordnungen" in text and "12,3 %" in text and "3,0 bis 25,5 %" in text


# ---------------------------------------------------------------- Statistik und Hilfen
def test_zahl_mit_dezimalkomma_und_stellen():
    assert ev.zahl(1.5) == "1,5" and ev.zahl(0.25, 2) == "0,25" and ev.zahl(100, 0) == "100" and ev.zahl(-1.5) == "-1,5"


def test_zaehlung_nennt_einheit():
    assert ev.zaehlung(3, 24, "Einstellungen") == "3 von 24 Einstellungen"


def test_mittel_se_median_spanne_abstand_an_handwerten():
    m, se = ev.mittel_se([1, 2, 3, 4])
    assert m == 2.5 and se == pytest.approx(math.sqrt(5 / 3 / 4))
    assert ev.mittel_se([5]) == (5.0, 0.0)
    assert ev.median([3, 1, 2]) == 2.0 and ev.median([4, 1, 2, 3]) == 2.5
    with pytest.raises(ValueError):
        ev.median([])
    assert ev.spanne([8, 10, 12]) == pytest.approx(0.4) and ev.spanne([0, 0]) == 0.0
    assert ev.abstand(10.0, 7.0) == pytest.approx(0.3) and ev.abstand(0.0, 5.0) == 0.0 and ev.abstand(10.0, 12.0) == pytest.approx(-0.2)


def test_raenge_mit_gleichstaenden_und_spearman_an_handwerten():
    assert ev.raenge([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]
    assert ev.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert ev.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert math.isnan(ev.spearman([1, 1, 1], [1, 2, 3]))
    # Handrechnung mit Gleichstand: Ränge (1, 2,5, 2,5, 4) gegen (1, 2, 3, 4): r = 0,9486...
    assert ev.spearman([1, 2, 2, 4], [1, 2, 3, 4]) == pytest.approx(0.9486832980505138)


def test_nachweisbar_grenze_bei_vier_standardfehlern_und_se_null():
    assert ev.nachweisbar([1.0, 1.0, 1.0]) is True and ev.nachweisbar([0.0, 0.0]) is False
    d = [1.0, 1.1, 0.9, 1.0]
    m, se = ev.mittel_se(d)
    assert m / se >= 4 and ev.nachweisbar(d)
    assert not ev.nachweisbar([1.0, -1.0, 1.0, -1.0])


def test_lastmass_aus_laeufen_zweiter_weg():
    assert ev.lastmass_aus_laeufen([10, 20, 30, 40]) == 0.4 and ev.lastmass_aus_laeufen([0, 0]) == 0.0


def test_r_vektor_anordnungen_und_fehler():
    assert ev.r_vektor((16, 32), "A") == [16, 32] * 6
    assert ev.r_vektor((16, 32), "B") == [32] * 6 + [16] * 6
    assert sum(ev.r_vektor((12, 36), "A")) / 12 == 24
    with pytest.raises(ValueError):
        ev.r_vektor((16, 32), "C")


def test_raster_a_und_b_groesse_ohne_doppelplaetze_und_reproduzierbar():
    a = ev.raster_a()
    assert len(a) == 24 and a == ev.raster_a() and ev.raster_a(1) != a
    assert len({(c["s"], c["q"], c["art"], c["r"]) for c in a}) >= 20
    for s in ev.S_WERTE:
        zeilen = [c for c in a if c["s"] == s]
        assert sorted(c["q"] for c in zeilen) == [1, 2, 3, 4]
        assert sorted(c["art"] for c in zeilen) == ["det", "det", "geo", "geo"]
        assert all(c["r"] in (16, 24, 32) for c in zeilen)
    b = ev.raster_b()
    assert len(b) == 12 and b == ev.raster_b() and all(c["r"] == 24 and 1 <= c["q"] <= 4 for c in b)


def test_schwellen_stehen_wie_in_der_hypothesen_datei():
    assert (ev.SCHWELLE_LAGE_DURCHSATZ_PCT, ev.SCHWELLE_RING_SPANNE_PCT, ev.SCHWELLE_ZAEHLGRENZE_PCT) == (2.0, 20.0, 5.0)
    assert ev.SCHWELLE_VORHERSAGE_ANTEIL == 0.8 and ev.BAND_VORHERSAGE == (0.85, 1.05) and ev.NACHWEIS_SE == 4.0 and ev.RASTER_SEED == 12250
