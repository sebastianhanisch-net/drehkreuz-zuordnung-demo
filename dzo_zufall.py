"""Zufall des Kerns: Ströme je (Zufalls-Seed, Zweck, Nummer), Zipf-Gewichte, Poisson-Ankünfte je Tick und geometrische Räumzeiten aus Tabellen.

Alles plattformfest: Zufallszahlen aus SplitMix64 (`dzo_rng.py`, Kopie der Vorlage), Wahrscheinlichkeiten und Schwellen mit `decimal` (reine
Ganzzahlarithmetik) berechnet und einmal auf ganze Zahlen beziehungsweise double gerundet. Kein `math.log`, kein `math.exp`, kein `**` auf
Gleitkommazahlen (sie weichen unter Windows und Linux in der letzten Binärstelle ab). Die Beschreibung steht in KERN.md (Abschnitt Zufall)."""

import decimal
from bisect import bisect_right
from functools import lru_cache
from itertools import accumulate

from dzo_rng import SplitMix64

ZWECK_ANKUNFT, ZWECK_ZIEL, ZWECK_RAEUMZEIT, ZWECK_ZUORDNUNG, ZWECK_GLEICHSTAND, ZWECK_RASTER, ZWECK_LAGE = 1, 2, 3, 4, 6, 7, 8
GOLD = 0x9E3779B97F4A7C15
BITS53 = 1 << 53
_CTX = decimal.Context(prec=60)


def strom(seed: int, zweck: int, nr: int = 0) -> SplitMix64:
    """Unabhängiger Strom je (Zufalls-Seed, Zweck, Nummer): drei SplitMix64-Mischungen hintereinander, dann der Strom selbst."""
    h = SplitMix64(seed).next_u64()
    h = SplitMix64(h + zweck).next_u64()
    h = SplitMix64(h + nr).next_u64()
    return SplitMix64(h)


def _dezimal(x) -> decimal.Decimal:
    """Float -> Decimal über die kürzeste Schreibweise (0,6 bleibt 0,6, nicht 0,59999...)."""
    return decimal.Decimal(repr(float(x))) if isinstance(x, float) else decimal.Decimal(x)


@lru_cache(maxsize=256)
def gewichte(s: float, D: int = 36) -> tuple:
    """Zipf-Gewichte der D Ziele: w_d = (d+1)^(-s) / Summe, in `decimal` gerechnet, dann auf double gerundet. s = 0 gleichverteilt."""
    sd = _dezimal(s)
    roh = [_CTX.power(decimal.Decimal(d + 1), -sd) if sd != 0 else decimal.Decimal(1) for d in range(D)]
    summe = sum(roh, decimal.Decimal(0))
    return tuple(float(_CTX.divide(x, summe)) for x in roh)


@lru_cache(maxsize=256)
def ziel_schwellen(w: tuple) -> tuple:
    """Kumulative Summe der Gewichte, in der Reihenfolge der Ziele sequentiell addiert (wie `SplitMix64.choice`)."""
    return tuple(accumulate(w))


def zieh_ziele(seed: int, n: int, w: tuple, nr: int = 0) -> list:
    """Ziele der Pakete 0..n-1 aus dem Strom (Zufalls-Seed, Zweck Ziel, nr): u = random(); kleinster Index i mit u < kumulative Summe i (sonst letzter)."""
    rng = strom(seed, ZWECK_ZIEL, nr)
    cum = ziel_schwellen(tuple(w))
    letzter = len(cum) - 1
    return [min(bisect_right(cum, rng.random()), letzter) for _ in range(n)]


@lru_cache(maxsize=512)
def poisson_tabelle(lam: float) -> tuple:
    """Schwellen für Poisson(lam): T[k] = floor(2^53 * P(N <= k)); N = Zahl der Schwellen T[k] <= v, v gleichverteilt auf 0..2^53-1."""
    lam = float(lam)
    if lam <= 0:
        return (BITS53,)
    ld = decimal.Decimal(lam)
    p = _CTX.exp(-ld)
    kum = decimal.Decimal(0)
    tab = []
    k = 0
    while True:
        kum += p
        t = int(_CTX.multiply(kum, BITS53))
        if t >= BITS53 - 1:                      # der Rest des Tails ist kleiner als 2^-53: letzte Schwelle = 2^53
            tab.append(BITS53)
            break
        tab.append(t)
        k += 1
        p = _CTX.divide(_CTX.multiply(p, ld), k)
    return tuple(tab)


def ankuenfte(seed: int, T: int, lam: float, nr: int = 0) -> list:
    """Ankunftszeiten (ganze Ticks, aufsteigend, mehrere je Tick möglich) der Ticks 0..T-1: je Tick Poisson(lam) aus dem Strom (Zufalls-Seed, Zweck Ankunft, nr)."""
    tab = poisson_tabelle(lam)
    rng = strom(seed, ZWECK_ANKUNFT, nr)
    out = []
    for t in range(T):
        c = bisect_right(tab, rng.next_u64() >> 11)
        if c:
            out.extend([t] * c)
    return out


@lru_cache(maxsize=256)
def raeum_tabelle(r: int) -> tuple:
    """Schwellen der geometrischen Räumzeit mit Mittel r (Erfolgswahrscheinlichkeit 1/r, Werte 1, 2, 3, ...): T[j] = floor(2^53 * (1 - (1 - 1/r)^(j+1)))."""
    r = int(r)
    if r < 1:
        raise ValueError("Räumzeit muss mindestens 1 sein")
    q = _CTX.subtract(decimal.Decimal(1), _CTX.divide(decimal.Decimal(1), r))
    uebrig = decimal.Decimal(1)
    tab = []
    while True:
        uebrig = _CTX.multiply(uebrig, q)
        t = int(_CTX.multiply(_CTX.subtract(decimal.Decimal(1), uebrig), BITS53))
        if t >= BITS53 - 1:                      # Rest kleiner als 2^-53: letzte Schwelle = 2^53
            tab.append(BITS53)
            break
        tab.append(t)
    return tuple(tab)


def raeumzeiten(seed: int, nr: int, r: int, art: str, n: int) -> list:
    """Die ersten n Räumzeiten einer Rutsche (ganze Ticks, mindestens 1): 'geo' je eine Ziehung aus dem Strom (Zufalls-Seed, Zweck Räumzeit, nr)
    über die Tabelle; 'det' konstant r (ohne Ziehung)."""
    if art == "det":
        return [int(r)] * n
    if art != "geo":
        raise ValueError(art)
    tab = raeum_tabelle(r)
    rng = strom(seed, ZWECK_RAEUMZEIT, nr)
    return [1 + bisect_right(tab, rng.next_u64() >> 11) for _ in range(n)]
