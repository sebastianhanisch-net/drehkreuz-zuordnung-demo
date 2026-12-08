"""Urteile über die vorgerechneten Dateien in data/ nach den Schwellen von BAU_HYPOTHESEN.md (unverändert, SHA-256 in BAUSTAND.md; wird geprüft).
Liest nur data/*.json, rechnet nichts neu am Modell. Schreibt data/urteile.json (Zahlen und Urteil je Hypothese, Hauptlauf und Bestätigung) und tools/out_s2_urteile.txt
(lesbar). `--check`: Neu-Auswerten gegen die gespeicherte data/urteile.json (bitgleich).
Ein Urteil heißt „erfüllt“ oder „verfehlt“ gegen die Schwelle der Hypothese; ob eine Zahl gegen die Vormessung „bestätigt, verschoben oder widerlegt“ ist, steht in BAUSTAND.md."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzo_vorrechnen_lib as V  # noqa: E402

import dzo_evaluation as ev  # noqa: E402

HIER = V.HIER
MENGEN = ("haupt", "best")
S_ARR_HOCH = 0.6 - 1e-9


def med(x):
    return ev.median(x)


def mittel(x):
    return sum(x) / len(x)


def u(ok, **zahlen):
    return {"urteil": "erfüllt" if ok else "verfehlt", "zahlen": zahlen}


def lade(name):
    return V.lade(name)


# ---------------------------------------------------------------- Zählgrenze (Z1 bis Z4, S)
def z_hyp(menge):
    d = lade("raster_zaehlgrenze_%s.json" % menge)["einstellungen"]
    n = len(d)
    X = [{z: mittel(e["X"][z]) for z in e["X"]} for e in d]
    gap = [{z: ev.abstand(x["inf"], x[z]) for z in x} for x in X]
    hoch6 = [i for i, e in enumerate(d) if e["s"] >= S_ARR_HOCH]
    hoch4 = [i for i, e in enumerate(d) if e["s"] >= 0.4 - 1e-9]
    je_s = {"%.1f" % s: med([gap[i]["3"] for i in range(n) if d[i]["s"] == s]) for s in ev.S_WERTE}
    z1m = med([gap[i]["3"] for i in hoch6])
    reihenfolge = je_s["0.6"] > je_s["0.8"] > je_s["1.0"]
    z2m = med([gap[i]["4"] for i in hoch6])
    z2b = sum(gap[i]["4"] <= 0.03 for i in hoch6)
    z3 = sum(X[i]["3"] <= 1.01 * X[i]["4"] and X[i]["4"] <= 1.01 * X[i]["6"] and X[i]["6"] <= 1.01 * X[i]["inf"] for i in hoch4)
    u4 = sum(d[i]["zuordnung"]["4"] != d[i]["zuordnung"]["3"] for i in range(n))
    uinf = sum(d[i]["zuordnung"]["inf"] != d[i]["zuordnung"]["3"] for i in range(n))
    nullen = [i for i in range(n) if d[i]["s"] == 0.0]
    null_gleich = sum(all(d[i]["zuordnung"][z] == d[i]["zuordnung"]["3"] for z in d[i]["zuordnung"]) and X[i]["3"] == X[i]["4"] == X[i]["6"] == X[i]["inf"] for i in nullen)
    hab = sum(e["hash_abweichungen"] for e in d)
    seeds = lade("raster_zaehlgrenze_%s.json" % menge)["kopf"]["seeds"]
    return {
        "Z1": u(z1m >= 0.05 and reihenfolge, median_verlust_z3_pct=100 * z1m, je_s_pct={k: 100 * v for k, v in je_s.items()}, reihenfolge_06_08_10_fallend=reihenfolge, einstellungen=len(hoch6)),
        "Z2": u(z2m <= 0.02 and z2b >= 9, median_verlust_z4_pct=100 * z2m, hoechstens_3pct=z2b, von=len(hoch6)),
        "Z3": u(z3 >= 12, monoton=z3, von=len(hoch4)),
        "Z4": u(u4 >= 16 and null_gleich == len(nullen), z4_verschieden_von_z3=u4, von=n, zinf_verschieden_von_z3=uinf, s0_alle_gleich_bitgleich=null_gleich, s0_von=len(nullen)),
        "S": u(hab == 0, abweichungen=hab, konfigurationen=n * seeds[2]),
    }


# ---------------------------------------------------------------- Regeln (V1 bis V3, N3a bis N3d, N4a)
def regeln_hyp(menge):
    dat = lade("raster_regeln_%s.json" % menge)
    d = dat["einstellungen"]
    n = len(d)
    R = dat["kopf"]["regeln"]
    nseeds = dat["kopf"]["seeds"][2]
    mx = [{r: mittel(e["X"][r]) for r in R} for e in d]
    mv = [{r: mittel(e["X_vor"][r]) for r in R} for e in d]
    ratio = [{r: mx[i][r] / mv[i][r] for r in R} for i in range(n)]
    s_arr = [e["s"] for e in d]
    hoch6 = [i for i in range(n) if s_arr[i] >= S_ARR_HOCH]
    hoch4 = [i for i in range(n) if s_arr[i] >= 0.4 - 1e-9]
    tief = [i for i in range(n) if s_arr[i] <= 0.2 + 1e-9]
    v1 = [ratio[i][r] for i in hoch6 for r in R]
    v1n = sum(ev.BAND_VORHERSAGE[0] <= x <= ev.BAND_VORHERSAGE[1] for x in v1)
    sp = [ev.spearman([mv[i][r] for r in R], [mx[i][r] for r in R]) for i in hoch4]
    v2 = sum(x >= 0.8 for x in sp if x == x)
    v3 = [ratio[i][r] for i in tief for r in R]
    v3n = sum(x < 0.85 for x in v3)
    je_s_ratio = {"%.1f" % s: [med([ratio[i][r] for i in range(n) if s_arr[i] == s]) for r in R] for s in ev.S_WERTE}
    kg = [ev.abstand(mx[i]["G"], mx[i]["K"]) for i in hoch6]
    kl = [ev.abstand(mx[i]["L"], mx[i]["K"]) for i in hoch6]
    gl = [ev.abstand(mx[i]["L"], mx[i]["G"]) for i in hoch6]
    zg = [ev.abstand(mx[i]["G"], mx[i]["Z"]) for i in hoch6]
    zl = [ev.abstand(mx[i]["L"], mx[i]["Z"]) for i in hoch6]
    n3b = sum(a > b for a, b in zip(kl, kg))
    je_s_abst = {}
    for s in (0.6, 0.8, 1.0):
        ii = [j for j, i in enumerate(hoch6) if s_arr[i] == s]
        je_s_abst["%.1f" % s] = [100 * med([lst[j] for j in ii]) for lst in (kg, kl, gl, zg, zl)]
    # N4a: Vorhersage Z unter G = 1 - m_G * Mittel(1 / m_Z) gegen die Messung (Median über die 4 Einstellungen je s)
    abst, zeilen = [], {}
    for s in (0.6, 0.8, 1.0):
        zl_s = dat["kopf"]["z_lastmass"]["%.1f" % s]
        vor = 1 - zl_s["m_G"] * mittel([1 / m for m in zl_s["m_Z"]])
        gem = med([ev.abstand(mx[i]["G"], mx[i]["Z"]) for i in hoch6 if s_arr[i] == s])
        abst.append(abs(gem - vor))
        zeilen["%.1f" % s] = {"gemessen_pct": 100 * gem, "vorhergesagt_pct": 100 * vor, "abstand_pp": 100 * abs(gem - vor)}
    return {
        "V1": u(v1n / len(v1) >= 0.8, im_band=v1n, von=len(v1), anteil_pct=100 * v1n / len(v1), minimum=min(v1), maximum=max(v1), median=med(v1)),
        "V2": u(v2 >= 12, rang_ge_08=v2, von=len(sp), ohne_wert=sum(1 for x in sp if x != x)),
        "V3": u(v3n / len(v3) >= 0.5, unter_085=v3n, von=len(v3), anteil_pct=100 * v3n / len(v3), minimum=min(v3), maximum=max(v3), median=med(v3)),
        "X_durch_Xvor_je_s_G_K_Z_P_L": {"zahlen": je_s_ratio},
        "N3a": u(0.38 <= med(kg) <= 0.48 and med(kl) - med(kg) >= 0.03, k_unter_g_pct=100 * med(kg), k_unter_l_pct=100 * med(kl)),
        "N3b": u(n3b >= 11, k_unter_l_groesser=n3b, von=len(hoch6)),
        "N3c": u(0.05 <= med(gl) <= 0.15, g_unter_l_pct=100 * med(gl)),
        "N3d": u(0.10 <= med(zg) <= 0.25 and 0.18 <= med(zl) <= 0.32, z_unter_g_pct=100 * med(zg), z_unter_l_pct=100 * med(zl),
                 bereich_g_pct=[10, 25], bereich_l_pct=[18, 32], je_s_k_g_k_l_g_l_z_g_z_l_pct=je_s_abst),
        "N4a": u(max(abst) <= 0.03, groesster_abstand_pp=100 * max(abst), je_s=zeilen, seeds=nseeds),
    }


# ---------------------------------------------------------------- Gemischte Räumzeiten (R1 bis R4, N2a, N2b)
def gemischt_hyp(menge):
    dat = lade("raster_gemischt_%s.json" % menge)
    zel = dat["zellen"]
    X = {r: [mittel(c["X"][r]) for c in zel] for r in ("G", "L", "Lr", "Kl", "Lz")}
    h4 = [i for i, c in enumerate(zel) if c["s"] >= 0.4 - 1e-9]
    r1 = med([ev.abstand(X["Lr"][i], X["L"][i]) for i in h4])
    abs_g = [ev.abstand(X["Lr"][i], X["G"][i]) for i in range(len(zel))]
    r2b = sum(X["Lr"][i] >= 0.99 * X["G"][i] for i in range(len(zel)))
    paare = [(i, j) for i, a in enumerate(zel) for j, b in enumerate(zel) if a["anordnung"] == "A" and b["anordnung"] == "B" and a["basis"] == b["basis"] and a["s"] >= S_ARR_HOCH]
    r3 = sum(X["L"][j] <= 0.97 * X["L"][i] for i, j in paare)
    r4 = sum(abs(X["Lr"][i] - X["Lr"][j]) <= 0.03 * X["Lr"][i] for i, j in paare)
    fall = [100 * (1 - X["L"][j] / X["L"][i]) for i, j in paare]
    lz_a = med([ev.abstand(X["Lr"][i], X["Lz"][i]) for i in h4 if zel[i]["anordnung"] == "A"])
    lz_b = med([ev.abstand(X["Lr"][i], X["Lz"][i]) for i in h4 if zel[i]["anordnung"] == "B"])
    l_a = med([ev.abstand(X["Lr"][i], X["L"][i]) for i in h4 if zel[i]["anordnung"] == "A"])
    l_b = med([ev.abstand(X["Lr"][i], X["L"][i]) for i in h4 if zel[i]["anordnung"] == "B"])
    lz_all = med([ev.abstand(X["Lr"][i], X["Lz"][i]) for i in h4])
    n2b = sum(abs(ev.abstand(X["Lr"][i], X["Lz"][i]) - ev.abstand(X["Lr"][j], X["Lz"][j])) <= 0.10 for i, j in paare)
    auf = sum(zel[i]["umax"]["Lr"] <= zel[i]["u_stern"] * (1 + 1e-9) for i in range(len(zel)))
    return {
        "R1": u(r1 >= 0.03, l_unter_lr_pct=100 * r1, anordnung_a_pct=100 * l_a, anordnung_b_pct=100 * l_b, lz_pct=100 * lz_all, zellen=len(h4)),
        "R2": u(med(abs_g) >= 0.10 and r2b >= 22, g_unter_lr_pct=100 * med(abs_g), lr_ge_99pct_von_g=r2b, von=len(zel)),
        "R3": u(r3 >= 4, l_b_le_097_l_a=r3, von=len(paare), abfall_min_max_pct=[min(fall), max(fall)]),
        "R4": u(r4 >= 5, lr_a_b_innerhalb_3pct=r4, von=len(paare)),
        "N2a": u(l_a <= lz_all <= l_b, lz_pct=100 * lz_all, l_a_pct=100 * l_a, l_b_pct=100 * l_b, lz_a_pct=100 * lz_a, lz_b_pct=100 * lz_b),
        "N2b": u(n2b >= 4 and r3 >= 4, lz_a_b_innerhalb_10pp=n2b, l_b_le_097_l_a=r3, von=len(paare)),
        "A7_lr_auf_unterer_schranke": {"zahlen": {"zellen": auf, "von": len(zel)}},
    }


# ---------------------------------------------------------------- Lage (L1, L3) aus der Nachprobe
def lage_hyp():
    out = {}
    for variante, datei in (("lastrang", "lage_nachprobe_lastrang.json"), ("nummer", "lage_nachprobe_nummer.json")):
        dat = lade(datei)
        ein = dat["einstellungen"]
        teilmengen = {"alle32": slice(0, 32), "haupt8": slice(0, 8), "best8": slice(10, 18)}
        for tm, sl in teilmengen.items():
            dev, spn = {}, {}
            for e in ein:
                mw = [mittel(x[sl]) for x in e["X"]]
                dev[e["nr"]] = max(abs(m - mw[0]) for m in mw) / mw[0]
                spn[e["nr"]] = ev.spanne(mw)
            hoch = [e["nr"] for e in ein if e["s"] >= S_ARR_HOCH]
            nul = [e["nr"] for e in ein if e["s"] == 0.0]
            geo = [e["nr"] for e in ein if e["s"] >= S_ARR_HOCH and e["art"] == "geo"]
            det = [e["nr"] for e in ein if e["s"] >= S_ARR_HOCH and e["art"] == "det"]
            l1 = sum(dev[i] <= 0.02 for i in hoch)
            l3 = sum(spn[i] <= 0.02 for i in nul)
            r = {
                "L1": u(l1 >= 10, abweichung_le_2pct=l1, von=len(hoch), groesste_pct=100 * max(dev[i] for i in hoch), median_pct=100 * med([dev[i] for i in hoch]),
                        median_geo_pct=100 * med([dev[i] for i in geo]), groesste_det_pct=100 * max(dev[i] for i in det)),
                "L3": u(l3 == len(nul), spanne_le_2pct=l3, von=len(nul), groesste_pct=100 * max(spn[i] for i in nul)),
            }
            out["%s_%s" % (variante, tm)] = r
    return out


# ---------------------------------------------------------------- Ringfahrzeit (N1a bis N1g)
def ring_ausw(regime, menge):
    dat = lade("lage_ring_%s_%s.json" % (regime, menge))
    ein = dat["einstellungen"]
    rows = []
    for e in ein:
        mw = [mittel(x) for x in e["ring"]]
        sp = ev.spanne(mw)
        nach = any(ev.nachweisbar([a - b for a, b in zip(e["ring"][j], e["ring"][0])]) for j in range(1, 9))
        a0 = mittel([mittel(x) for x in e["anteil_stelle0"]])
        rho = ev.spearman(e["fahrstrecke"], mw) if max(e["fahrstrecke"]) - min(e["fahrstrecke"]) > 1e-9 else float("nan")
        rows.append({"nr": e["nr"], "s": e["s"], "art": e["art"], "spanne": sp, "nachweisbar": nach, "anteil0": a0, "rho": rho, "ring_id": mw[0]})
    nul = [r for r in rows if r["s"] == 0.0]
    hoch = [r for r in rows if r["s"] >= S_ARR_HOCH]
    res = {"N1a": u(sum(r["nachweisbar"] for r in nul) <= 1, nachweisbar=sum(r["nachweisbar"] for r in nul), von=len(nul))}
    if regime == "R":
        det = [r for r in hoch if r["art"] == "det"]
        geo = [r for r in hoch if r["art"] == "geo"]
        nb, mb = sum(r["nachweisbar"] for r in det), med([r["spanne"] for r in det])
        nc, mc = sum(r["nachweisbar"] for r in geo), med([r["spanne"] for r in geo])
        res["N1b"] = u(nb >= 5 and mb >= 0.03, nachweisbar=nb, von=len(det), median_spanne_pct=100 * mb, hinweis="Schwelle vorab: 5 von 7; Raster A hat hier %d konstante Einstellungen, absolute Zahl 5 beibehalten" % len(det))
        res["N1c"] = u(nc <= 2, nachweisbar=nc, von=len(geo), median_spanne_pct=100 * mc, hinweis="Schwelle vorab: höchstens 2 von 5; Raster A hat hier %d geometrische Einstellungen, absolute Zahl 2 beibehalten" % len(geo))
        res["N1f"] = u(med([r["anteil0"] for r in hoch]) < 0.5, median_anteil_stelle0=med([r["anteil0"] for r in hoch]), einstellungen=len(hoch))
        res["zusatz_spanne_s0_median_pct"] = {"zahlen": {"median_pct": 100 * med([r["spanne"] for r in nul]), "groesste_pct": 100 * max(r["spanne"] for r in nul)}}
    else:
        n_sp = sum(r["spanne"] >= 0.20 for r in hoch)
        n_nw = sum(r["nachweisbar"] for r in hoch)
        res["N1d"] = u(n_sp >= 10 and n_nw >= 11, spanne_ge_20pct=n_sp, nachweisbar=n_nw, von=len(hoch), median_spanne_pct=100 * med([r["spanne"] for r in hoch]),
                       kleinste_pct=100 * min(r["spanne"] for r in hoch), groesste_pct=100 * max(r["spanne"] for r in hoch))
        n1e = sum(r["spanne"] <= 0.05 for r in nul)
        res["N1e"] = u(n1e == len(nul), spanne_le_5pct=n1e, von=len(nul), groesste_pct=100 * max(r["spanne"] for r in nul))
        res["N1f"] = u(med([r["anteil0"] for r in hoch]) >= 0.8, median_anteil_stelle0=med([r["anteil0"] for r in hoch]), einstellungen=len(hoch))
        n1g = sum(r["rho"] >= 0.9 for r in hoch if r["rho"] == r["rho"])
        res["N1g"] = u(n1g >= 10, spearman_ge_09=n1g, von=len(hoch), kleinster=min(r["rho"] for r in hoch if r["rho"] == r["rho"]))
    return res


# ---------------------------------------------------------------- Streuung (N4b), exakt (X1 bis X3), Abschaltprüfung (K1)
def streuung_hyp():
    d = lade("streuung.json")["je_s"]
    breiten = {s: d[s]["breite_q05_q95_pp"] for s in d}
    return {"N4b": u(all(b >= 5.0 for b in breiten.values()), breite_pp=breiten,
                     mittel_50=({s: d[s]["z_unter_g_50_mittel_pct"] for s in d}), einzel_q05_q95_50=({s: d[s]["z_unter_g_50_einzel_q05_q95_pct"] for s in d}))}


def exakt_hyp():
    k = lade("exakt_kette.json")
    x3 = lade("exakt_x3.json")
    m5 = k["m5"]
    x1 = m5["verteilt_1_3_5"]["spannweite_rel"]
    ma, mb = m5["verteilt_1_3_5"]["mittel"], m5["benachbart_2_3_4"]["mittel"]
    h = k["handbeispiel_L6"]
    erw = {"q1_G_0.5_0.5": 0.484395, "q1_K_0.7_0.3": 0.439317, "q2_G_0.5_0.5": 0.561101, "q2_K_0.7_0.3": 0.471729}
    stellen_ok = all(round(h[key]["X"], 6) == v for key, v in erw.items())
    sym = all(abs(h["q%d_K_0.7_0.3" % q]["X"] - h["q%d_K_0.3_0.7" % q]["X"]) < 1e-12 for q in (1, 2))
    l4 = {v["bruch"] for v in k["brueche_L4"].values()}
    l3_sym = k["brueche_L3"]["L3_q1_r2_0.7_0.3"]["bruch"] == k["brueche_L3"]["L3_q1_r2_0.3_0.7"]["bruch"]
    res = {
        "X1": u(x1 <= 1e-6, spannweite_rel=x1, zustaende_max=m5["verteilt_1_3_5"]["zustaende_max"], x_mittel=ma),
        "X1_benachbart_zusatz": {"zahlen": {"spannweite_rel": m5["benachbart_2_3_4"]["spannweite_rel"], "mittel": mb, "unterschied_pct": 100 * abs(ma - mb) / ma}},
        "X2": u(stellen_ok and sym and len(l4) == 1 and l3_sym, werte={key: h[key]["X"] for key in erw}, l4_verschiedene_brueche=len(l4), l4_faelle=len(k["brueche_L4"]), l3_symmetrisch=l3_sym),
    }
    f = x3["faelle"]
    res["X3"] = u(all(abs(f[n]["abstand_rel"]) <= 0.003 for n in f), **{n: {"exakt": f[n]["exakt"], "sim": f[n]["sim"], "abstand_pct": 100 * f[n]["abstand_rel"], "z": f[n]["z"], "n": f[n]["n"]} for n in f})
    return res


def abschalt_hyp():
    z = lade("raster_abschalt.json")["zaehlung"]
    abw = sum(v[1] for v in z.values())
    n = sum(v[0] for v in z.values())
    return {"K1": u(abw == 0, abweichungen=abw, vergleiche=n, je_baustein_art={k: v for k, v in z.items()})}


# ---------------------------------------------------------------- Gesamt
def alle():
    out = {"kopf": V.kopf(None, abschnitt="urteile")}
    for m in MENGEN:
        out["zaehlgrenze_" + m] = z_hyp(m)
        out["regeln_" + m] = regeln_hyp(m)
        out["gemischt_" + m] = gemischt_hyp(m)
        for r in ("R", "N"):
            out["ring_%s_%s" % (r, m)] = ring_ausw(r, m)
    out["lage"] = lage_hyp()
    out["streuung"] = streuung_hyp()
    out["exakt"] = exakt_hyp()
    out["abschalt"] = abschalt_hyp()
    return out


def zeilen_text(d):
    z = ["Urteile nach BAU_HYPOTHESEN.md (Hauptlauf = Zufalls-Seeds 12200 bis 12207, Bestätigung = 12210 bis 12217, Lage 12200 bis 12231, Ringfahrzeit 12200 bis 12223 / 12224 bis 12247)", ""]

    def kuerze(v):
        if isinstance(v, float):
            return "%.4g" % v
        if isinstance(v, dict):
            return "{" + ", ".join("%s=%s" % (k, kuerze(x)) for k, x in v.items()) + "}"
        if isinstance(v, list):
            return "[" + ", ".join(kuerze(x) for x in v) + "]"
        return str(v)

    for abschnitt, inh in d.items():
        if abschnitt == "kopf":
            continue
        z.append("== " + abschnitt)

        def rek(name, o, ein):
            if "urteil" in o:
                z.append("%s%-8s %-8s %s" % (ein, name, o["urteil"], kuerze(o["zahlen"])))
            elif "zahlen" in o:
                z.append("%s%-8s -        %s" % (ein, name, kuerze(o["zahlen"])))
            else:
                z.append("%s%s" % (ein, name))
                for k, v in o.items():
                    rek(k, v, ein + "  ")

        for name, o in inh.items():
            rek(name, o, "  ")
        z.append("")
    return z


if __name__ == "__main__":
    V.hypothesen_hash()
    erg = alle()
    if "--check" in sys.argv:
        ok = V.gleich("urteile.json", erg)
        print("urteile.json:", "bitgleich" if ok else "ABWEICHUNG " + str(V.zeige_abweichung("urteile.json", erg)))
        raise SystemExit(0 if ok else 1)
    V.schreibe("urteile.json", erg)
    text = "\n".join(zeilen_text(erg)) + "\n"
    with open(os.path.join(HIER, "out_s2_urteile.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(text)
