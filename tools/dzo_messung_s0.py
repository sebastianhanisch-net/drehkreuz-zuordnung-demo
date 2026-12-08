"""Messläufe von S0 (Erwartungen und Schwellen: BAU_HYPOTHESEN.md, unverändert seit dem Eintrag in BAUSTAND.md).
Aufruf (aus dem Demo-Ordner): <test-venv>\\python.exe -X utf8 -B tools\\dzo_messung_s0.py <abschnitt> [bestaetigung]
Abschnitte: zaehlgrenze (M1, Z1 bis Z4, S), regeln (M4 mit V1 bis V3, N3a bis N3d, N4a), gemischt (M2 mit R1 bis R4, N2a, N2b), lage (L1, L3, beide Ströme), kette (X3).
Ausgabe: tools/out_s0_<abschnitt>[_bestaetigung].txt. Rohwerte und Urteile je Hypothese nach den Schwellen der Datei BAU_HYPOTHESEN.md."""

import hashlib
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path.insert(0, WURZEL)

import dzo_evaluation as ev  # noqa: E402
import dzo_messung as ms  # noqa: E402
from dzo_zuordnung import UNENDLICH, lagen  # noqa: E402

EV = ev


def pruefe_hypothesen_hash():
    ist = hashlib.sha256(open(os.path.join(WURZEL, "BAU_HYPOTHESEN.md"), "rb").read()).hexdigest()
    soll = re.search(r"`BAU_HYPOTHESEN\.md` \| `([0-9a-f]{64})`", open(os.path.join(WURZEL, "BAUSTAND.md"), encoding="utf-8").read()).group(1)
    if ist != soll:
        raise SystemExit("BAU_HYPOTHESEN.md wurde nach dem Eintrag in BAUSTAND.md geändert (%s gegen %s)" % (ist, soll))
    return ist


def urteil(ok):
    return "erfüllt" if ok else "verfehlt"


