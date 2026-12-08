"""Gespeicherte Messungen (`dzo_daten`) und Live-Rechnungen der App (`dzo_live`): Urteile, Knapp-Regel, Handbeispiel, Kette, Stichprobe der Live-Läufe."""

import pytest

import dzo_constants as C
import dzo_daten as D
import dzo_live as L

URTEILE = {"erfüllt", "knapp erfüllt", "verfehlt"}


def test_urteile_der_bestaetigungstabelle_sind_aus_den_drei_klassen():
    for r in D.bestaetigung():
        assert r["urteil_haupt"] in URTEILE and r["urteil_best"] in URTEILE, r["nr"]


@pytest.mark.parametrize("nr, schluessel, schwelle", [(nr, v[0], v[1]) for nr, v in D.KNAPP.items()])
def test_knapp_erfuellt_heisst_genau_auf_der_schwelle(nr, schluessel, schwelle):
    zeile = next(r for r in D.bestaetigung() if r["nr"].startswith(nr))
    abschnitte = {"Z4": ("zaehlgrenze_haupt", "zaehlgrenze_best"), "N1d": ("ring_N_haupt", "ring_N_best"), "N1g": ("ring_N_haupt", "ring_N_best"), "N2b": ("gemischt_haupt", "gemischt_best")}[nr]
    for abschnitt, urteil in zip(abschnitte, (zeile["urteil_haupt"], zeile["urteil_best"])):
        zaehlung = D.z(abschnitt, nr)[schluessel]
        assert (urteil == "knapp erfüllt") == (zaehlung == schwelle), (nr, abschnitt, zaehlung, urteil)


def test_verfehlte_hypothesen_sind_alle_unter_nicht_bestaetigt_aufgefuehrt():
    verfehlt = {r["nr"].split(" ")[0] for r in D.bestaetigung() if "verfehlt" in (r["urteil_haupt"], r["urteil_best"])}
    genannt = {nr.split(" ")[0] for nr, _ in D.nicht_bestaetigt()}
    assert verfehlt <= genannt, verfehlt - genannt
    assert {"V3", "N3d", "N1b", "N1c", "N1f", "L1"} <= verfehlt


def test_kernfragen_neun_verdikte_aus_den_gespeicherten_zahlen():
    kf = D.kernfragen()
    assert len(kf) == 9 and all(art in ("success", "info", "warning") for _, art, _ in kf)
    v3 = next(text for titel, _, text in kf if titel == "Lastmaß bei geringer Schiefe")
    assert v3.startswith("Nicht bestätigt")


def test_handbeispiel_tick_tabelle_g_gegen_k():
    spur = L.handbeispiel_spur()
    assert spur["G"]["verladung"] == [5, 18, 10, 8, 24, 13, 11, 16] and spur["K"]["verladung"] == [5, 24, 13, 11, 24, 10, 17, 17]
    assert spur["K"]["verpasser_summe"] > spur["G"]["verpasser_summe"]
    assert spur["G"]["letzte_verladung"] == spur["K"]["letzte_verladung"] == 24


def test_kette_live_gleich_den_gespeicherten_exakten_werten_und_lage_gleichgueltig():
    x2 = D.z("exakt", "X2")["werte"]
    assert abs(L.kette_live(1, (0.5, 0.5))["X"] - x2["q1_G_0.5_0.5"]) < 1e-9
    assert abs(L.kette_live(1, (0.7, 0.3))["X"] - x2["q1_K_0.7_0.3"]) < 1e-9
    assert abs(L.kette_live(1, (0.7, 0.3))["X"] - L.kette_live(1, (0.3, 0.7))["X"]) < 1e-9


def test_live_seeds_sind_der_anfang_des_hauptlaufs():
    assert L.seeds(3) == C.SEEDS_HAUPT[:3] and len(L.seeds(8)) == 8


def test_live_zaehlgrenze_stichprobe_stromtrennung_und_ordnung():
    e = L.zaehlgrenze_live(0.6, 2, 24, "geo", 2)
    assert e["hash_abweichungen"] == 0 and e["n_seeds"] == 2
    assert e["verlust3_pct"] > e["verlust4_pct"] and e["k_unter_l_pct"] > e["verlust3_pct"]


def test_live_vorhersage_und_bindet():
    e = L.vorhersage_live(0.6, 2, 24, "geo", 2)
    assert set(e["X"]) == {"G", "K", "Z", "P", "L"} and all(0.5 < v < 1.5 for v in e["verhaeltnis"].values())
    assert "Band getroffen" in L.bindet(0.98, 0.6) and "überschätzt" in L.bindet(0.7, 0.0)


def test_live_lage_stichprobe_durchsatz_haengt_nicht_an_der_lage():
    e = L.lage_live(0.6, "K", 2, 24, "geo", "N", "lastrang", 2)
    assert e["lagen"] == 9 and len(e["x_mittel"]) == 9 and e["abweichung_pct"] < 3.0
