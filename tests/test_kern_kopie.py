"""Kopierter Kern: `dzo_takt.py` (Kopie von `ts_takt.py`) und `dzo_rng.py` (Kopie der SplitMix64-Vorlage) sind unveränderte Kopien (Prüfsummen),
nur `dzo_takt.py` benutzt SimPy, und der Zufall des Kerns ruft keine Funktion der C-Bibliothek auf (plattformfest)."""

import ast
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SUMMEN = json.loads((ROOT / "tests" / "kern_pruefsummen.json").read_text(encoding="utf-8"))
QUELLEN = {
    "dzo_takt.py": ROOT.parent / "terminalsimulation-planung" / "kern_simpy" / "ts_takt.py",
    "dzo_rng.py": ROOT.parent / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py",
}


def _sha(pfad: Path) -> str:
    return hashlib.sha256(pfad.read_bytes().decode("utf-8").replace("\r\n", "\n").encode("utf-8")).hexdigest()


@pytest.mark.parametrize("name", sorted(SUMMEN))
def test_kopierte_datei_ist_unveraendert(name):
    assert _sha(ROOT / name) == SUMMEN[name]


@pytest.mark.parametrize("name", sorted(QUELLEN))
def test_kopie_gleicht_der_quelle(name):
    if not QUELLEN[name].is_file():
        pytest.skip("Quelle nicht vorhanden (nur im Projektordner): %s" % QUELLEN[name])
    assert _sha(ROOT / name) == _sha(QUELLEN[name])


def test_jede_kopierte_datei_ist_erfasst():
    assert set(SUMMEN) == set(QUELLEN)


def _importe(pfad: Path) -> set:
    namen = set()
    for knoten in ast.walk(ast.parse(pfad.read_text(encoding="utf-8"))):
        if isinstance(knoten, ast.Import):
            namen |= {a.name.split(".")[0] for a in knoten.names}
        elif isinstance(knoten, ast.ImportFrom) and knoten.module:
            namen.add(knoten.module.split(".")[0])
    return namen


def test_nur_dzo_takt_importiert_simpy():
    for datei in sorted(ROOT.glob("dzo_*.py")):
        if datei.name == "dzo_takt.py":
            assert "simpy" in _importe(datei)
        else:
            assert "simpy" not in _importe(datei), datei.name


def test_zufall_des_kerns_ruft_keine_c_bibliothek_auf():
    """Kein math.log, math.exp, math.cos, math.pow und kein `**` auf Gleitkommazahlen im Zufall und in der Zuordnung (Windows und Linux wichen in der letzten Binärstelle ab)."""
    verboten = {"log", "exp", "cos", "sin", "pow", "log2", "log10", "expm1", "log1p"}
    for name in ("dzo_zufall.py", "dzo_zuordnung.py", "dzo_modell.py", "dzo_kette.py"):
        baum = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        for k in ast.walk(baum):
            if isinstance(k, ast.Attribute) and isinstance(k.value, ast.Name) and k.value.id == "math":
                assert k.attr not in verboten, (name, k.attr)
            if isinstance(k, ast.BinOp) and isinstance(k.op, ast.Pow):
                assert name not in ("dzo_zufall.py",), "** im Zufall"
            if isinstance(k, ast.ImportFrom) and k.module == "math":
                assert not {a.name for a in k.names} & verboten, (name, k.names)


def test_splitmix64_erster_wert_zu_seed_0():
    from dzo_rng import SplitMix64

    assert SplitMix64(0).next_u64() == 0xE220A8397B1DCDAF
