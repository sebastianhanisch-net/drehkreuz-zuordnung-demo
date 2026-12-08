"""Rechnet alle Konfigurationen aus kern_abgleich_konfigs.json und schreibt zweit_ergebnis.json."""

import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

import zw_kern  # noqa: E402

ELTERN = os.path.dirname(HIER)


def main():
    with open(os.path.join(ELTERN, "kern_abgleich_konfigs.json"), encoding="utf-8") as f:
        konfigs = json.load(f)
    ergebnis = []
    funde = 0
    for cfg in konfigs:
        zeile, roh = zw_kern.lauf(cfg)
        funde += zw_kern.selbstpruefung(roh)
        eintrag = {"id": cfg["id"]}
        eintrag.update(zeile)
        # zusaetzlich flach (siehe LUECKEN.md, Nr. 20)
        for key, wert in zeile["kennzahlen"].items():
            eintrag[key] = wert
        ergebnis.append(eintrag)
    with open(os.path.join(HIER, "zweit_ergebnis.json"), "w", encoding="utf-8") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1)
    print("Konfigurationen:", len(ergebnis), "Selbstpruefung-Funde:", funde)


if __name__ == "__main__":
    main()
