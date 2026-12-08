"""Zuordnung Ziel -> Rutsche: Regeln G, K, Z, P, L (Plan P2/P4), dazu Lr, Kl und Lz; Lastmaß, untere Schranke, Lagen.

Schnittstelle (gleich der in PLAN-P4 §6a): `zuordnung(regel, w, seed, C, zaehlgrenze, speeds)` gibt für jedes Ziel d die Rutsche (Liste der Länge D)
zurück. Die Zählgrenze ist ein Parameter (Standard bei G: aufgerundet D / C, bei 36 Zielen und 12 Rutschen also genau 3 Ziele je Rutsche).
Die LPT-Routine arbeitet mit jeder geordneten Zahlenart (float, Fraction), damit Handbeispiele mit Brüchen den Kern selbst benutzen."""

from dzo_zufall import ZWECK_GLEICHSTAND, ZWECK_LAGE, ZWECK_ZUORDNUNG, strom

UNENDLICH = 10 ** 9
REGELN = ("G", "K", "Z", "P", "L", "Lr", "Kl", "Lz")


def je_rutsche(D: int, C: int) -> int:
    """Ziele je Rutsche bei gleichmäßiger Verteilung (aufgerundet)."""
    return -(-D // C)


def lpt(w, C, zaehlgrenze=None, speeds=None, rang=None):
    """Longest Processing Time: Ziele nach Gewicht absteigend (Gleichstand: kleiner Zielindex), jedes auf die Rutsche mit der kleinsten bisherigen Last
    (mit `speeds`: kleinstes (Last + Gewicht) * Räumzeit der Rutsche), die noch weniger als `zaehlgrenze` Ziele hat. Gleichstand der Rutschen:
    kleinste Nummer, mit `rang` (Liste: Rang je Rutsche) nach diesem Rang. `zaehlgrenze` None: keine Grenze."""
    D = len(w)
    if zaehlgrenze is not None and zaehlgrenze * C < D:
        raise ValueError("Zählgrenze %s mal %d Rutschen fasst %d Ziele nicht" % (zaehlgrenze, C, D))
    rang = list(range(C)) if rang is None else list(rang)
    last = [0] * C
    zahl = [0] * C
    res = [0] * D
    for d in sorted(range(D), key=lambda d: (-w[d], d)):
        kand = [c for c in range(C) if zaehlgrenze is None or zahl[c] < zaehlgrenze]
        if speeds is None:
            c = min(kand, key=lambda c: (last[c], rang[c]))
        else:
            c = min(kand, key=lambda c: ((last[c] + w[d]) * speeds[c], rang[c]))
        res[d] = c
        last[c] += w[d]
        zahl[c] += 1
    return res


def klumpend(D: int, C: int) -> list:
    """Regel K: die ersten Ziele (schwersten, wenn nach Gewicht geordnet) je `per` auf Rutsche 0, die nächsten auf Rutsche 1 usw."""
    per = je_rutsche(D, C)
    return [d // per for d in range(D)]


def zufaellig(D: int, C: int, seed: int) -> list:
    """Regel Z: zufällige Permutation der Ziele (Fisher-Yates aus dem Strom (Zufalls-Seed, Zweck Zuordnung, 0)), je `per` aufeinanderfolgende auf eine Rutsche."""
    per = je_rutsche(D, C)
    perm = list(range(D))
    strom(seed, ZWECK_ZUORDNUNG, 0).shuffle(perm)
    res = [0] * D
    for i, d in enumerate(perm):
        res[d] = i // per
    return res


def nachbar(D: int, C: int, schritt: int = 5) -> list:
    """Regel P: Lastprofil von K, aber die Rutsche vom Lastrang i liegt auf Platz (schritt * i) mod C (gleiche Rutschenlasten wie K, andere Lage)."""
    from math import gcd

    if gcd(schritt, C) != 1:
        raise ValueError("Schritt %d und %d Rutschen sind nicht teilerfremd" % (schritt, C))
    per = je_rutsche(D, C)
    return [(schritt * (d // per)) % C for d in range(D)]


def klumpend_langsam(w, speeds, C):
    """Regel Kl (Gegenpol): die schwersten Ziele auf die langsamsten Rutschen (je `per` Ziele); Gleichstand der Räumzeit: größere Nummer zuerst."""
    D = len(w)
    per = je_rutsche(D, C)
    ordnung = sorted(range(C), key=lambda c: (-speeds[c], -c))
    res = [0] * D
    for rg, d in enumerate(sorted(range(D), key=lambda d: (-w[d], d))):
        res[d] = ordnung[rg // per]
    return res


def gleichstand_rang(C: int, seed: int) -> list:
    """Zufälliger Rang der Rutschen für die Gleichstandsregel von Lz: Fisher-Yates aus dem Strom (Zufalls-Seed, Zweck Gleichstand, 0); rang[c] = Platz von c."""
    perm = list(range(C))
    strom(seed, ZWECK_GLEICHSTAND, 0).shuffle(perm)
    rang = [0] * C
    for platz, c in enumerate(perm):
        rang[c] = platz
    return rang


def zuordnung(regel, w, seed=0, C=12, zaehlgrenze=None, speeds=None):
    """Zuordnung Ziel -> Rutsche. regel: 'G' (LPT mit Zählgrenze, Standard aufgerundet D/C), 'K', 'Z' (seed), 'P', 'L' (LPT ohne Grenze),
    'Lr' (LPT mit Räumzeiten `speeds`), 'Kl' (mit `speeds`), 'Lz' (L mit zufälligem Gleichstand, seed)."""
    D = len(w)
    if regel == "G":
        z = je_rutsche(D, C) if zaehlgrenze is None else zaehlgrenze
        return lpt(w, C, z)
    if regel == "L":
        return lpt(w, C, None)
    if regel == "K":
        return klumpend(D, C)
    if regel == "Z":
        return zufaellig(D, C, seed)
    if regel == "P":
        return nachbar(D, C)
    if regel == "Lz":
        return lpt(w, C, None, rang=gleichstand_rang(C, seed))
    if regel in ("Lr", "Kl"):
        if speeds is None:
            raise ValueError("Regel %s braucht die Räumzeiten je Rutsche (speeds)" % regel)
        return lpt(w, C, None, speeds=speeds) if regel == "Lr" else klumpend_langsam(w, speeds, C)
    raise ValueError("unbekannte Regel %r" % (regel,))


def anteile(assign, w, C):
    """Anteil der Pakete je Rutsche (Summe der Ziel-Gewichte, in der Reihenfolge der Ziele addiert)."""
    null = w[0] * 0 if len(w) else 0.0
    m = [null] * C
    for d, c in enumerate(assign):
        m[c] += w[d]
    return m


def lastmass(m, r) -> float:
    """u_max = größter Anteil mal Räumzeit (Ticks je Paket); r eine Zahl oder eine Liste je Rutsche."""
    rl = [r] * len(m) if not hasattr(r, "__len__") else r
    return max(m[c] * rl[c] for c in range(len(m)))


def untere_schranke(w, r_vec) -> float:
    """u* = max(1 / Summe(1 / r_c), w_max * r_min): kleiner kann die größte Auslastung bei keiner Zuordnung werden (Last teilbar angenommen)."""
    return max(1 / sum(1 / r for r in r_vec), max(w) * min(r_vec))


def vorhersage(lam: float, C: int, r: float, m_max: float) -> float:
    """X_vor = min(lambda, C / r, 1 / (m_max * r)): Ankünfte, Rutschenkapazität, Auslastungsgrenze der heißesten Rutsche (Ticks)."""
    return min(lam, C / r, 1.0 / (m_max * r))


def lagen(C: int, nr: int, n_zufall: int = 7, raster_seed: int = 12250) -> list:
    """Neun Lagen (Permutationen der Rutschen): id, P (Schritt 5) und n_zufall zufällige; Rutsche i (Lastrang i) wandert auf Platz perm[i].
    Die zufälligen Lagen kommen aus dem Strom (Raster-Zufalls-Seed, Zweck Lage, 100 * nr + k)."""
    out = [list(range(C)), [(5 * i) % C for i in range(C)]]
    for k in range(n_zufall):
        perm = list(range(C))
        strom(raster_seed, ZWECK_LAGE, 100 * nr + k).shuffle(perm)
        out.append(perm)
    return out


def lage_zuordnung(assign_k, perm) -> list:
    """Lastprofil `assign_k` (Rutsche = Lastrang) auf die Lage `perm`: Rutsche i wandert auf perm[i]."""
    return [perm[c] for c in assign_k]
