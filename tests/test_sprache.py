"""Sprachregeln für Kern und Beschreibung: „Zufalls-Seed“ (nie „Seed“ oder „Saatwert“ allein), nie „trägt/tragen“, keine `assert … or True`-Zeilen in den Tests."""

import re
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
KERN = ("dzo_algorithm.py", "dzo_evaluation.py", "dzo_kette.py", "dzo_messung.py", "dzo_modell.py", "dzo_pruefer.py", "dzo_takt_modell.py",
        "dzo_zufall.py", "dzo_zuordnung.py")
TEXTE = ("KERN.md", "BAUSTAND.md")

VERBOTEN = re.compile(r"\btr(?:ä|ae)gt\b|\btragen\b|\btragend\w*|\bSaatwert\w*", re.IGNORECASE)


def _zeilen(namen):
    for n in namen:
        p = WURZEL / n
        if p.is_file():
            for i, z in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                yield n, i, z


def test_kein_traegt_tragen_und_kein_saatwert_in_kern_und_beschreibung():
    funde = ["%s:%d: %s" % (n, i, z.strip()[:80]) for n, i, z in _zeilen(KERN + TEXTE) if VERBOTEN.search(z)]
    assert funde == []


def test_seed_steht_nur_als_zufalls_seed():
    funde = []
    for n, i, z in _zeilen(KERN + TEXTE):
        for m in re.finditer(r"Seeds?\b", z):
            if not z[:m.start()].endswith("Zufalls-"):
                funde.append("%s:%d: %s" % (n, i, z.strip()[:80]))
                break
    assert funde == []


def test_keine_assert_or_true_zeilen_in_den_tests():
    funde = []
    for p in sorted((WURZEL / "tests").glob("*.py")):
        if p.name == Path(__file__).name:
            continue
        for i, z in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"assert\b.*\bor\s+True\b", z):
                funde.append("%s:%d" % (p.name, i))
    assert funde == []
