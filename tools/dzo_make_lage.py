"""Vorrechnen von Experiment E1 „Last statt Lage“: Durchsatz und mittlere Ringfahrzeit über neun Lagen derselben Last (Zuordnung K auf Lagen id, P und sieben zufälligen).

Teile:
  nachprobe_lastrang / nachprobe_nummer   Durchsatz (ρ_nom 1,2), Räumzeitstrom am Lastrang bzw. an der Rutschennummer, Zufalls-Seeds 12200 bis 12231 (32), 16 Einstellungen
                                          aus Raster A (12 mit s >= 0,6 für L1, 4 mit s = 0 für L3); X je Lage und Zufalls-Seed.
  ring_R_haupt / ring_N_haupt             mittlere Ringfahrzeit je Lage und Zufalls-Seed, Zufalls-Seeds 12200 bis 12223 (24), Räumzeitstrom am Lastrang (gepaart),
  ring_R_best / ring_N_best               Bestätigung auf den Zufalls-Seeds 12224 bis 12247 (24). Regime R: ρ_nom 0,5 (die heißeste Rutsche ist bei s >= 0,6 überlastet);
                                          Regime N: Zufluss so, dass die heißeste Rutsche zu 50 % ausgelastet ist (λ = 0,5 / (m_max · r)).
Lagen: `dzo_zuordnung.lagen(12, Nummer der Einstellung in Raster A)` (zufällige Lagen aus dem Raster-Zufalls-Seed 12250, Strom Zweck Lage). Der Räumzeitstrom der Last
bleibt beim Umlagern bei der Last (Lastrang), Ankünfte und Zielfolge sind in allen Lagen gleich. Rechenzeit je Teil: 2 bis 6 Minuten.
Aufruf siehe dzo_vorrechnen_lib.py (<teil> [--check])."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzo_vorrechnen_lib as V  # noqa: E402

import dzo_evaluation as ev  # noqa: E402
import dzo_messung as ms  # noqa: E402
from dzo_modell import lauf_offen  # noqa: E402
from dzo_zufall import gewichte  # noqa: E402
from dzo_zuordnung import anteile, lage_zuordnung, lagen, zuordnung  # noqa: E402

SEEDS_NACHPROBE = tuple(range(12200, 12232))
SEEDS_RING = {"haupt": tuple(range(12200, 12224)), "best": tuple(range(12224, 12248))}
WARM, T, TAIL = 4000, 16000, 2000


def einstellungen():
    """(Nummer in Raster A, Einstellung) für die 16 betrachteten Einstellungen: s >= 0,6 (12) und s = 0 (4)."""
    return [(i, c) for i, c in enumerate(ev.raster_a()) if c["s"] >= 0.6 - 1e-9 or c["s"] == 0.0]


def nachprobe_einstellung(idx, c, lastrang, seeds=SEEDS_NACHPROBE):
    e = ms.m3_lage(c, lagen(12, idx), seeds, lastrang=lastrang)
    return {"nr": idx, "s": c["s"], "q": c["q"], "art": c["art"], "r": c["r"], "X": e["X"]}


def nachprobe(lastrang):
    def f():
        kopf = V.kopf(SEEDS_NACHPROBE, abschnitt="lage_nachprobe", strom_an="lastrang" if lastrang else "rutschennummer", rho_nom=1.2, T=T, warm=WARM,
                      raster_seed=ev.RASTER_SEED, lagen=9)
        return {"kopf": kopf, "einstellungen": [nachprobe_einstellung(i, c, lastrang) for i, c in einstellungen()]}
    return f


def ring_einstellung(idx, c, regime, seeds):
    """Mittlere Ringfahrzeit, Anteil der Pakete an Stelle 0 und Fahrstreckenmaß je Lage (Räumzeitstrom am Lastrang)."""
    w = gewichte(c["s"])
    ak = zuordnung("K", w, 0, 12)
    m_rang = anteile(ak, w, 12)
    lam = 0.5 * 12.0 / c["r"] if regime == "R" else 0.5 / (max(m_rang) * c["r"])
    perms = lagen(12, idx)
    ring, a0, nf = [], [], []
    for perm in perms:
        raeum_nr = [0] * 12
        for i, p in enumerate(perm):
            raeum_nr[p] = i
        a = lage_zuordnung(ak, perm)
        rr, aa, nn = [], [], []
        for sd in seeds:
            kz, res, _ = lauf_offen(sd, s=c["s"], assign=a, q=c["q"], r=c["r"], art=c["art"], lam=lam, raeum_nr=raeum_nr)
            sel = [x for x, t in enumerate(res["ind"]) if WARM <= t <= T - TAIL]
            rr.append(kz["ring"])
            aa.append(sum(1 for x in sel if res["stat"][x] == 0) / len(sel))
            nn.append(len(sel))
        ring.append(rr)
        a0.append(aa)
        nf.append(nn)
    dist = [sum(m_rang[rg] * ((5 * perm[rg] + 2) % 60) for rg in range(12)) for perm in perms]
    return {"nr": idx, "s": c["s"], "q": c["q"], "art": c["art"], "r": c["r"], "lam": lam, "m_max": max(m_rang), "ring": ring, "anteil_stelle0": a0,
            "pakete_im_fenster": nf, "fahrstrecke": dist}


def ring(regime, menge):
    def f():
        seeds = SEEDS_RING[menge]
        kopf = V.kopf(seeds, abschnitt="lage_ring", regime=regime, menge=menge, T=T, warm=WARM, tail=TAIL, raster_seed=ev.RASTER_SEED, lagen=9,
                      betrieb="rho_nom 0,5" if regime == "R" else "heisseste Rutsche zu 50 % ausgelastet", strom_an="lastrang")
        return {"kopf": kopf, "einstellungen": [ring_einstellung(i, c, regime, seeds) for i, c in einstellungen()]}
    return f


TEILE = {
    "nachprobe_lastrang": (nachprobe(True), "lage_nachprobe_lastrang.json"),
    "nachprobe_nummer": (nachprobe(False), "lage_nachprobe_nummer.json"),
}
for _r in ("R", "N"):
    for _m in ("haupt", "best"):
        TEILE["ring_%s_%s" % (_r, _m)] = (ring(_r, _m), "lage_ring_%s_%s.json" % (_r, _m))

if __name__ == "__main__":
    V.cli(TEILE, __doc__)
