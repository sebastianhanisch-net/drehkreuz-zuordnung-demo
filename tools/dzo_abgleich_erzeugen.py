"""Erzeugt kern_abgleich_konfigs.json (mindestens 200 Konfigurationen) und kern_abgleich_erwartet.json aus dem Kern (`dzo_algorithm.simuliere`).

Die Konfigurationen sind rein arithmetisch aus dem Index abgeleitet (keine Zufallsbibliothek), die Zufalls-Seeds liegen bei 14000 und höher, also außerhalb der Bau-Zufalls-Seeds
12200 bis 12249. Eine zweite Umsetzung nach KERN.md muss für jede Konfiguration dieselben Zeilen liefern (Hashes der Zeitstempel, Zählungen, Kennzahlen).

Aufruf (aus dem Projektordner): `_venvs/test/Scripts/python.exe -X utf8 -B drehkreuz-zuordnung-demo/tools/dzo_abgleich_erzeugen.py`"""

import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import dzo_algorithm as A  # noqa: E402
import dzo_zuordnung as U  # noqa: E402

N_KONFIGS = 240
REGELN = ("G", "K", "Z", "P", "L", "Lr", "Kl", "Lz")


def konfigurationen():
    lagen = U.lagen(12, 7)
    out = []
    for i in range(N_KONFIGS):
        regel = REGELN[i % 8]
        r = (8, 12, 16, 24, 32)[(i // 3) % 5]
        c = {
            "id": i,
            "seed": 14000 + 7 * i,
            "s": (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)[(i // 2) % 6],
            "regel": regel,
            "zaehlgrenze": (None, 3, 4, 6, A.UNENDLICH)[(i // 8) % 5] if regel == "G" else None,
            "q": 1 + (i * 5) % 4,
            "r": r,
            "art": ("geo", "det")[(i // 5) % 2],
            "rho": (0.5, 0.9, 1.2, 1.5)[(i // 4) % 4],
            "k": (1, 2, 4)[(i // 7) % 3],
            "g": (1, 2, 4)[(i // 11) % 3],
            "T": 1600 + 100 * (i % 5),
            "warm": 400,
            "tail": 200,
            "perm": lagen[i % 9] if i % 3 == 0 else None,
            "raeum_nr": None,
            "D": 36 if i % 10 else 24,
            "C": 12,
        }
        if regel in ("Lr", "Kl"):
            c["r"] = [(r // 2 if cc % 2 == 0 else r + r // 2) for cc in range(12)] if i % 2 else [r] * 12
            c["speeds"] = list(c["r"])
        if c["perm"] is not None and i % 6 == 0:
            rn = [0] * 12
            for rang, platz in enumerate(c["perm"]):
                rn[platz] = rang
            c["raeum_nr"] = rn
        out.append(c)
    return out


def erwartet(c):
    k = {key: v for key, v in c.items() if key != "id"}
    e = A.simuliere(k)
    kz = e["kennzahlen"]
    e["kennzahlen"] = {key: (None if v != v else v) for key, v in kz.items()}          # NaN als null
    return e


if __name__ == "__main__":
    konfigs = konfigurationen()
    assert len(konfigs) >= 200 and all(not 12200 <= c["seed"] <= 12249 for c in konfigs)
    with open(WURZEL / "kern_abgleich_konfigs.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(konfigs, f, ensure_ascii=False, indent=0)
        f.write("\n")
    erw = {str(c["id"]): erwartet(c) for c in konfigs}
    with open(WURZEL / "kern_abgleich_erwartet.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(erw, f, ensure_ascii=False, indent=0)
        f.write("\n")
    print("%d Konfigurationen geschrieben" % len(konfigs))
