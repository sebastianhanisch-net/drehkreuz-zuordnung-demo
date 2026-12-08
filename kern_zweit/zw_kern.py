"""Zweite, eigenständige Umsetzung des Modells nach KERN.md (ohne Einblick in die erste Umsetzung)."""

import bisect
import decimal
import hashlib
from collections import deque
from decimal import Decimal

MASK = (1 << 64) - 1
TWO53 = 1 << 53
CTX = decimal.Context(prec=60, rounding=decimal.ROUND_HALF_EVEN)
decimal.setcontext(CTX)

PLAETZE = 60


# ---------------------------------------------------------------- Zufall
class Sm64:
    def __init__(self, zustand):
        self.z = zustand & MASK

    def ausgabe(self):
        self.z = (self.z + 0x9E3779B97F4A7C15) & MASK
        z = self.z
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def zufall(self):
        return (self.ausgabe() >> 11) / float(TWO53)

    def unter(self, n):
        return self.ausgabe() % n

    def mischen(self, liste):
        for i in range(len(liste) - 1, 0, -1):
            j = self.unter(i + 1)
            liste[i], liste[j] = liste[j], liste[i]


def strom(seed, zweck, nummer):
    h1 = Sm64(seed).ausgabe()
    h2 = Sm64((h1 + zweck) & MASK).ausgabe()
    h3 = Sm64((h2 + nummer) & MASK).ausgabe()
    return Sm64(h3)


# ---------------------------------------------------------------- Tabellen
def pois_tabelle(lam):
    if lam <= 0:
        return [TWO53]
    lam_d = Decimal(lam)
    p = CTX.exp(CTX.minus(lam_d))
    kum = p
    tab = []
    k = 0
    while True:
        t = int(CTX.multiply(kum, TWO53))
        if t >= TWO53 - 1:
            tab.append(TWO53)
            return tab
        tab.append(t)
        k += 1
        p = CTX.divide(CTX.multiply(p, lam_d), k)
        kum = CTX.add(kum, p)


_GEO = {}


def geo_tabelle(r):
    if r in _GEO:
        return _GEO[r]
    q = CTX.subtract(1, CTX.divide(1, Decimal(r)))
    u = Decimal(1)
    tab = []
    while True:
        u = CTX.multiply(u, q)
        t = int(CTX.multiply(CTX.subtract(1, u), TWO53))
        if t >= TWO53 - 1:
            tab.append(TWO53)
            break
        tab.append(t)
    _GEO[r] = tab
    return tab


def gewichte(s, D):
    sd = Decimal(repr(float(s)))
    roh = []
    for d in range(D):
        if sd == 0:
            roh.append(Decimal(1))
        else:
            roh.append(CTX.power(Decimal(d + 1), CTX.minus(sd)))
    summe = Decimal(0)
    for x in roh:
        summe = CTX.add(summe, x)
    return [float(CTX.divide(x, summe)) for x in roh]


# ---------------------------------------------------------------- Zuordnung
def _rang_sortiert(w):
    return sorted(range(len(w)), key=lambda d: (-w[d], d))


def _lpt(w, C, grenze, speeds, rang):
    D = len(w)
    if grenze is not None and grenze * C < D:
        raise ValueError("Zaehlgrenze zu klein")
    last = [0.0] * C
    anz = [0] * C
    res = [None] * D
    for d in _rang_sortiert(w):
        best = None
        bestkey = None
        for c in range(C):
            if grenze is not None and anz[c] >= grenze:
                continue
            if speeds is None:
                wert = last[c]
            else:
                wert = (last[c] + w[d]) * speeds[c]
            key = (wert, rang[c])
            if bestkey is None or key < bestkey:
                bestkey = key
                best = c
        res[d] = best
        last[best] += w[d]
        anz[best] += 1
    return res


