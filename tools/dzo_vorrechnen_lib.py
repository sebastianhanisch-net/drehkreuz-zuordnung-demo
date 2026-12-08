"""Gemeinsame Hilfen der Vorrechen-Werkzeuge (`dzo_make_*.py`, `dzo_urteile.py`): Prüfung von BAU_HYPOTHESEN.md, kanonisches JSON ohne Zeitstempel,
Schreiben nach data/, `--check` (Neu-Rechnen gegen die gespeicherte Datei, bitgleich) und die Kommandozeile.

Aufruf eines Werkzeugs (aus dem Demo-Ordner):
  <test-venv>\\python.exe -X utf8 -B tools\\dzo_make_<name>.py <teil> [--check]      ein Teil; ohne Teil: Liste der Teile
  ... <name>.py alle [--check]                                                        alle Teile nacheinander (jeder Teil unter 8 Minuten)
Ohne --check wird data/<datei>.json (neu) geschrieben, mit --check wird neu gerechnet und mit der gespeicherten Datei verglichen (Exit-Code 1 bei Abweichung)."""

import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
DATA = os.path.join(WURZEL, "data")
sys.path.insert(0, WURZEL)

from dzo_zuordnung import UNENDLICH  # noqa: E402

ZKEY = {3: "3", 4: "4", 6: "6", UNENDLICH: "inf"}


def hypothesen_hash():
    """SHA-256 von BAU_HYPOTHESEN.md; bricht ab, wenn er nicht dem Eintrag in BAUSTAND.md entspricht."""
    ist = hashlib.sha256(open(os.path.join(WURZEL, "BAU_HYPOTHESEN.md"), "rb").read()).hexdigest()
    soll = re.search(r"`BAU_HYPOTHESEN\.md` \| `([0-9a-f]{64})`", open(os.path.join(WURZEL, "BAUSTAND.md"), encoding="utf-8").read()).group(1)
    if ist != soll:
        raise SystemExit("BAU_HYPOTHESEN.md wurde nach dem Eintrag in BAUSTAND.md geändert (%s gegen %s)" % (ist, soll))
    return ist


def kanonisch(obj) -> str:
    """Kanonisches JSON: sortierte Schlüssel, LF, keine Zeitstempel; Gleitkommazahlen in der kürzesten Schreibweise, die sie bitgleich zurückgibt (repr)."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False) + "\n"


def pfad(datei):
    return os.path.join(DATA, datei)


def schreibe(datei, obj):
    os.makedirs(DATA, exist_ok=True)
    with open(pfad(datei), "w", encoding="utf-8", newline="\n") as f:
        f.write(kanonisch(obj))


def lade(datei):
    with open(pfad(datei), encoding="utf-8") as f:
        return json.load(f)


def gleich(datei, obj) -> bool:
    """Neu gerechnetes Objekt gegen die gespeicherte Datei: bitgleich (Text gleich)."""
    with open(pfad(datei), encoding="utf-8", newline="") as f:
        return f.read() == kanonisch(obj)


def zeige_abweichung(datei, obj):
    """Erste abweichende Stelle (Pfad im JSON) ausgeben."""
    alt = lade(datei)
    neu = json.loads(kanonisch(obj))

    def suche(a, b, p):
        if type(a) is not type(b):
            return p
        if isinstance(a, dict):
            for k in sorted(set(a) | set(b)):
                if k not in a or k not in b:
                    return p + "/" + k
                r = suche(a[k], b[k], p + "/" + k)
                if r:
                    return r
            return None
        if isinstance(a, list):
            if len(a) != len(b):
                return p + " (Länge %d gegen %d)" % (len(a), len(b))
            for i, (x, y) in enumerate(zip(a, b)):
                r = suche(x, y, "%s[%d]" % (p, i))
                if r:
                    return r
            return None
        return None if a == b else "%s: gespeichert %r, neu %r" % (p, a, b)

    return suche(alt, neu, "")


def kopf(seeds=None, **meta):
    """Gemeinsamer Kopf jeder Datei (Seeds, Konstanten); der SHA-256 der Hypothesen-Datei steht darin, nie ein Zeitstempel."""
    d = {"hypothesen_sha256": hypothesen_hash()}
    if seeds is not None:
        d["seeds"] = [seeds[0], seeds[-1], len(seeds)]
    d.update(meta)
    return d


def cli(teile, beschreibung=""):
    """teile: dict Name -> (Funktion() -> Objekt, Dateiname). Argumente: <teil|alle> [--check]."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    if not args or (args[0] != "alle" and args[0] not in teile):
        print(beschreibung)
        print("Teile: " + ", ".join(teile) + ", alle   (Option --check)")
        raise SystemExit(2)
    namen = list(teile) if args[0] == "alle" else [args[0]]
    schlecht = 0
    for n in namen:
        fn, datei = teile[n]
        t0 = time.time()
        obj = fn()
        dt = time.time() - t0
        if check:
            ok = gleich(datei, obj)
            print("%-28s %s (%s, Rechenzeit %.0f s)" % (n, "bitgleich" if ok else "ABWEICHUNG", datei, dt), flush=True)
            if not ok:
                print("   erste Abweichung:", zeige_abweichung(datei, obj))
                schlecht += 1
        else:
            schreibe(datei, obj)
            print("%-28s geschrieben: data/%s (Rechenzeit %.0f s)" % (n, datei, dt), flush=True)
    raise SystemExit(1 if schlecht else 0)
