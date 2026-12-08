"""Messfunktionen des Baus: je Einstellung die Läufe über Zufalls-Seeds (M1 Zählgrenze, M2 gemischte Räumzeiten, M3/N1 Lage, M4 Vorhersage, N3 K-Abstand,
Kette gegen Simulation) und die Abschaltprüfung. Rohwerte, keine Urteile: die Schwellen stehen in BAU_HYPOTHESEN.md, die Verdikte in `dzo_evaluation`."""

import hashlib

from dzo_algorithm import hash_liste
from dzo_evaluation import mittel_se, r_vektor
from dzo_kette import durchsatz as kette_durchsatz
from dzo_modell import eingaben, lauf, lauf_offen, std_par
from dzo_zufall import gewichte
from dzo_zuordnung import UNENDLICH, anteile, lage_zuordnung, lastmass, untere_schranke, vorhersage, zuordnung

C0 = 12
SEEDS_HAUPT = tuple(range(12200, 12208))
SEEDS_BESTAETIGUNG = tuple(range(12210, 12218))


def strom_hash(E):
    """Hash von Ankünften und Zielfolge (Stromtrennung: ändert sich nicht, wenn nur Zuordnung, Zählgrenze oder Lage wechseln)."""
    return hashlib.sha256((hash_liste(E["arr"]) + hash_liste(E["zd"])).encode("ascii")).hexdigest()


def m1_zaehlgrenze(c, seeds=SEEDS_HAUPT, zs=(3, 4, 6, UNENDLICH), rho=1.2):
    """Durchsatz je Zählgrenze z (G mit Zählgrenze z; z = ∞ ist L) über die Zufalls-Seeds, gepaart; dazu größter Rutschenanteil, Zuordnungen, Stromhash-Abweichungen."""
    w = gewichte(c["s"])
    ass = {z: zuordnung("G", w, 0, C0, z) for z in zs}
    x = {z: [] for z in zs}
    abw = 0
    for sd in seeds:
        hashes = set()
        for z in zs:
            kz, _, E = lauf_offen(sd, s=c["s"], assign=ass[z], q=c["q"], r=c["r"], art=c["art"], rho=rho)
            x[z].append(kz["X"])
            hashes.add(strom_hash(E))
        abw += len(hashes) != 1
    return {"X": x, "m_max": {z: max(anteile(ass[z], w, C0)) for z in zs}, "assign": ass, "hash_abweichungen": abw, "seeds": len(seeds)}


def m4_regeln(c, seeds=SEEDS_HAUPT, regeln=("G", "K", "Z", "P", "L"), rho=1.2):
    """Durchsatz und Vorhersage X_vor je Regel über die Zufalls-Seeds (Z je Zufalls-Seed neu gezogen)."""
    w = gewichte(c["s"])
    lam = rho * C0 / c["r"]
    X = {r: [] for r in regeln}
    V = {r: [] for r in regeln}
    for sd in seeds:
        for regel in regeln:
            a = zuordnung(regel, w, sd, C0)
            m = anteile(a, w, C0)
            V[regel].append(vorhersage(lam, C0, c["r"], max(m)))
            X[regel].append(lauf_offen(sd, s=c["s"], assign=a, q=c["q"], r=c["r"], art=c["art"], rho=rho)[0]["X"])
    return {"X": X, "X_vor": V}


def m2_gemischt(z, seeds=SEEDS_HAUPT, rho=1.2, regeln=("G", "L", "Lr", "Kl", "Lz")):
    """Eine Zelle von Raster B (Grund-Einstellung z mit Anordnung z['anordnung']): Durchsatz je Regel; dazu u_max je Regel und die untere Schranke u*."""
    w = gewichte(z["s"])
    rv = r_vektor(z["paar"], z["anordnung"])
    X = {r: [] for r in regeln}
    umax = {}
    for sd in seeds:
        for regel in regeln:
            a = zuordnung(regel, w, sd, C0, None, rv)
            umax.setdefault(regel, lastmass(anteile(a, w, C0), rv))
            X[regel].append(lauf_offen(sd, s=z["s"], assign=a, q=z["q"], r=rv, art=z["art"], rho=rho)[0]["X"])
    return {"X": X, "umax": umax, "u_stern": untere_schranke(w, rv)}


def m3_lage(c, perms, seeds, rho=1.2, lastrang=True):
    """Durchsatz und mittlere Ringfahrzeit je Lage (perms) und Zufalls-Seed; Räumzeitstrom am Lastrang (raeum_nr[perm[i]] = i) oder an der Rutschennummer."""
    w = gewichte(c["s"])
    ak = zuordnung("K", w, 0, C0)
    X = [[] for _ in perms]
    ring = [[] for _ in perms]
    for j, perm in enumerate(perms):
        raeum_nr = None
        if lastrang:
            raeum_nr = [0] * C0
            for i, p in enumerate(perm):
                raeum_nr[p] = i
        for sd in seeds:
            kz, _, _ = lauf_offen(sd, s=c["s"], assign=lage_zuordnung(ak, perm), q=c["q"], r=c["r"], art=c["art"], rho=rho, raeum_nr=raeum_nr)
            X[j].append(kz["X"])
            ring[j].append(kz["ring"])
    return {"X": X, "ring": ring}


