"""Live-Rechnungen der App: kleine Fassungen der Vorrechnungen (wenige Zufalls-Seeds, eine Einstellung), nur aus Funktionen des Kerns.

Keine Zufalls-Seeds außerhalb von 12200 bis 12207 (die ersten n des Hauptlaufs); Ankünfte, Ziele und Räumzeitströme sind in allen verglichenen Läufen gepaart.
Die Funktionen sind rein (gleiche Eingabe, gleiche Ausgabe) und werden in der App mit `st.cache_data` und einem Spinner aufgerufen.
Rückgaben sind Zahlen und Listen; die Urteile bildet `dzo_evaluation`."""

import dzo_constants as C
import dzo_evaluation as ev
import dzo_kette as K
import dzo_messung as ms
import dzo_modell as M
from dzo_zufall import gewichte
from dzo_zuordnung import UNENDLICH, anteile, lage_zuordnung, lagen, zuordnung

W4 = (0.4, 0.3, 0.2, 0.1)          # Ziele des Handbeispiels (Plan §5, Teil D)
ZIELE_HANDBEISPIEL = ("a", "a", "b", "d", "c", "b", "a", "c")
C12 = C.RUTSCHEN


def seeds(n):
    """Die ersten n Zufalls-Seeds des Hauptlaufs (12200 bis 12207)."""
    n = max(1, min(int(n), len(C.LIVE_SEEDS)))
    return C.LIVE_SEEDS[:n]


def mittel(x):
    return sum(x) / len(x)


# ---------------------------------------------------------------- E1: Lage
def fahrstrecke(m_rang, perm):
    """Fahrstreckenmaß ab Stelle 0: Summe über die Rutschen (Anteil des Lastrangs mal Ort der Rutsche auf seinem Platz); Ort der Rutsche p ist (5p + 2) mod 60."""
    return sum(m_rang[rg] * ((5 * perm[rg] + 2) % 60) for rg in range(len(perm)))


def lage_live(s, regel, q, r, art, regime, strom_an, n_seeds):
    """9 Lagen derselben Last (Zuordnung `regel`, Lastrang i wandert auf Platz perm[i]): Durchsatz bei ρ_nom 1,2 und mittlere Ringfahrzeit im Betrieb `regime`.
    Regime N: Zufluss so, dass die heißeste Rutsche zu 50 % ausgelastet ist; Regime R: ρ_nom 0,5. Räumzeitstrom am Lastrang oder an der Rutschennummer."""
    sd = seeds(n_seeds)
    w = gewichte(s)
    basis = zuordnung(regel, w, sd[0], C12)
    m_rang = anteile(basis, w, C12)
    lam = 0.5 * C12 / r if regime == "R" else 0.5 / (max(m_rang) * r)
    perms = lagen(C12, 0)
    x, ring = [], []
    for perm in perms:
        raeum_nr = None
        if strom_an == "lastrang":
            raeum_nr = [0] * C12
            for i, p in enumerate(perm):
                raeum_nr[p] = i
        a = lage_zuordnung(basis, perm)
        xs, rs = [], []
        for z in sd:
            xs.append(M.lauf_offen(z, s=s, assign=a, q=q, r=r, art=art, rho=C.RHO_NOM, raeum_nr=raeum_nr)[0]["X"])
            rs.append(M.lauf_offen(z, s=s, assign=a, q=q, r=r, art=art, lam=lam, raeum_nr=raeum_nr)[0]["ring"])
        x.append(xs)
        ring.append(rs)
    x_mittel = [mittel(v) for v in x]
    ring_mittel = [mittel(v) for v in ring]
    fahr = [fahrstrecke(m_rang, p) for p in perms]
    nach = any(ev.nachweisbar([a - b for a, b in zip(ring[j], ring[0])]) for j in range(1, len(perms)))
    rang = ev.spearman(fahr, ring_mittel) if max(fahr) - min(fahr) > 1e-9 else float("nan")
    return {
        "x_mittel": x_mittel, "ring_mittel": ring_mittel, "fahrstrecke": fahr, "lam": lam, "m_max": max(m_rang), "n_seeds": len(sd), "lagen": len(perms),
        "abweichung_pct": 100 * max(abs(v - x_mittel[0]) for v in x_mittel) / x_mittel[0], "spanne_ring_pct": 100 * ev.spanne(ring_mittel),
        "ring_nachweisbar": bool(nach), "rang": rang,
    }


# ---------------------------------------------------------------- E2: Zählgrenze
def anteile_je_rutsche(s, zaehlgrenze):
    """Anteile je Rutsche für G mit Zählgrenze (None: keine Grenze, also L) und für K; keine Simulation."""
    w = gewichte(s)
    z = None if zaehlgrenze is None else int(zaehlgrenze)
    g = zuordnung("G", w, 0, C12, z)
    return {"G": anteile(g, w, C12), "K": anteile(zuordnung("K", w, 0, C12), w, C12), "L": anteile(zuordnung("L", w, 0, C12), w, C12)}


