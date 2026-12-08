"""Ring-Simulator des Paket-Hubs (Modell V2 §0, Beschreibung vollständig in KERN.md): Eingabestellen -> Ring -> Rutschen mit Kapazität q und Räumzeit.

Ein Tick ist ein Ringschritt. Je Tick in fester Reihenfolge: (1) der Ring dreht (Tray j steht im Tick t am Ort (j + t) mod L), (2) fällige Räumungen
enden (Rutsche frei, das nächste Paket derselben Rutsche beginnt im selben Tick), (3) Ankünfte stellen sich an, (4) jede Rutsche c = 0, 1, ...: liegt am
Rutschenort ein Paket für sie und ist Platz frei (n < q), wird es entnommen, sonst Verpasser (eine Runde weiter), (5) jede Stelle in Indexreihenfolge:
Tray am Ort leer, Schlange nicht leer, Abstand >= g: Eingabe. Nur Standardbibliothek."""

import heapq
from collections import deque

from dzo_zufall import ankuenfte, gewichte, raeumzeiten, zieh_ziele

L_STANDARD, C_STANDARD, K_STANDARD, G_STANDARD = 60, 12, 4, 4
T_STANDARD, WARM_STANDARD, TAIL_STANDARD = 16000, 4000, 2000


def orte(L=60, C=12, k=4):
    """Rutschen an 5c + 2, Stellen an 5 * round(j * C / k) (Standardring Ring 60 mit 12 Rutschen)."""
    if L == 60 and C == 12:
        return [5 * c + 2 for c in range(C)], [5 * ((j * C + k // 2) // k) % 60 for j in range(k)]
    raise ValueError("Orte nur für den Standardring (L = 60, C = 12); sonst explizit angeben")


def std_par(k=4, g=4, q=2, L=60, C=12):
    cpos, spos = orte(L, C, k)
    return {"L": L, "C": C, "k": k, "g": g, "q": q, "cpos": cpos, "spos": spos}


def eingaben(seed, *, T, assign, w, r=24, art="geo", C=12, lam=None, saturiert=False, raeum_nr=None, n_pakete=None):
    """Alle Zufallseingaben eines Laufs. Offen (lam): Poisson-Ankünfte je Tick; saturiert: die Stellen finden immer ein Paket (n_pakete Pakete, Standard T + 20).
    `r`: mittlere Räumzeit (ganze Zahl) für alle Rutschen oder eine Liste je Rutsche; `art`: 'geo' oder 'det'; `raeum_nr[c]`: Nummer des Räumzeitstroms der Rutsche c
    (Standard c; mit Lastrang statt Rutschennummer bleibt die Folge einer Last beim Umlagern erhalten)."""
    w = tuple(w)
    if saturiert:
        arr = []
        n = (T + 20) if n_pakete is None else n_pakete
    else:
        arr = ankuenfte(seed, T, lam)
        n = len(arr)
    zd = zieh_ziele(seed, n, w)
    chute = [assign[d] for d in zd]
    r_vec = [r] * C if isinstance(r, int) else list(r)
    nr = list(range(C)) if raeum_nr is None else list(raeum_nr)
    zaehl = [0] * C
    for c in chute:
        zaehl[c] += 1
    svc = [raeumzeiten(seed, nr[c], r_vec[c], art, zaehl[c] + 1) for c in range(C)]
    return {"arr": arr, "chute": chute, "svc": svc, "zd": zd}


def lauf(E, par, Tend, warm=0, bis_leer=False, kappe=None, saturiert=False):
    """Ein Lauf. Ticks 0..Tend-1 (bei bis_leer bis zur Leerung, höchstens kappe). Gibt Zeitstempel je Paket zurück (-1: nicht erreicht)."""
    L, C, k, g, q = par["L"], par["C"], par["k"], par["g"], par["q"]
    cpos, spos = par["cpos"], par["spos"]
    arr, pchute, svc = E["arr"], E["chute"], E["svc"]
    Nn = len(pchute) if saturiert else len(arr)
    chute_of = list(pchute[:Nn])
    ind = [-1] * Nn
    disc = [-1] * Nn
    loaded = [-1] * Nn
    miss = [0] * Nn
    statn = [-1] * Nn
    ring = [-1] * L
    n = [0] * C
    si = [0] * C
    cq = [deque() for _ in range(C)]
    ev = []
    queue = deque()
    ai = 0
    nxt = 0
    last = [-10 ** 9] * k
    insys = 0
    summe_n = 0
    in_ring = 0
    t = 0
    zaehl_fenster = 0
    if kappe is None:
        kappe = Tend
    ende_grenze = kappe if bis_leer else Tend
    cposl = list(enumerate(cpos))
    sposl = list(enumerate(spos))
    hpush, hpop = heapq.heappush, heapq.heappop
    while t < ende_grenze:
        if in_ring == 0 and not queue and not saturiert:
            nxt_t = ende_grenze
            if ai < Nn and arr[ai] < nxt_t:
                nxt_t = arr[ai]
            if ev and ev[0][0] < nxt_t:
                nxt_t = ev[0][0]
            if nxt_t > t:
                summe_n += insys * (nxt_t - t)
                t = nxt_t
                if t >= ende_grenze:
                    break
        while ev and ev[0][0] == t:
            _, c = hpop(ev)
            x = cq[c].popleft()
            loaded[x] = t
            n[c] -= 1
            insys -= 1
            if warm <= t < Tend:
                zaehl_fenster += 1
            if n[c] > 0:
                d = svc[c][si[c]]
                si[c] += 1
                hpush(ev, (t + d, c))
        while ai < Nn and not saturiert and arr[ai] == t:
            queue.append(ai)
            ai += 1
            insys += 1
        for c, pc in cposl:
            j = (pc - t) % L
            x = ring[j]
            if x >= 0 and chute_of[x] == c:
                if n[c] < q:
                    ring[j] = -1
                    in_ring -= 1
                    disc[x] = t
                    cq[c].append(x)
                    n[c] += 1
                    if n[c] == 1:
                        d = svc[c][si[c]]
                        si[c] += 1
                        hpush(ev, (t + d, c))
                else:
                    miss[x] += 1
        for s, ps in sposl:
            if t - last[s] >= g:
                j = (ps - t) % L
                if ring[j] < 0:
                    if saturiert:
                        if nxt >= Nn:
                            continue
                        x = nxt
                        nxt += 1
                        insys += 1
                    elif queue:
                        x = queue.popleft()
                    else:
                        continue
                    ring[j] = x
                    in_ring += 1
                    ind[x] = t
                    statn[x] = s
                    last[s] = t
        summe_n += insys
        t += 1
        if bis_leer and in_ring == 0 and not queue and not ev and ai >= Nn:
            break
    leer = (in_ring == 0 and not queue and not ev and ai >= Nn) if not saturiert else False
    return {"ind": ind, "disc": disc, "loaded": loaded, "miss": miss, "stat": statn, "arr": list(arr[:Nn]) if not saturiert else None,
            "fenster": zaehl_fenster, "summe_n": summe_n, "t_ende": t, "leer": leer, "in_ring": in_ring, "queue": len(queue),
            "n_rutsche": list(n), "insys": insys, "chute_of": chute_of}


def kennzahlen_offen(res, warm=WARM_STANDARD, T=T_STANDARD, tail=TAIL_STANDARD):
    """Durchsatz im Messfenster [warm, T) in Räumungen je Tick; Rezirkulationsanteil (Anteil mit mindestens einem Verpasser) und mittlere
    Verpasserzahl der im Fenster [warm, T - tail] eingegebenen Pakete; mittlere Ringfahrzeit (Eingabe bis Entnahme) derselben Pakete (nur entnommene)."""
    X = res["fenster"] / float(T - warm)
    sel = [i for i, a in enumerate(res["ind"]) if warm <= a <= T - tail]
    if sel:
        f = sum(1 for i in sel if res["miss"][i] > 0) / len(sel)
        m = sum(res["miss"][i] for i in sel) / len(sel)
        entn = [i for i in sel if res["disc"][i] >= 0]
        ring = sum(res["disc"][i] - res["ind"][i] for i in entn) / len(entn) if entn else float("nan")
    else:
        f = m = ring = float("nan")
    return {"X": X, "f": f, "verpasser": m, "ring": ring, "n_fenster": len(sel)}


def lauf_offen(seed, *, s, regel="G", q=2, r=24, art="geo", rho=1.2, k=4, g=4, zaehlgrenze=None, speeds=None, perm=None, raeum_nr=None,
               T=T_STANDARD, warm=WARM_STANDARD, tail=TAIL_STANDARD, lam=None, assign=None, D=36, C=12):
    """Ein offener Lauf in einem Aufruf: Gewichte, Zuordnung (oder `assign` direkt; mit `perm` auf eine Lage umgelegt), Eingaben, Lauf, Kennzahlen.
    lam = rho * C / mittlere Räumzeit, wenn nicht angegeben. Gibt (Kennzahlen, Lauf, Eingaben) zurück."""
    from dzo_zuordnung import lage_zuordnung, zuordnung

    w = gewichte(s, D)
    r_vec = [r] * C if isinstance(r, int) else list(r)
    if assign is None:
        assign = zuordnung(regel, w, seed, C, zaehlgrenze, speeds)
    if perm is not None:
        assign = lage_zuordnung(assign, perm)
    if lam is None:
        lam = rho * C / (sum(r_vec) / C)
    E = eingaben(seed, T=T, assign=assign, w=w, r=r_vec, art=art, C=C, lam=lam, raeum_nr=raeum_nr)
    res = lauf(E, std_par(k=k, g=g, q=q, C=C), T, warm=warm)
    kz = kennzahlen_offen(res, warm, T, tail)
    return kz, res, E