def kette_gegen_simulation(q, p0, r=3, seeds=range(13000, 13400), T=60000, warm=2000, L=6, cpos=(2, 5), ps=0):
    """Gesättigte Stelle, zwei Rutschen, Anteile (p0, 1 - p0): Durchsatz der Simulation (Mittel über die Zufalls-Seeds) gegen die exakte Kette.
    Gibt exakt, Simulationsmittel, relativen Abstand und z-Wert zurück."""
    ex = kette_durchsatz(L, list(cpos), ps, q, r, [p0, 1 - p0])["X"]
    par = {"L": L, "C": 2, "k": 1, "g": 1, "q": q, "cpos": list(cpos), "spos": [ps]}
    xs = []
    for sd in seeds:
        E = eingaben(sd, T=T, assign=[0, 1], w=(p0, 1 - p0), r=r, art="geo", C=2, saturiert=True)
        xs.append(lauf(E, par, T, warm=warm, saturiert=True)["fenster"] / (T - warm))
    m, se = mittel_se(xs)
    return {"exakt": ex, "sim": m, "se": se, "abstand_rel": (m - ex) / ex, "z": (m - ex) / se if se else float("nan"), "n": len(xs)}


# ---------------------------------------------------------------- Abschaltprüfung
def lpt_referenz(w, C, z=None):
    """Unabhängige Fassung der LPT-Regel (anders geschrieben als `dzo_zuordnung.lpt`: Gewichtsreihenfolge als Sortierung, Rutschenwahl als Schleife)."""
    D = len(w)
    ordnung = sorted(range(D), key=lambda d: (-w[d], d))
    last = [0.0] * C
    zahl = [0] * C
    res = [-1] * D
    for d in ordnung:
        best = None
        for c in range(C):
            if z is not None and zahl[c] >= z:
                continue
            if best is None or last[c] < last[best]:
                best = c
        res[d] = best
        last[best] += w[d]
        zahl[best] += 1
    return res


def _lauf_kurz(a, c, sd, eingaben_fn):
    w = gewichte(c["s"])
    E = eingaben_fn(sd, T=1500, assign=a, w=w, r=c["r"], art=c["art"], C=C0, lam=1.2 * C0 / c["r"])
    return lauf(E, std_par(q=c["q"]), 1500, warm=300), E


def abschaltpruefung(raster, bausteine=None, seeds=(12200,), eingaben_fn=eingaben):
    """Baustein aus = Vorgänger bitgleich. Je Baustein und Prüfart eine Zählung [Vergleiche, Abweichungen]:
    Bausteine: 'zaehlgrenze3' (G gleich unabhängiger LPT mit 3), 'zaehlgrenze_inf' (z = ∞ gleich L), 'lage_id' (Lage id gleich K), 'lr_gleiche_raeumzeit' (Lr mit gleichen Räumzeiten gleich L).
    Prüfarten: 'zuordnung' (Tabellen gleich), 'lauf' (Zeitstempel bitgleich in einem kurzen Lauf), 'strom' (Hash von Ankünften und Zielfolge gleich dem Hash mit der Zuordnung K:
    die Zuordnung darf die Ströme nicht ändern). `bausteine` darf Ersatzfunktionen enthalten (Negativkontrolle): dict baustein -> (aus, vorgaenger); `eingaben_fn` ebenso."""
    from dzo_zuordnung import klumpend

    if bausteine is None:
        bausteine = {
            "zaehlgrenze3": (lambda w, c: zuordnung("G", w, 0, C0, 3), lambda w, c: lpt_referenz(w, C0, 3)),
            "zaehlgrenze_inf": (lambda w, c: zuordnung("G", w, 0, C0, UNENDLICH), lambda w, c: lpt_referenz(w, C0, None)),
            "lage_id": (lambda w, c: lage_zuordnung(zuordnung("K", w, 0, C0), list(range(C0))), lambda w, c: klumpend(len(w), C0)),
            "lr_gleiche_raeumzeit": (lambda w, c: zuordnung("Lr", w, 0, C0, None, [c["r"]] * C0), lambda w, c: lpt_referenz(w, C0, None)),
        }
    zaehl = {}
    for name, (aus, vorgaenger) in bausteine.items():
        for art in ("zuordnung", "lauf", "strom"):
            zaehl[(name, art)] = [0, 0]
        for c in raster:
            w = gewichte(c["s"])
            a_aus, a_vor = list(aus(w, c)), list(vorgaenger(w, c))
            zaehl[(name, "zuordnung")][0] += 1
            zaehl[(name, "zuordnung")][1] += a_aus != a_vor
            for sd in seeds:
                (r1, E1), (r2, _) = _lauf_kurz(a_aus, c, sd, eingaben_fn), _lauf_kurz(a_vor, c, sd, eingaben_fn)
                zaehl[(name, "lauf")][0] += 1
                zaehl[(name, "lauf")][1] += any(r1[k] != r2[k] for k in ("ind", "disc", "loaded", "miss"))
                _, E_k = _lauf_kurz(klumpend(len(w), C0), c, sd, eingaben_fn)
                zaehl[(name, "strom")][0] += 1
                zaehl[(name, "strom")][1] += strom_hash(E1) != strom_hash(E_k)
    return zaehl