def zaehlgrenze_live(s, q, r, art, n_seeds):
    """Durchsatz bei Zählgrenze 3, 4, 6 und ∞ (G mit Zählgrenze; ∞ ist L) sowie der klumpenden Zuordnung K, gepaart über die Zufalls-Seeds."""
    sd = seeds(n_seeds)
    c = {"s": s, "q": q, "r": r, "art": art}
    m1 = ms.m1_zaehlgrenze(c, seeds=sd)
    x = {("inf" if z == UNENDLICH else str(z)): mittel(v) for z, v in m1["X"].items()}
    w = gewichte(s)
    ak = zuordnung("K", w, 0, C12)
    xk = mittel([M.lauf_offen(z, s=s, assign=ak, q=q, r=r, art=art, rho=C.RHO_NOM)[0]["X"] for z in sd])
    m_max = {("inf" if z == UNENDLICH else str(z)): v for z, v in m1["m_max"].items()}
    m_max["K"] = max(anteile(ak, w, C12))
    return {
        "X": x, "X_K": xk, "m_max": m_max, "verlust3_pct": 100 * ev.abstand(x["inf"], x["3"]), "verlust4_pct": 100 * ev.abstand(x["inf"], x["4"]),
        "verlust6_pct": 100 * ev.abstand(x["inf"], x["6"]), "k_unter_g_pct": 100 * ev.abstand(x["3"], xk), "k_unter_l_pct": 100 * ev.abstand(x["inf"], xk),
        "hash_abweichungen": m1["hash_abweichungen"], "n_seeds": len(sd),
    }


# ---------------------------------------------------------------- E3: gemischte Räumzeiten
def gemischt_live(s, paar, q, art, n_seeds):
    """Beide Anordnungen (A: gerade Rutschen schnell, B: Rutschen 0 bis 5 langsam) für alle fünf Regeln (G, L, Lr, Kl, Lz), gepaart über die Zufalls-Seeds."""
    sd = seeds(n_seeds)
    schnell, langsam = paar
    out = {"n_seeds": len(sd), "paar": (schnell, langsam)}
    for anord in ("A", "B"):
        z = {"s": s, "paar": (schnell, langsam), "anordnung": anord, "q": q, "art": art}
        e = ms.m2_gemischt(z, seeds=sd)
        x = {regel: mittel(v) for regel, v in e["X"].items()}
        out[anord] = {"X": x, "umax": e["umax"], "u_stern": e["u_stern"], "l_unter_lr_pct": 100 * ev.abstand(x["Lr"], x["L"]),
                      "lz_unter_lr_pct": 100 * ev.abstand(x["Lr"], x["Lz"]), "g_unter_lr_pct": 100 * ev.abstand(x["Lr"], x["G"])}
    return out


# ---------------------------------------------------------------- E4: Lastmaß als Vorhersage
def vorhersage_live(s, q, r, art, n_seeds):
    """Durchsatz und Vorhersage X_vor = min(λ, C / r, 1 / (m_max · r)) je Regel G, K, Z, P, L bei ρ_nom 1,2; Verhältnis X / X_vor."""
    sd = seeds(n_seeds)
    e = ms.m4_regeln({"s": s, "q": q, "r": r, "art": art}, seeds=sd)
    x = {regel: mittel(v) for regel, v in e["X"].items()}
    v = {regel: mittel(val) for regel, val in e["X_vor"].items()}
    return {"X": x, "X_vor": v, "verhaeltnis": {regel: x[regel] / v[regel] for regel in x}, "n_seeds": len(sd)}


def bindet(verhaeltnis, s):
    """Hinweis, welche Grenze im Modell bindet: bei s = 0 begrenzt der Ring (P1), sonst im Normalfall die heißeste Rutsche; Werte unter 0,85 zeigen, dass die Formel dort nicht passt."""
    if verhaeltnis < ev.BAND_VORHERSAGE[0]:
        return "Ring und Rutschen zugleich oder nur der Ring: die Formel überschätzt den Durchsatz"
    return "die heißeste Rutsche (Band getroffen)"


# ---------------------------------------------------------------- E5: kleiner Fall
def kette_live(q, ant):
    """Exakter Durchsatz der Markow-Kette: Ring der Länge 6, Rutschen 2 und 5, eine gesättigte Stelle, Räumzeit geometrisch mit Mittel 3, Anteile `ant`."""
    e = K.durchsatz(6, [2, 5], 0, q, 3, list(ant))
    return {"X": e["X"], "zustaende": e["zustaende"], "rest": e["rest"], "q": q, "anteile": tuple(ant)}


def handbeispiel_spur():
    """Tick-Tabelle des Handbeispiels (Ring der Länge 6, Rutschen 2 und 5, eine Stelle, q = 1, Räumzeit 3, acht Pakete mit den Zielen a a b d c b a c): G gegen K."""
    index = {"a": 0, "b": 1, "c": 2, "d": 3}
    out = {}
    for regel in ("G", "K"):
        a = zuordnung(regel, W4, C=2)
        ch = [a[index[z]] for z in ZIELE_HANDBEISPIEL]
        E = {"arr": [0] * 8, "chute": ch, "svc": [[3] * 400, [3] * 400], "zd": [0] * 8}
        par = {"L": 6, "C": 2, "k": 1, "g": 1, "q": 1, "cpos": [2, 5], "spos": [0]}
        res = M.lauf(E, par, 400, bis_leer=True, kappe=400)
        out[regel] = {"rutsche": ch, "eingabe": res["ind"][:8], "entnahme": res["disc"][:8], "verladung": res["loaded"][:8], "verpasser": res["miss"][:8]}
        out[regel].update({"verpasser_summe": sum(res["miss"][:8]), "verladung_summe": sum(res["loaded"][:8]), "letzte_verladung": max(res["loaded"][:8])})
    return out
