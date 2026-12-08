"""Vorgerechnete Dateien in data/: Struktur, Zufalls-Seeds, Stichprobe gegen Neu-Rechnen (bitgleich), keine Nullspalten, Urteile gegen die Dateien.

Das volle Neu-Rechnen jedes Teils machen `tools/dzo_make_*.py <teil> --check` (je unter 8 Minuten, nicht Teil dieser Tests); hier wird je Datei eine Stichprobe neu gerechnet:
bei den Raster-Dateien eine Einstellung (die Schlüssel `X` sind je Zufalls-Seed unabhängig, die Stichprobe nimmt die ersten Zufalls-Seeds), bei der Streuung der ganze Teil."""

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "tools"))

import dzo_evaluation as ev  # noqa: E402
import dzo_make_exakt as ME  # noqa: E402
import dzo_make_lage as ML  # noqa: E402
import dzo_make_raster as MR  # noqa: E402
import dzo_make_streuung as MS  # noqa: E402
import dzo_urteile as UR  # noqa: E402
import dzo_vorrechnen_lib as V  # noqa: E402

DATEIEN = {
    "raster_zaehlgrenze_haupt.json": (12200, 12207, 8), "raster_zaehlgrenze_best.json": (12210, 12217, 8),
    "raster_regeln_haupt.json": (12200, 12207, 8), "raster_regeln_best.json": (12210, 12217, 8),
    "raster_gemischt_haupt.json": (12200, 12207, 8), "raster_gemischt_best.json": (12210, 12217, 8),
    "raster_abschalt.json": (12200, 12201, 2),
    "lage_nachprobe_lastrang.json": (12200, 12231, 32), "lage_nachprobe_nummer.json": (12200, 12231, 32),
    "lage_ring_R_haupt.json": (12200, 12223, 24), "lage_ring_N_haupt.json": (12200, 12223, 24),
    "lage_ring_R_best.json": (12224, 12247, 24), "lage_ring_N_best.json": (12224, 12247, 24),
    "streuung.json": (12200, 12249, 50),
}
OHNE_SEEDS = ("exakt_kette.json", "exakt_x3.json", "urteile.json")


def laden(name):
    with open(WURZEL / "data" / name, encoding="utf-8") as f:
        return json.load(f)


def kan(obj):
    """Objekt so, wie es nach dem Schreiben und Lesen aussieht (JSON-Rundlauf, Tupel zu Listen)."""
    return json.loads(V.kanonisch(obj))