def schreibe(name, zeilen):
    text = "\n".join(zeilen) + "\n"
    with open(os.path.join(HIER, "out_s0_%s.txt" % name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(text)


def med(x):
    return ev.median(x)


def zaehlgrenze(seeds, name):
    ra = ev.raster_a()
    t0 = time.time()
    zs = (3, 4, 6, UNENDLICH)
    erg = [ms.m1_zaehlgrenze(c, seeds) for c in ra]
    s_arr = [c["s"] for c in ra]
    X = [{z: sum(e["X"][z]) / len(e["X"][z]) for z in zs} for e in erg]
    gap = [{z: ev.abstand(x[UNENDLICH], x[z]) for z in zs} for x in X]
    hoch6 = [i for i, s in enumerate(s_arr) if s >= 0.6 - 1e-9]
    hoch4 = [i for i, s in enumerate(s_arr) if s >= 0.4 - 1e-9]
    z1 = med([gap[i][3] for i in hoch6])
    z2 = med([gap[i][4] for i in hoch6])
    z2b = sum(gap[i][4] <= 0.03 for i in hoch6)
    z3 = sum(X[i][3] <= 1.01 * X[i][4] and X[i][4] <= 1.01 * X[i][6] and X[i][6] <= 1.01 * X[i][UNENDLICH] for i in hoch4)
    u4 = sum(erg[i]["assign"][4] != erg[i]["assign"][3] for i in range(24))
    uinf = sum(erg[i]["assign"][UNENDLICH] != erg[i]["assign"][3] for i in range(24))
    nullen = [i for i in range(24) if s_arr[i] == 0.0]
    null_gleich = sum(all(erg[i]["assign"][z] == erg[i]["assign"][3] for z in zs) and X[i][3] == X[i][4] == X[i][6] == X[i][UNENDLICH] for i in nullen)
    je_s = {s: med([gap[i][3] for i in range(24) if s_arr[i] == s]) for s in ev.S_WERTE}
    hab = sum(e["hash_abweichungen"] for e in erg)
    z = ["M1 Zählgrenze (Bau): Zufalls-Seeds %d bis %d (%d), Raster A (24 Einstellungen), ρ_nom 1,2" % (seeds[0], seeds[-1], len(seeds)), ""]
    z.append("Z1: Median Verlust z=3 gegen z=∞ (s >= 0,6, 12 Einstellungen): %.1f %% (Schwelle >= 5 %%): %s" % (100 * z1, urteil(z1 >= 0.05)))
    z.append("    je s: " + " / ".join("%.1f" % (100 * je_s[s]) for s in ev.S_WERTE) + " %  (s = 0 / 0,2 / 0,4 / 0,6 / 0,8 / 1,0); Erwartung 0 / 0 / 4,5 / 20,3 / 9,5 / 5,2 %")
    z.append("Z2: Median Verlust z=4 (s >= 0,6): %.1f %% (Schwelle <= 2 %%); <= 3 %% in %d von 12 (Schwelle >= 9): %s" % (100 * z2, z2b, urteil(z2 <= 0.02 and z2b >= 9)))
    z.append("Z3: Monotonie (Toleranz 1 %%) in %d von 16 Einstellungen mit s >= 0,4 (Schwelle >= 12): %s" % (z3, urteil(z3 >= 12)))
    z.append("Z4: z=4 verschieden von z=3 in %d von 24 (Schwelle >= 16), z=∞ verschieden in %d von 24; s = 0: alle gleich und Durchsatz bitgleich in %d von 4: %s" % (
        u4, uinf, null_gleich, urteil(u4 >= 16 and null_gleich == 4)))
    z.append("S: Stromtrennung: %d Abweichungen in %d Konfigurationen (Schwelle 0): %s" % (hab, 24 * len(seeds), urteil(hab == 0)))
    z.append("")
    z.append("Je Einstellung: s q Art r | X z=3 z=4 z=6 z=∞ | Verlust z=3")
    for i, c in enumerate(ra):
        z.append("  %2d s=%.1f q=%d %-3s r=%d | %.4f %.4f %.4f %.4f | %5.1f %%" % (i, c["s"], c["q"], c["art"], c["r"], X[i][3], X[i][4], X[i][6], X[i][UNENDLICH], 100 * gap[i][3]))
    z.append("")
    z.append("Läufe: %d; Rechenzeit %.0f s" % (24 * len(seeds) * 4, time.time() - t0))
    schreibe(name, z)


def regeln(seeds, name):
    ra = ev.raster_a()
    t0 = time.time()
    R = ("G", "K", "Z", "P", "L")
    erg = [ms.m4_regeln(c, seeds, R) for c in ra]
    s_arr = [c["s"] for c in ra]
    mx = [{r: sum(e["X"][r]) / len(seeds) for r in R} for e in erg]
    mv = [{r: sum(e["X_vor"][r]) / len(seeds) for r in R} for e in erg]
    ratio = [{r: mx[i][r] / mv[i][r] for r in R} for i in range(24)]
    hoch6 = [i for i, s in enumerate(s_arr) if s >= 0.6 - 1e-9]
    hoch4 = [i for i, s in enumerate(s_arr) if s >= 0.4 - 1e-9]
    tief = [i for i, s in enumerate(s_arr) if s <= 0.2 + 1e-9]
    v1 = [ratio[i][r] for i in hoch6 for r in R]
    v1n = sum(ev.BAND_VORHERSAGE[0] <= x <= ev.BAND_VORHERSAGE[1] for x in v1)
    sp = [ev.spearman([mv[i][r] for r in R], [mx[i][r] for r in R]) for i in hoch4]
    v2 = sum(x >= 0.8 for x in sp if x == x)
    v3 = [ratio[i][r] for i in tief for r in R]
    v3n = sum(x < 0.85 for x in v3)
    z = ["M4 Regeln und Lastmaß (Bau): Zufalls-Seeds %d bis %d (%d), Raster A, ρ_nom 1,2" % (seeds[0], seeds[-1], len(seeds)), ""]
    z.append("V1: X / X_vor in [0,85; 1,05] in %d von %d Paaren (s >= 0,6) = %.0f %% (Schwelle >= 80 %%); Spanne %.2f bis %.2f, Median %.2f: %s" % (
        v1n, len(v1), 100 * v1n / len(v1), min(v1), max(v1), med(v1), urteil(v1n / len(v1) >= 0.8)))
    z.append("V2: Rangkorrelation >= 0,8 in %d von %d Einstellungen mit s >= 0,4 (Schwelle >= 12 von 16; ohne Wert: %d): %s" % (v2, len(sp), sum(1 for x in sp if x != x), urteil(v2 >= 12)))
    z.append("V3: X / X_vor < 0,85 in %d von %d Paaren (s <= 0,2) = %.0f %% (Schwelle >= 50 %%); Spanne %.2f bis %.2f, Median %.2f: %s" % (
        v3n, len(v3), 100 * v3n / len(v3), min(v3), max(v3), med(v3), urteil(v3n / len(v3) >= 0.5)))
    z.append("Median X / X_vor je s und Regel (G K Z P L):")
    for s in ev.S_WERTE:
        z.append("  s=%.1f : " % s + "  ".join("%.2f" % med([ratio[i][r] for i in range(24) if s_arr[i] == s]) for r in R))
    kg = [ev.abstand(mx[i]["G"], mx[i]["K"]) for i in hoch6]
    kl = [ev.abstand(mx[i]["L"], mx[i]["K"]) for i in hoch6]
    gl = [ev.abstand(mx[i]["L"], mx[i]["G"]) for i in hoch6]
    zg = [ev.abstand(mx[i]["G"], mx[i]["Z"]) for i in hoch6]
    zl = [ev.abstand(mx[i]["L"], mx[i]["Z"]) for i in hoch6]
    z.append("")
    z.append("N3a: K unter G Median %.1f %% (Schwelle 38 bis 48 %%), K unter L %.1f %% (mindestens 3 Pp mehr): %s" % (
        100 * med(kg), 100 * med(kl), urteil(0.38 <= med(kg) <= 0.48 and med(kl) - med(kg) >= 0.03)))
    n3b = sum(a > b for a, b in zip(kl, kg))
    z.append("N3b: K unter L > K unter G in %d von 12 (Schwelle >= 11): %s" % (n3b, urteil(n3b >= 11)))
    z.append("N3c: G unter L (Kosten der Zählgrenze) Median %.1f %% (Schwelle 5 bis 15 %%): %s" % (100 * med(gl), urteil(0.05 <= med(gl) <= 0.15)))
    z.append("N3d: Z unter G Median %.1f %% (Schwelle 10 bis 25 %%) und Z unter L %.1f %% (18 bis 32 %%): %s" % (
        100 * med(zg), 100 * med(zl), urteil(0.10 <= med(zg) <= 0.25 and 0.18 <= med(zl) <= 0.32)))
    z.append("    je s (K unter G | K unter L | G unter L | Z unter G | Z unter L), Median von 4 Einstellungen:")
    for s in (0.6, 0.8, 1.0):
        ii = [j for j, i in enumerate(hoch6) if s_arr[i] == s]
        z.append("      s=%.1f : %.1f | %.1f | %.1f | %.1f | %.1f" % (s, *[100 * med([lst[j] for j in ii]) for lst in (kg, kl, gl, zg, zl)]))
    # N4a: Vorhersage Z unter G = 1 - m_G * Mittel(1 / m_Z) gegen die Messung, je s
    from dzo_evaluation import mittel_se  # noqa: F401
    from dzo_zufall import gewichte
    from dzo_zuordnung import anteile, zuordnung

    abst = []
    for s in (0.6, 0.8, 1.0):
        gem, vor = [], []
        for i in hoch6:
            if s_arr[i] != s:
                continue
            w = gewichte(s)
            mg = max(anteile(zuordnung("G", w, 0, 12), w, 12))
            mz = [max(anteile(zuordnung("Z", w, sd, 12), w, 12)) for sd in seeds]
            vor.append(1 - mg * sum(1 / m for m in mz) / len(mz))
            gem.append(ev.abstand(mx[i]["G"], mx[i]["Z"]))
        abst.append(abs(med(gem) - med(vor)))
        z.append("N4a: s=%.1f gemessen %.1f %% vorhergesagt %.1f %% (Abstand %.1f Pp)" % (s, 100 * med(gem), 100 * med(vor), 100 * abst[-1]))
    z.append("N4a: größter Abstand %.1f Pp (Schwelle <= 3 Pp, 3 Vergleiche in dieser Menge): %s" % (100 * max(abst), urteil(max(abst) <= 0.03)))
    z.append("")
    z.append("Läufe: %d; Rechenzeit %.0f s" % (24 * len(seeds) * 5, time.time() - t0))
    schreibe(name, z)


def gemischt(seeds, name):
    gb = ev.raster_b()
    t0 = time.time()
    zellen = []
    for bi, b in enumerate(gb):
        for an in ("A", "B"):
            z = dict(b, anordnung=an, basis=bi)
            e = ms.m2_gemischt(z, seeds)
            z["X"] = {r: sum(v) / len(v) for r, v in e["X"].items()}
            z["umax"], z["ustern"] = e["umax"], e["u_stern"]
            zellen.append(z)
    X = {r: [c["X"][r] for c in zellen] for r in ("G", "L", "Lr", "Kl", "Lz")}
    s_arr = [c["s"] for c in zellen]
    h4 = [i for i, s in enumerate(s_arr) if s >= 0.4 - 1e-9]
    r1 = med([ev.abstand(X["Lr"][i], X["L"][i]) for i in h4])
    abs_g = [ev.abstand(X["Lr"][i], X["G"][i]) for i in range(24)]
    r2b = sum(X["Lr"][i] >= 0.99 * X["G"][i] for i in range(24))
    paare = [(i, j) for i, a in enumerate(zellen) for j, b in enumerate(zellen) if a["anordnung"] == "A" and b["anordnung"] == "B" and a["basis"] == b["basis"] and a["s"] >= 0.6 - 1e-9]
    r3 = sum(X["L"][j] <= 0.97 * X["L"][i] for i, j in paare)
    r4 = sum(abs(X["Lr"][i] - X["Lr"][j]) <= 0.03 * X["Lr"][i] for i, j in paare)
    lz_a = med([ev.abstand(X["Lr"][i], X["Lz"][i]) for i in h4 if zellen[i]["anordnung"] == "A"])
    lz_b = med([ev.abstand(X["Lr"][i], X["Lz"][i]) for i in h4 if zellen[i]["anordnung"] == "B"])
    l_a = med([ev.abstand(X["Lr"][i], X["L"][i]) for i in h4 if zellen[i]["anordnung"] == "A"])
    l_b = med([ev.abstand(X["Lr"][i], X["L"][i]) for i in h4 if zellen[i]["anordnung"] == "B"])
    lz_all = med([ev.abstand(X["Lr"][i], X["Lz"][i]) for i in h4])
    n2b = sum(abs(ev.abstand(X["Lr"][i], X["Lz"][i]) - ev.abstand(X["Lr"][j], X["Lz"][j])) <= 0.10 for i, j in paare)
    auf_schranke = sum(zellen[i]["umax"]["Lr"] <= zellen[i]["ustern"] * (1 + 1e-9) for i in range(24))
    z = ["M2 gemischte Räumzeiten (Bau): Zufalls-Seeds %d bis %d (%d), Raster B (12 Grund-Einstellungen × 2 Anordnungen), ρ_nom 1,2" % (seeds[0], seeds[-1], len(seeds)), ""]
    z.append("R1: Median L unter Lr (16 Zellen s >= 0,4): %.1f %% (Schwelle >= 3 %%): %s;  A %.1f %%, B %.1f %%, alle 16: Lz %.1f %%" % (100 * r1, urteil(r1 >= 0.03), 100 * l_a, 100 * l_b, 100 * lz_all))
    z.append("R2: Median G unter Lr (24 Zellen): %.1f %% (Schwelle >= 10 %%); Lr >= 99 %% von G in %d von 24 (Schwelle >= 22): %s" % (100 * med(abs_g), r2b, urteil(med(abs_g) >= 0.10 and r2b >= 22)))
    z.append("R3: X_L(B) <= 0,97 X_L(A) in %d von %d Grund-Einstellungen (s >= 0,6; Schwelle >= 4): %s" % (r3, len(paare), urteil(r3 >= 4)))
    z.append("R4: |X_Lr(A) - X_Lr(B)| <= 3 %% in %d von %d (Schwelle >= 5): %s" % (r4, len(paare), urteil(r4 >= 5)))
    z.append("N2a: Median Lz unter Lr %.1f %% liegt zwischen L(A) %.1f %% und L(B) %.1f %%: %s" % (100 * lz_all, 100 * l_a, 100 * l_b, urteil(l_a <= lz_all <= l_b)))
    z.append("N2b: |Lz(A) - Lz(B)| <= 10 %% in %d von %d (Schwelle >= 4); L(B) <= 0,97 L(A) in %d (Schwelle >= 4): %s" % (n2b, len(paare), r3, urteil(n2b >= 4 and r3 >= 4)))
    z.append("A7 (Zusatz): Lr auf der unteren Schranke u* in %d von 24 Zellen" % auf_schranke)
    z.append("")
    z.append("Zelle: Basis Anordnung s paar q art | X G L Lr Kl Lz")
    for i, c in enumerate(zellen):
        z.append("  %2d: %2d %s s=%.1f %s q=%d %-3s | %.4f %.4f %.4f %.4f %.4f" % (i, c["basis"], c["anordnung"], c["s"], c["paar"], c["q"], c["art"], *[c["X"][r] for r in ("G", "L", "Lr", "Kl", "Lz")]))
    z.append("")
    z.append("Läufe: %d; Rechenzeit %.0f s" % (24 * len(seeds) * 5, time.time() - t0))
    schreibe(name, z)


def lage(seeds, name):
    ra = ev.raster_a()
    t0 = time.time()
    z = ["L1/L3 Lage der Last (Bau): Zufalls-Seeds %d bis %d (%d), Raster A, 9 Lagen, ρ_nom 1,2" % (seeds[0], seeds[-1], len(seeds)), ""]
    for lastrang in (True, False):
        dev, spn = [], []
        for nr, c in enumerate(ra):
            e = ms.m3_lage(c, lagen(12, nr), seeds, lastrang=lastrang)
            mw = [sum(x) / len(x) for x in e["X"]]
            dev.append(max(abs(m - mw[0]) for m in mw) / mw[0])
            spn.append(ev.spanne(mw))
        hoch = [i for i, c in enumerate(ra) if c["s"] >= 0.6 - 1e-9]
        nul = [i for i, c in enumerate(ra) if c["s"] == 0.0]
        l1 = sum(dev[i] <= 0.02 for i in hoch)
        l3 = sum(spn[i] <= 0.02 for i in nul)
        z.append("Strom am %s:" % ("Lastrang" if lastrang else "Rutschennummer"))
        z.append("  L1: größte Abweichung des Durchsatzes über 9 Lagen <= 2 %% in %d von 12 (s >= 0,6; Schwelle >= 10); größte %.2f %%, Median %.2f %%: %s" % (
            l1, 100 * max(dev[i] for i in hoch), 100 * med([dev[i] for i in hoch]), urteil(l1 >= 10)))
        z.append("  L3: s = 0: Spanne <= 2 %% in %d von 4 (Schwelle 4); größte %.2f %%: %s" % (l3, 100 * max(spn[i] for i in nul), urteil(l3 == 4)))
    z.append("")
    z.append("Läufe: %d; Rechenzeit %.0f s" % (2 * 24 * 9 * len(seeds), time.time() - t0))
    schreibe(name, z)


def kette(seeds, name):
    t0 = time.time()
    z = ["X3 Kette gegen Simulation (Bau): je Fall 400 paarweise verschiedene Zufalls-Seeds, 60 000 Ticks (Einschwingzeit 2 000), Band |relativer Abstand| <= 0,3 %", ""]
    for fall, (q, p0, s0) in enumerate(((1, 0.5, 13000), (2, 0.7, 13400)), 1):
        e = ms.kette_gegen_simulation(q, p0, 3, range(s0, s0 + 400))
        z.append("Fall %d (q = %d, Anteile %.1f / %.1f, Räumzeit geometrisch Mittel 3, L = 6, Rutschen 2 und 5): exakt %.6f, Simulation %.6f (Standardfehler %.6f), Abstand %.3f %%, z = %.2f: %s" % (
            fall, q, p0, 1 - p0, e["exakt"], e["sim"], e["se"], 100 * e["abstand_rel"], e["z"], urteil(abs(e["abstand_rel"]) <= 0.003)))
    z.append("")
    z.append("Läufe: 800; Rechenzeit %.0f s" % (time.time() - t0))
    schreibe(name, z)


if __name__ == "__main__":
    h = pruefe_hypothesen_hash()
    abschnitt = sys.argv[1]
    best = len(sys.argv) > 2 and sys.argv[2] == "bestaetigung"
    seeds = ms.SEEDS_BESTAETIGUNG if best else ms.SEEDS_HAUPT
    name = abschnitt + ("_bestaetigung" if best else "")
    print("BAU_HYPOTHESEN.md SHA-256 geprüft:", h, flush=True)
    {"zaehlgrenze": zaehlgrenze, "regeln": regeln, "gemischt": gemischt, "lage": lage, "kette": kette}[abschnitt](seeds, name)
