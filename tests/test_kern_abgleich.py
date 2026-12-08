"""Abgleich des Kerns mit den festen Konfigurationen und erwarteten Zeilen (`kern_abgleich_konfigs.json`, `kern_abgleich_erwartet.json`, beschrieben in KERN.md).

Jede zweite Umsetzung des Modells (etwa in `drehkreuz-gesamt-demo`) muss für alle Konfigurationen dieselben Zeilen liefern; hier steht der Kern selbst gegen die eingefrorenen Zeilen.
Die Zufalls-Seeds der Konfigurationen liegen außerhalb der Bau-Zufalls-Seeds 12200 bis 12249."""

import json
from pathlib import Path

import pytest

import dzo_algorithm as A

WURZEL = Path(__file__).resolve().parent.parent
KONFIGS = json.loads((WURZEL / "kern_abgleich_konfigs.json").read_text(encoding="utf-8"))
ERWARTET = json.loads((WURZEL / "kern_abgleich_erwartet.json").read_text(encoding="utf-8"))


def test_mindestens_200_konfigurationen_mit_zufalls_seeds_ausserhalb_der_bau_zufalls_seeds():
    assert len(KONFIGS) >= 200 and set(ERWARTET) == {str(c["id"]) for c in KONFIGS}
    assert all(not 12200 <= c["seed"] <= 12249 for c in KONFIGS)
    assert len({c["seed"] for c in KONFIGS}) == len(KONFIGS)


def test_die_konfigurationen_decken_alle_regeln_arten_und_stellenzahlen_ab():
    assert {c["regel"] for c in KONFIGS} == set(A.REGELN)
    assert {c["art"] for c in KONFIGS} == {"geo", "det"} and {c["q"] for c in KONFIGS} == {1, 2, 3, 4}
    assert {c["k"] for c in KONFIGS} == {1, 2, 4} and {c["g"] for c in KONFIGS} == {1, 2, 4}
    assert any(c["perm"] is not None for c in KONFIGS) and any(c["raeum_nr"] is not None for c in KONFIGS) and any(c["zaehlgrenze"] for c in KONFIGS)


def _gleich(a, b, pfad=""):
    if isinstance(a, dict):
        assert set(a) == set(b), pfad
        for k in a:
            _gleich(a[k], b[k], pfad + "/" + k)
    elif isinstance(a, float):
        assert b is not None and a == pytest.approx(b, rel=1e-12, abs=1e-15), pfad
    else:
        assert a == b, pfad


@pytest.mark.parametrize("teil", range(6))
def test_kern_liefert_die_erwarteten_zeilen(teil):
    for c in KONFIGS[teil::6]:
        k = {key: v for key, v in c.items() if key != "id"}
        e = A.simuliere(k)
        e["kennzahlen"] = {key: (None if v != v else v) for key, v in e["kennzahlen"].items()}
        _gleich(e, ERWARTET[str(c["id"])], "Konfiguration %d" % c["id"])