def zuordnung(regel, w, seed=0, C=12, zaehlgrenze=None, speeds=None):
    D = len(w)
    per = -(-D // C)
    rang = list(range(C))
    if regel == "G":
        return _lpt(w, C, per if zaehlgrenze is None else zaehlgrenze, None, rang)
    if regel == "L":
        return _lpt(w, C, zaehlgrenze, None, rang)
    if regel == "Lr":
        return _lpt(w, C, zaehlgrenze, speeds, rang)
    if regel == "Lz":
        perm = list(range(C))
        strom(seed, 6, 0).mischen(perm)
        rang = [0] * C
        for i in range(C):
            rang[perm[i]] = i
        return _lpt(w, C, zaehlgrenze, None, rang)
    if regel == "K":
        return [d // per for d in range(D)]
    if regel == "P":
        from math import gcd
        if gcd(5, C) != 1:
            raise ValueError("5 und C nicht teilerfremd")
        return [(5 * (d // per)) % C for d in range(D)]
    if regel == "Z":
        perm = list(range(D))
        strom(seed, 4, 0).mischen(perm)
        res = [None] * D
        for i in range(D):
            res[perm[i]] = i // per
        return res
    if regel == "Kl":
        ordnung = sorted(range(C), key=lambda c: (-speeds[c], -c))
        res = [None] * D
        for rg, d in enumerate(_rang_sortiert(w)):
            res[d] = ordnung[rg // per]
        return res
    raise ValueError("unbekannte Regel " + str(regel))


# ---------------------------------------------------------------- Hash
def hash_text(folge):
    if folge and isinstance(folge[0], (list, tuple)):
        text = ",".join("[" + ",".join(str(x) for x in inner) + "]" for inner in folge)
    else:
        text = ",".join(str(x) for x in folge)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def hash_text_verschachtelt(listen):
    text = ",".join("[" + ",".join(str(x) for x in inner) + "]" for inner in listen)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


# ---------------------------------------------------------------- Lauf
def orte(C, k):
    rut = [5 * c + 2 for c in range(C)]
    stel = [(5 * ((j * C + k // 2) // k)) % PLAETZE for j in range(k)]
    return rut, stel


def lauf(cfg):
    seed = cfg["seed"]
    s = cfg["s"]
    regel = cfg["regel"]
    C = cfg.get("C", 12)
    D = cfg.get("D", 36)
    q = cfg.get("q", 1)
    k = cfg.get("k", 4)
    g = cfg.get("g", 4)
    T = cfg.get("T", 16000)
    warm = cfg.get("warm", 4000)
    tail = cfg.get("tail", 2000)
    art = cfg.get("art", "geo")
    rho = cfg.get("rho", 1.2)
    r = cfg.get("r", 24)
    rl = list(r) if isinstance(r, (list, tuple)) else [r] * C
    lam = cfg.get("lam")
    if lam is None:
        lam = rho * C / (sum(rl) / C)

    # Gewichte, Zuordnung
    w = gewichte(s, D)
    zu = zuordnung(regel, w, seed=seed, C=C, zaehlgrenze=cfg.get("zaehlgrenze"), speeds=cfg.get("speeds"))
    lage = cfg.get("perm")
    if lage is not None:
        zu = [lage[c] for c in zu]

    # Ankuenfte
    tab = pois_tabelle(lam)
    st = strom(seed, 1, 0)
    ank = []
    for t in range(T):
        v = st.ausgabe() >> 11
        for _ in range(bisect.bisect_right(tab, v)):
            ank.append(t)
    n = len(ank)

    # Ziele
    cum = []
    acc = 0.0
    for x in w:
        acc += x
        cum.append(acc)
    st = strom(seed, 2, 0)
    ziel = []
    for i in range(n):
        u = st.zufall()
        d = bisect.bisect_right(cum, u)
        ziel.append(min(d, D - 1))
    rut_von = [zu[z] for z in ziel]

    # Raeumzeitfolgen
    anz_c = [0] * C
    for c in rut_von:
        anz_c[c] += 1
    nr = cfg.get("raeum_nr")
    folgen = []
    for c in range(C):
        laenge = anz_c[c] + 1
        if art == "det":
            folgen.append([rl[c]] * laenge)
        else:
            tb = geo_tabelle(rl[c])
            sc = strom(seed, 3, c if nr is None else nr[c])
            folgen.append([1 + bisect.bisect_right(tb, sc.ausgabe() >> 11) for _ in range(laenge)])

    # Simulation
    rut_ort, stel_ort = orte(C, k)
    tray = [-1] * PLAETZE
    ind = [-1] * n
    disc = [-1] * n
    loaded = [-1] * n
    miss = [0] * n
    stat = [-1] * n
    belegung = [0] * C
    inhalt = [deque() for _ in range(C)]
    ende = [None] * C
    gestartet = [0] * C
    letzte = [None] * k
    schlange = deque()
    naechste = 0
    summe_n = 0
    n_geladen = 0

    for t in range(T):
        # 1 Raeumungen enden
        for c in range(C):
            if ende[c] == t:
                pk = inhalt[c].popleft()
                loaded[pk] = t
                n_geladen += 1
                belegung[c] -= 1
                ende[c] = None
                if belegung[c] > 0:
                    ende[c] = t + folgen[c][gestartet[c]]
                    gestartet[c] += 1
        # 2 Ankuenfte
        while naechste < n and ank[naechste] == t:
            schlange.append(naechste)
            naechste += 1
        # 3 Rutschen
        for c in range(C):
            j = (rut_ort[c] - t) % PLAETZE
            pk = tray[j]
            if pk >= 0 and rut_von[pk] == c:
                if belegung[c] < q:
                    disc[pk] = t
                    tray[j] = -1
                    belegung[c] += 1
                    inhalt[c].append(pk)
                    if belegung[c] == 1:
                        ende[c] = t + folgen[c][gestartet[c]]
                        gestartet[c] += 1
                else:
                    miss[pk] += 1
        # 4 Stellen
        for jj in range(k):
            j = (stel_ort[jj] - t) % PLAETZE
            if (letzte[jj] is None or t - letzte[jj] >= g) and tray[j] < 0 and schlange:
                pk = schlange.popleft()
                tray[j] = pk
                ind[pk] = t
                stat[pk] = jj
                letzte[jj] = t
        # 5 Zaehlung
        summe_n += naechste - n_geladen

    fenster = sum(1 for x in loaded if x >= 0 and warm <= x < T)
    in_ring = sum(1 for x in tray if x >= 0)

    sel = [i for i in range(n) if warm <= ind[i] <= T - tail]
    kz = {"X": fenster / (T - warm), "f": None, "verpasser": None, "ring": None, "n_fenster": len(sel)}
    if sel:
        kz["f"] = sum(1 for i in sel if miss[i] > 0) / len(sel)
        kz["verpasser"] = sum(miss[i] for i in sel) / len(sel)
        dd = [disc[i] - ind[i] for i in sel if disc[i] >= 0]
        kz["ring"] = (sum(dd) / len(dd)) if dd else None

    zeile = {
        "zuordnung": zu,
        "lam": lam,
        "n_pakete": n,
        "ankuenfte_hash": hash_text(ank),
        "ziele_hash": hash_text(ziel),
        "raeumzeiten_hash": hash_text_verschachtelt(folgen),
        "ind_hash": hash_text(ind),
        "disc_hash": hash_text(disc),
        "loaded_hash": hash_text(loaded),
        "miss_hash": hash_text(miss),
        "stat_hash": hash_text(stat),
        "fenster": fenster,
        "t_ende": T,
        "summe_n": summe_n,
        "summe_miss": sum(miss),
        "in_ring": in_ring,
        "queue": len(schlange),
        "kennzahlen": kz,
    }
    roh = {"ind": ind, "disc": disc, "loaded": loaded, "miss": miss, "stat": stat,
           "rut_von": rut_von, "rut_ort": rut_ort, "stel_ort": stel_ort, "q": q, "T": T}
    return zeile, roh


def selbstpruefung(roh):
    """Eigene Kontrollen (nur Plausibilität, kein Abgleich mit der ersten Umsetzung); gibt Zahl der Funde."""
    funde = 0
    ind, disc, loaded, miss, stat = roh["ind"], roh["disc"], roh["loaded"], roh["miss"], roh["stat"]
    for i in range(len(ind)):
        if ind[i] >= 0:
            if disc[i] >= 0:
                abst = (roh["rut_ort"][roh["rut_von"][i]] - roh["stel_ort"][stat[i]]) % PLAETZE
                if disc[i] - ind[i] != abst + PLAETZE * miss[i]:
                    funde += 1
                if loaded[i] >= 0 and loaded[i] <= disc[i]:
                    funde += 1
            elif loaded[i] >= 0:
                funde += 1
        else:
            if disc[i] >= 0 or loaded[i] >= 0 or miss[i] != 0:
                funde += 1
    return funde
