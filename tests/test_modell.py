"""Ring-Simulator: Eigenschaften (Bilanz, Rutschenbelegung, Little), Orakel gegen den Vorgänger ohne Rutschenbegrenzung (Lindley-Rekursion je Rutsche),
zweite Umsetzung auf dem Kern-Takt (bitgleich), Protokollprüfer mit Negativkontrolle je Prüfart, Stromtrennung, Randfälle."""

import copy

import pytest

import dzo_modell as M
import dzo_pruefer as P
import dzo_takt_modell as TM
import dzo_zufall as Z
import dzo_zuordnung as U

W = {s: Z.gewichte(s) for s in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)}


def eingabe(seed=12300, s=0.6, regel="G", q=2, r=24, art="geo", lam=0.3, T=1200, k=4, g=4, perm=None, raeum_nr=None):
    w = W[s]
    a = U.zuordnung(regel, w, seed)
    if perm is not None:
        a = U.lage_zuordnung(a, perm)
    E = M.eingaben(seed, T=T, assign=a, w=w, r=r, art=art, lam=lam, raeum_nr=raeum_nr)
    return E, M.std_par(k=k, g=g, q=q)


def konfigurationen(n):
    """Feste, vielfältige Konfigurationen: s, Regel, q, Art, Last, Stellenzahl, Mindestabstand."""
    out = []
    regeln = ("G", "K", "Z", "L", "P")
    for i in range(n):
        out.append(dict(seed=12300 + i, s=(0.0, 0.4, 0.6, 1.0)[i % 4], regel=regeln[i % 5], q=1 + (i * 7) % 4, art=("geo", "det")[(i // 3) % 2],
                        r=(8, 16, 24)[i % 3], lam=(0.1, 0.3, 0.6, 0.9)[(i // 2) % 4], T=900, k=(1, 2, 4)[i % 3], g=(1, 4)[i % 2]))
    return out


# ---------------------------------------------------------------- Vorgänger (Orakel): Ring ohne Rutschenbegrenzung, Lindley-Rekursion je Rutsche
def v0_lauf(E, par):
    """Eigene Umsetzung ohne Ring-Zeitschritt: Tray-Freigabezeit je Tray, Räumung je Rutsche durch die Lindley-Rekursion (nach `v0_vorgaenger.py` der Vormessung)."""
    L, k, g = par["L"], par["k"], par["g"]
    cpos, spos = par["cpos"], par["spos"]
    arr, pchute, svc = E["arr"], E["chute"], E["svc"]
    N = len(arr)
    frei_bis = [-1] * L
    letzte = [-10 ** 9] * k
    disc = [0] * N
    p = t = 0
    while p < N:
        if arr[p] > t:
            t = arr[p]
        for s in range(k):
            if p >= N or arr[p] > t:
                break
            if t - letzte[s] >= g:
                j = (spos[s] - t) % L
                if frei_bis[j] < t:
                    d = (cpos[pchute[p]] - spos[s]) % L
                    disc[p] = t + d
                    frei_bis[j] = t + d
                    letzte[s] = t
                    p += 1
        t += 1
    loaded = [0] * N
    je = {}
    for i in range(N):
        je.setdefault(pchute[i], []).append(i)
    for c, lst in je.items():
        lst.sort(key=lambda i: disc[i])
        frei = 0
        for n, i in enumerate(lst):
            frei = max(disc[i], frei) + svc[c][n]
            loaded[i] = frei
    return disc, loaded


@pytest.mark.parametrize("i", range(40))
def test_ohne_rutschenbegrenzung_gleich_dem_vorgaenger_lindley(i):
    c = konfigurationen(40)[i]
    c = dict(c, q=10 ** 6)
    E, par = eingabe(**c)
    res = M.lauf(E, par, c["T"], bis_leer=True, kappe=c["T"] + 200000)
    disc, loaded = v0_lauf(E, par)
    assert sum(res["miss"]) == 0
    assert res["disc"] == disc and res["loaded"] == loaded


def test_schneller_simulator_bitgleich_der_zweiten_umsetzung_auf_dem_kern_takt_40_konfigurationen():
    abw = 0
    for c in konfigurationen(40):
        E, par = eingabe(**c)
        a = M.lauf(E, par, c["T"])
        b = TM.lauf_takt(E, par, c["T"])
        abw += any(a[k] != b[k] for k in ("ind", "disc", "loaded", "miss", "stat"))
    assert abw == 0


def test_pruefer_findet_in_150_laeufen_nichts():
    funde = []
    for i, c in enumerate(konfigurationen(150)):
        E, par = eingabe(**c)
        res = M.lauf(E, par, c["T"], bis_leer=bool(i % 2), kappe=c["T"] + 60000)
        funde += P.pruefe(E, par, res)
    assert funde == []


def test_bilanz_little_und_rutschenbelegung_unabhaengig_nachgerechnet():
    for c in konfigurationen(30):
        E, par = eingabe(**c)
        res = M.lauf(E, par, c["T"], bis_leer=True, kappe=c["T"] + 200000)
        n = len(E["arr"])
        assert res["leer"] and all(x >= 0 for x in res["loaded"])                      # jedes Paket wird genau einmal eingegeben, entnommen, verladen
        assert all(res["arr"][i] <= res["ind"][i] < res["disc"][i] < res["loaded"][i] for i in range(n))
        assert sum(res["loaded"][i] - res["arr"][i] for i in range(n)) == res["summe_n"]       # Little, ganze Zahlen
        # Rutschenbelegung <= q: zu jedem Entnahmezeitpunkt sind höchstens q - 1 Pakete derselben Rutsche noch nicht verladen
        for ch in range(par["C"]):
            pk = [i for i in range(n) if res["chute_of"][i] == ch]
            for i in pk:
                belegt = sum(1 for j in pk if res["disc"][j] < res["disc"][i] and res["loaded"][j] > res["disc"][i])
                assert belegt < par["q"]
        assert sum(res["miss"]) >= 0 and all(m >= 0 for m in res["miss"])


# ---------------------------------------------------------------- Negativkontrolle des Prüfers: jede Prüfart findet ihre Verfälschung
def _basis():
    E, par = eingabe(seed=12301, s=0.8, regel="G", q=2, r=16, art="geo", lam=0.55, T=1500)
    res = M.lauf(E, par, 1500, bis_leer=True, kappe=100000)
    assert P.pruefe(E, par, res) == []
    assert sum(res["miss"]) > 0 and res["leer"]
    return E, par, res


def _findet(art, aender):
    """Verfälscht eine Kopie des sauberen Laufs mit `aender` und prüft, ob der Prüfer die Prüfart `art` meldet."""
    E, par, res = _basis()
    aender(E, par, res)
    return art in {f.split(":")[0] for f in P.pruefe(E, par, res, hoechstens=500)}


def _erste(res, bed):
    return next(i for i in range(len(res["ind"])) if bed(i))


def test_pruefer_negativkontrolle_je_pruefart():
    E, par, res = _basis()
    n = len(res["ind"])
    i_geladen = _erste(res, lambda i: res["loaded"][i] >= 0)
    i_entnommen = _erste(res, lambda i: res["disc"][i] >= 0)
    i_aufsteigend = _erste(res, lambda i: res["ind"][i] < res["ind"][i + 1])
    i_lang = _erste(res, lambda i: res["disc"][i] > res["ind"][i] and i + 1 < n)

    def tray_doppelt(e, p, r):
        r["ind"][i_lang + 1], r["stat"][i_lang + 1] = r["ind"][i_lang], r["stat"][i_lang]

    def eingabe_weg(e, p, r):
        for key in ("ind", "disc", "loaded", "stat"):
            r[key][n - 1] = -1
        r["miss"][n - 1] = 0

    def tausche(e, p, r):
        r["ind"][i_aufsteigend], r["ind"][i_aufsteigend + 1] = r["ind"][i_aufsteigend + 1], r["ind"][i_aufsteigend]

    ch = E["chute"][i_geladen]
    erfolg = {
        "reihenfolge": _findet("reihenfolge", lambda e, p, r: r["loaded"].__setitem__(i_geladen, r["disc"][i_geladen])),
        "bilanz": _findet("bilanz", lambda e, p, r: r.__setitem__("queue", r["queue"] + 1)),
        "ort": _findet("ort", lambda e, p, r: r["disc"].__setitem__(i_entnommen, r["disc"][i_entnommen] + 1)),
        "tray": _findet("tray", tray_doppelt),
        "rutsche": _findet("rutsche", lambda e, p, r: p.__setitem__("q", 1)),
        "raeumzeit": _findet("raeumzeit", lambda e, p, r: e["svc"][ch].__setitem__(0, e["svc"][ch][0] + 1)),
        "verpasser": _findet("verpasser", lambda e, p, r: p.__setitem__("q", 3)),
        "eingaben": _findet("eingaben", tausche),
        "arbeit": _findet("arbeit", eingabe_weg),
        "little": _findet("little", lambda e, p, r: r.__setitem__("summe_n", r["summe_n"] + 1)),
    }
    assert set(erfolg) == set(P.PRUEFARTEN)
    assert [a for a, ok in erfolg.items() if not ok] == []


def test_jede_pruefart_ist_in_der_negativkontrolle_vertreten():
    quelltext = open(__file__, encoding="utf-8").read()
    for art in P.PRUEFARTEN:
        assert '"%s": _findet("%s"' % (art, art) in quelltext, art


# ---------------------------------------------------------------- Strom und Lage
def test_stromtrennung_ankuenfte_und_ziele_gleich_ueber_zuordnung_zaehlgrenze_und_lage():
    s = 0.8
    w = W[s]
    hashes = set()
    for sd in (12200, 12201, 12202):
        ref = None
        for regel, z in (("G", 3), ("G", 4), ("G", 6), ("L", None), ("K", None), ("Z", None), ("P", None)):
            a = U.zuordnung(regel, w, sd, 12, z if regel == "G" else None)
            for perm in (list(range(12)), U.lagen(12, 0)[4]):
                E = M.eingaben(sd, T=800, assign=U.lage_zuordnung(a, perm), w=w, r=24, lam=0.5)
                h = (tuple(E["arr"]), tuple(E["zd"]))
                ref = ref or h
                assert h == ref
        hashes.add(ref)
    assert len(hashes) == 3


def test_raeumzeitstrom_am_lastrang_ist_in_allen_lagen_dieselbe_zahlenfolge():
    s, sd = 0.8, 12200
    w = W[s]
    ak = U.zuordnung("K", w)
    lagen = U.lagen(12, 2)
    basis = M.eingaben(sd, T=1500, assign=ak, w=w, r=24, lam=0.5)
    for perm in lagen:
        raeum_nr = [0] * 12
        for rang, platz in enumerate(perm):
            raeum_nr[platz] = rang
        E = M.eingaben(sd, T=1500, assign=U.lage_zuordnung(ak, perm), w=w, r=24, lam=0.5, raeum_nr=raeum_nr)
        for rang in range(12):
            assert E["svc"][perm[rang]] == basis["svc"][rang]
        assert E["arr"] == basis["arr"] and E["zd"] == basis["zd"]
    # an der Rutschennummer (Standard) bekommt dieselbe Last in einer anderen Lage eine andere Folge: das ist die Falle
    E2 = M.eingaben(sd, T=1500, assign=U.lage_zuordnung(ak, lagen[3]), w=w, r=24, lam=0.5)
    assert any(E2["svc"][lagen[3][rang]] != basis["svc"][rang] for rang in range(12))


def test_gleiche_eingaben_gleiche_ergebnisse_und_andere_seeds_andere():
    E, par = eingabe()
    assert M.lauf(E, par, 1200)["loaded"] == M.lauf(E, par, 1200)["loaded"]
    E2, _ = eingabe(seed=12301)
    assert M.lauf(E2, par, 1200)["loaded"] != M.lauf(E, par, 1200)["loaded"]


# ---------------------------------------------------------------- Randfälle
def test_ohne_ankuenfte_ist_alles_leer():
    E, par = eingabe(lam=0.0)
    res = M.lauf(E, par, 1200, bis_leer=True)
    assert res["ind"] == [] and res["fenster"] == 0 and res["leer"] and res["t_ende"] <= 1200
    assert M.kennzahlen_offen(res, 300, 1200, 100)["n_fenster"] == 0


def test_kennzahlen_ohne_pakete_im_fenster_sind_nan_und_x_ist_0():
    import math

    E, par = eingabe(lam=0.0)
    kz = M.kennzahlen_offen(M.lauf(E, par, 1200), 300, 1200, 100)
    assert kz["X"] == 0.0 and math.isnan(kz["f"]) and math.isnan(kz["ring"])


def test_raeumzeit_1_und_q_unendlich_und_eine_stelle():
    E, par = eingabe(r=1, q=10 ** 6, k=1, g=1, lam=0.3)
    res = M.lauf(E, par, 1200, bis_leer=True, kappe=10 ** 5)
    assert sum(res["miss"]) == 0 and res["leer"]
    assert all(res["loaded"][i] - res["disc"][i] == 1 for i in range(len(E["arr"])))
    assert P.pruefe(E, par, res) == []


def test_q_gleich_1_mit_hoher_last_gibt_verpasser_und_pruefer_ist_still():
    E, par = eingabe(q=1, s=1.0, regel="K", lam=0.9, r=24, T=1500)
    res = M.lauf(E, par, 1500)
    assert sum(res["miss"]) > 0 and P.pruefe(E, par, res) == []


def test_orte_standardring_und_fehler_bei_anderem_ring():
    cpos, spos = M.orte()
    assert cpos == [5 * c + 2 for c in range(12)] and spos == [0, 15, 30, 45]
    assert M.orte(60, 12, 1)[1] == [0] and M.orte(60, 12, 3)[1] == [0, 20, 40]
    with pytest.raises(ValueError):
        M.orte(30, 6, 2)


def test_saturierter_lauf_gegen_die_exakte_kette_zwei_rutschen():
    from dzo_messung import kette_gegen_simulation

    for q, p0 in ((1, 0.5), (2, 0.7)):
        k = kette_gegen_simulation(q, p0, seeds=range(13800, 13840), T=20000)
        assert abs(k["z"]) < 4.0 and abs(k["abstand_rel"]) < 0.01, (q, p0, k)


def test_saturierter_lauf_hat_pakete_bis_zum_ende():
    E = M.eingaben(12200, T=3000, assign=[0, 1], w=(0.5, 0.5), r=3, art="geo", C=2, saturiert=True)
    par = {"L": 6, "C": 2, "k": 1, "g": 1, "q": 1, "cpos": [2, 5], "spos": [0]}
    res = M.lauf(E, par, 3000, warm=500, saturiert=True)
    assert len(E["chute"]) == 3020 and res["fenster"] > 1000 and not res["leer"]