def alle_zahlen(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from alle_zahlen(v)
    elif isinstance(o, list):
        for v in o:
            yield from alle_zahlen(v)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield o


# ---------------------------------------------------------------- Struktur und Zufalls-Seeds
@pytest.mark.parametrize("name", sorted(DATEIEN) + list(OHNE_SEEDS))
def test_datei_hat_kopf_mit_hypothesen_pruefsumme_ohne_zeitstempel_und_ohne_nan(name):
    d = laden(name)
    assert d["kopf"]["hypothesen_sha256"] == hashlib.sha256((WURZEL / "BAU_HYPOTHESEN.md").read_bytes()).hexdigest()
    text = (WURZEL / "data" / name).read_text(encoding="utf-8")
    assert "\r" not in text and text.endswith("\n")
    assert not any(k in text.lower() for k in ("zeitstempel\":", "\"datum\"", "\"date\"", "\"time\""))
    assert all(math.isfinite(x) for x in alle_zahlen(d))


@pytest.mark.parametrize("name,seeds", sorted(DATEIEN.items()))
def test_zufalls_seeds_je_datei_wie_in_den_hypothesen_festgelegt(name, seeds):
    assert laden(name)["kopf"]["seeds"] == list(seeds)


def test_zufalls_seed_bloecke_ueberschneiden_sich_nur_wie_dokumentiert():
    # Hauptlauf 12200 bis 12207 und Bestätigung 12210 bis 12217 sind getrennt; Ring-Hauptlauf und -Bestätigung (24 + 24) und die Nachprobe (32) liegen im Block 12200 bis 12249.
    assert set(range(12200, 12208)).isdisjoint(range(12210, 12218))
    assert set(range(12200, 12224)).isdisjoint(range(12224, 12248))
    for name, (a, b, n) in DATEIEN.items():
        assert 12200 <= a and b <= 12249 and b - a + 1 == n, name
    k = laden("exakt_x3.json")["faelle"]
    s1, s2 = k["fall1"]["seeds"], k["fall2"]["seeds"]
    assert (s1[0], s1[1], s2[0], s2[1]) == (13000, 13399, 13400, 13799) and set(range(s1[0], s1[1] + 1)).isdisjoint(range(s2[0], s2[1] + 1))
    assert not set(range(13000, 13800)) & set(range(12200, 12250))


def test_jeder_make_teil_hat_seine_datei():
    for modul in (MR, ML, ME, MS):
        for teil, (fn, datei) in modul.TEILE.items():
            assert (WURZEL / "data" / datei).exists(), (teil, datei)
            assert callable(fn)


def test_langen_stimmen_einstellungen_je_datei():
    for m in ("haupt", "best"):
        for a in ("zaehlgrenze", "regeln"):
            d = laden("raster_%s_%s.json" % (a, m))["einstellungen"]
            assert len(d) == 24
            for e in d:
                for col in e["X"].values():
                    assert len(col) == 8
        assert len(laden("raster_gemischt_%s.json" % m)["zellen"]) == 24
    for v in ("lastrang", "nummer"):
        ein = laden("lage_nachprobe_%s.json" % v)["einstellungen"]
        assert len(ein) == 16 and sum(e["s"] >= 0.6 for e in ein) == 12 and sum(e["s"] == 0.0 for e in ein) == 4
        assert all(len(e["X"]) == 9 and all(len(x) == 32 for x in e["X"]) for e in ein)
    for r in ("R", "N"):
        for m in ("haupt", "best"):
            ein = laden("lage_ring_%s_%s.json" % (r, m))["einstellungen"]
            assert len(ein) == 16 and all(len(e["ring"]) == 9 and all(len(x) == 24 for x in e["ring"]) for e in ein)


# ---------------------------------------------------------------- Stichprobe gegen Neu-Rechnen (bitgleich)
@pytest.mark.parametrize("abschnitt,idx", [("zaehlgrenze", 0), ("zaehlgrenze", 9), ("regeln", 3), ("regeln", 20), ("gemischt", 1), ("gemischt", 14)])
def test_raster_stichprobe_neu_gerechnet_bitgleich(abschnitt, idx):
    for menge in ("haupt", "best"):
        d = laden("raster_%s_%s.json" % (abschnitt, menge))
        gespeichert = d["zellen"][idx] if abschnitt == "gemischt" else d["einstellungen"][idx]
        assert kan(MR.rechne_einstellung(abschnitt, menge, idx)) == gespeichert, (abschnitt, menge, idx)


@pytest.mark.parametrize("variante,lastrang", [("lastrang", True), ("nummer", False)])
def test_lage_nachprobe_stichprobe_bitgleich(variante, lastrang):
    d = laden("lage_nachprobe_%s.json" % variante)["einstellungen"]
    e = d[5]
    c = dict(s=e["s"], q=e["q"], art=e["art"], r=e["r"])
    neu = ML.nachprobe_einstellung(e["nr"], c, lastrang, seeds=(12200, 12201))
    assert [x[:2] for x in e["X"]] == kan(neu["X"])


def test_lage_ring_stichprobe_bitgleich_und_fahrstrecke():
    for regime in ("R", "N"):
        e = laden("lage_ring_%s_best.json" % regime)["einstellungen"][4]
        c = dict(s=e["s"], q=e["q"], art=e["art"], r=e["r"])
        neu = kan(ML.ring_einstellung(e["nr"], c, regime, (12224, 12225)))
        assert [x[:2] for x in e["ring"]] == neu["ring"]
        assert [x[:2] for x in e["anteil_stelle0"]] == neu["anteil_stelle0"]
        assert e["fahrstrecke"] == neu["fahrstrecke"] and e["lam"] == neu["lam"] and e["m_max"] == neu["m_max"]


def test_streuung_ganz_neu_gerechnet_bitgleich():
    assert V.gleich("streuung.json", MS.streuung())


def test_exakt_stichprobe_und_zusammenhang_der_dateien():
    from dzo_kette import durchsatz

    k = laden("exakt_kette.json")
    for q, name, ant in ((1, "q1_G_0.5_0.5", [0.5, 0.5]), (2, "q2_K_0.7_0.3", [0.7, 0.3])):
        # lineares Gleichungssystem (BLAS): unter Linux weicht das letzte Bit ab (0,48439487849052476 gegen 0,4843948784905247), daher relativ auf 1e-12 statt bitgleich
        assert durchsatz(6, [2, 5], 0, q, 3, ant)["X"] == pytest.approx(k["handbeispiel_L6"][name]["X"], rel=1e-12)
    f = laden("exakt_x3.json")["faelle"]
    # X3 rechnet gegen dieselbe exakte Zahl wie das Handbeispiel (Anteil 1 - 0,7 ist 0,30000000000000004, daher nur auf 1e-12 gleich)
    assert f["fall1"]["exakt"] == pytest.approx(k["handbeispiel_L6"]["q1_G_0.5_0.5"]["X"], abs=1e-12)
    assert f["fall2"]["exakt"] == pytest.approx(k["handbeispiel_L6"]["q2_K_0.7_0.3"]["X"], abs=1e-12)
    xs = [w["X"] for w in k["m5"]["verteilt_1_3_5"]["werte"]]
    assert len(xs) == 6 and (max(xs) - min(xs)) / (sum(xs) / 6) == k["m5"]["verteilt_1_3_5"]["spannweite_rel"]


def test_abschaltung_zaehlungen_vollstaendig_und_ohne_abweichung():
    z = laden("raster_abschalt.json")["zaehlung"]
    assert set(z) == {"%s|%s" % (b, a) for b in ("zaehlgrenze3", "zaehlgrenze_inf", "lage_id", "lr_gleiche_raeumzeit") for a in ("zuordnung", "lauf", "strom")}
    for k, (n, abw) in z.items():
        assert n == (24 if k.endswith("zuordnung") else 48) and abw == 0, k


# ---------------------------------------------------------------- keine Nullspalten, Spalten wirklich verschieden
def test_keine_nullspalte_und_keine_toten_spalten():
    for m in ("haupt", "best"):
        d = laden("raster_zaehlgrenze_%s.json" % m)["einstellungen"]
        for z in ("3", "4", "6", "inf"):
            assert any(sum(e["X"][z]) > 0 for e in d) and all(min(e["X"][z]) > 0 for e in d), (m, z)
        assert any(e["zuordnung"]["4"] != e["zuordnung"]["3"] for e in d)                       # Negativkontrolle: z = 4 ist nicht z = 3
        assert any(e["X"]["4"] != e["X"]["3"] for e in d)
        reg = laden("raster_regeln_%s.json" % m)["einstellungen"]
        for r in ("G", "K", "Z", "P", "L"):
            assert all(min(e["X"][r]) > 0 and min(e["X_vor"][r]) > 0 for e in reg), (m, r)
        assert any(e["X"]["G"] != e["X"]["K"] for e in reg) and any(e["X"]["K"] != e["X"]["P"] for e in reg)
        gem = laden("raster_gemischt_%s.json" % m)["zellen"]
        for r in ("G", "L", "Lr", "Kl", "Lz"):
            assert all(min(c["X"][r]) > 0 for c in gem), (m, r)
        assert any(c["X"]["L"] != c["X"]["Lr"] for c in gem)
    for v in ("lastrang", "nummer"):
        for e in laden("lage_nachprobe_%s.json" % v)["einstellungen"]:
            assert all(min(x) > 0 for x in e["X"])
    for r in ("R", "N"):
        for e in laden("lage_ring_%s_haupt.json" % r)["einstellungen"]:
            assert all(min(x) > 0 for x in e["ring"]) and all(0 < min(x) and max(x) <= 1 for x in e["anteil_stelle0"])
    # die Lagen sind verschieden: bei s >= 0,6 und Regime N unterscheiden sich die Ringfahrzeiten je Lage
    for e in laden("lage_ring_N_haupt.json")["einstellungen"]:
        if e["s"] >= 0.6:
            mw = [sum(x) / len(x) for x in e["ring"]]
            assert max(mw) > min(mw)


# ---------------------------------------------------------------- Urteile
def test_urteile_gleich_neu_ausgewertet_bitgleich():
    assert V.gleich("urteile.json", UR.alle())


def test_urteile_festgehaltene_negativbefunde_bleiben_ehrlich_als_verfehlt_stehen():
    u = laden("urteile.json")
    for m in ("haupt", "best"):
        assert u["regeln_" + m]["V3"]["urteil"] == "verfehlt"
        assert u["regeln_" + m]["N3d"]["urteil"] == "verfehlt"
    # L1 mit dem Räumzeitstrom an der Rutschennummer: bei 8 Zufalls-Seeds in beiden Mengen verfehlt, bei 32 knapp erfüllt, aber mit größter Abweichung über 2 %
    assert u["lage"]["nummer_haupt8"]["L1"]["urteil"] == "verfehlt" and u["lage"]["nummer_best8"]["L1"]["urteil"] == "verfehlt"
    assert u["lage"]["nummer_alle32"]["L1"]["urteil"] == "erfüllt" and u["lage"]["nummer_alle32"]["L1"]["zahlen"]["groesste_pct"] > 2.0
    for tm in ("alle32", "haupt8", "best8"):
        assert u["lage"]["lastrang_" + tm]["L1"]["urteil"] == "erfüllt" and u["lage"]["lastrang_" + tm]["L3"]["urteil"] == "erfüllt"
    # nicht behobene Negativbefunde der Ringfahrzeit: Regime N, Anteil an Stelle 0 unter 0,8; Regime R, geometrisch: mehr als 2 von 6 nachweisbar
    for m in ("haupt", "best"):
        assert u["ring_N_" + m]["N1f"]["urteil"] == "verfehlt" and u["ring_R_" + m]["N1b"]["urteil"] == "verfehlt"
        assert u["ring_R_" + m]["N1c"]["zahlen"]["nachweisbar"] == 3
        assert u["zaehlgrenze_" + m]["Z4"]["zahlen"]["z4_verschieden_von_z3"] == 16        # genau an der Schwelle


def test_urteile_nur_aus_den_daten_gleiche_schwellen_wie_verdikt_konstanten():
    # Die Schwellen der Lagen-Urteile sind die der Verdikt-Konstanten (2 % Durchsatz, 20 % Ringfahrzeit).
    assert ev.SCHWELLE_LAGE_DURCHSATZ_PCT == 2.0 and ev.SCHWELLE_RING_SPANNE_PCT == 20.0 and ev.NACHWEIS_SE == 4.0
    assert os.path.exists(WURZEL / "tools" / "out_s2_urteile.txt")
