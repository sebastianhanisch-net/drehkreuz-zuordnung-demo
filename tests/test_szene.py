"""Szene der Draufsicht (`dzo_szene.py`): sie bildet nur das Protokoll eines Laufs ab und rechnet nichts Neues. Geprüft wird gegen den Lauf selbst, nicht gegen die Szene:
jedes Paket des Ausschnitts genau einmal, Reihenfolge der Ereignisse, Ort jedes Pakets zu jedem Tick, Füllstand höchstens q und gleich der Zählung aus den Zeitstempeln,
Zähler gleich den Zählern des Laufs, dem Prüfer und der Kennzahl der App, Räumbeginn gegen die Räumzeitfolge des Zufallsstroms, Determinismus (Hash), Randfälle (q = 1, q = ∞,
leerer Ausschnitt, gesättigter Lauf, Ausschnitt ab Tick 0), die Last der Zuordnung (Anteil je Rutsche, heißeste Rutsche gegen die Zuordnung und gegen die gezogenen Ziele)
und dass zwei Ringe mit verschiedenen Regeln dieselben Ankünfte, Ziele und Räumzeitströme haben (gepaart)."""

import ast
import json
import re
from pathlib import Path

import pytest

import dzo_constants as C
import dzo_modell as M
import dzo_pruefer as P
import dzo_szene as Z
from dzo_zufall import gewichte
from dzo_zuordnung import UNENDLICH, zuordnung

DEMO = Path(__file__).resolve().parent.parent
VON, DAUER = M.WARM_STANDARD, 300
BIS = VON + DAUER
SEED = C.LIVE_SEEDS[0]
# Hash der kanonischen Textform der Szene (SHA-256) von Zipf-Schiefe 0,6, q = 2, Räumzeit 24 Ticks geometrisch, Überlast 1,2, Zufalls-Seed 12200, Ticks 4000 bis 4299;
# er gilt auf jeder Plattform (Zufall aus SplitMix64 und decimal, im Szenenbau nur Ganzzahlen und IEEE-Grundrechenarten), ein Linux-Lauf muss denselben Wert liefern
HASH_REFERENZ = {"K": "08fe8aedc8532b99ab35206e8fc26eadd3110214b934dc6483fe8d55f68ab460", "L": "91c797460bd7cce33e53395a1b3b80af99eb9f6dde245d7d93e9db5953e4088f"}


def _lauf(regel="K", s=0.6, q=2, r=24, art="geo", seed=SEED, T=BIS, warm=VON, rho=C.RHO_NOM):
    """Lauf wie in der App (`lauf_offen`): gibt (E, par, res, Zuordnung, Gewichte) zurück."""
    w = gewichte(s)
    a = zuordnung(regel, w, seed, C.RUTSCHEN)
    kz, res, E = M.lauf_offen(seed, s=s, assign=a, q=q, r=r, art=art, rho=rho, T=T, warm=warm, tail=0)
    return E, M.std_par(q=q), res, a, w, kz


@pytest.fixture(scope="module")
def basis():
    E, par, res, a, w, kz = _lauf("K")
    sz = Z.szene(par, res, VON, DAUER, {"seed": SEED}, Z.last_der_zuordnung(a, w, C.RUTSCHEN), E["zd"])
    return E, par, res, sz, kz


# ---------------------------------------------------------------- Pakete
def test_jedes_paket_des_ausschnitts_genau_einmal(basis):
    E, par, res, sz, kz = basis
    soll = [i for i in range(len(res["ind"])) if res["arr"][i] < BIS and not (0 <= res["loaded"][i] < VON)]
    nummern = [p["nr"] for p in sz["pakete"]]
    assert nummern == soll and len(set(nummern)) == len(nummern) and len(nummern) > 100
    assert sz["von"] == VON and sz["bis"] == BIS


def test_ereignisreihenfolge_je_paket(basis):
    E, par, res, sz, kz = basis
    L = par["L"]
    gesehen = {"verpasser": 0, "abnahme": 0, "verladen": 0, "rb": 0}
    for p in sz["pakete"]:
        i = p["nr"]
        assert p["an"] == res["arr"][i] and p["ziel"] == res["chute_of"][i] == E["chute"][i] and p["zd"] == E["zd"][i]
        if p["ein"] is None:
            assert p["ab"] is None and p["ve"] is None and p["vp"] == [] and p["platz"] is None and p["rb"] is None
            continue
        assert p["an"] <= p["ein"] < BIS and p["stelle"] == res["stat"][i]
        kette = [p["ein"]] + p["vp"] + ([p["ab"]] if p["ab"] is not None else [])
        assert all(a < b for a, b in zip(kette, kette[1:])), kette
        assert all(b - a == L for a, b in zip(kette[1:], kette[2:]))                      # jede Vorbeifahrt eine Runde nach der letzten
        dist = (par["cpos"][p["ziel"]] - par["spos"][p["stelle"]]) % L
        assert not p["vp"] or p["vp"][0] == p["ein"] + dist
        if p["ab"] is not None:
            assert p["ab"] == p["ein"] + dist + L * res["miss"][i] and len(p["vp"]) == res["miss"][i]
            gesehen["abnahme"] += 1
            if p["rb"] is not None:
                assert p["ab"] <= p["rb"] and (p["ve"] is None or p["rb"] < p["ve"])
                gesehen["rb"] += 1
        else:
            assert p["ve"] is None and p["rb"] is None
        if p["ve"] is not None:
            assert p["rb"] is not None and p["ve"] > p["rb"]
            gesehen["verladen"] += 1
        gesehen["verpasser"] += len(p["vp"])
    assert all(v > 20 for v in gesehen.values()), gesehen                                  # jede Art von Ereignis kommt im Ausschnitt vor


def test_ort_jedes_pakets_zu_jedem_tick_ist_platz_plus_tick_mod_l(basis):
    E, par, res, sz, kz = basis
    L, cpos, spos = par["L"], par["cpos"], par["spos"]
    belegt_je_tick = {}
    for p in sz["pakete"]:
        if p["ein"] is None:
            continue
        ende = p["ab"] if p["ab"] is not None else BIS - 1
        assert (p["platz"] + p["ein"]) % L == spos[p["stelle"]]                            # bei der Eingabe an der Stelle
        for v in p["vp"]:
            assert (p["platz"] + v) % L == cpos[p["ziel"]]                                 # bei jedem Verpasser an der Rutsche des Ziels
        if p["ab"] is not None:
            assert (p["platz"] + p["ab"]) % L == cpos[p["ziel"]]                           # bei der Abnahme an der Rutsche
        for t in range(p["ein"], ende + (0 if p["ab"] is not None else 1)):                # auf dem Ring bis zum Tick vor der Abnahme
            belegt_je_tick.setdefault(t, []).append((p["platz"] + t) % L)
    assert len(belegt_je_tick) > 250
    for t, orte in belegt_je_tick.items():
        assert len(orte) == len(set(orte)), t                                              # nie zwei Pakete auf einem Ort
    # der Stand am Ende des Ausschnitts: Zahl auf dem Ring und in der Schlange gleich den Zählern des Laufs
    assert sz["ende"]["ring"] == res["in_ring"] and sz["ende"]["schlange"] == res["queue"]


def test_die_szene_ist_vom_pruefer_gedeckt(basis):
    """Der Prüfer (nur aus Zeitstempeln) findet im Lauf nichts: die Szene bildet also ein richtiges Protokoll ab."""
    E, par, res, sz, kz = basis
    assert P.pruefe(E, par, res) == []


# ---------------------------------------------------------------- Füllstand
def _belegung(res, c, t):
    """Pakete in der Rutsche c am Ende des Ticks t, nur aus den Zeitstempeln des Laufs."""
    return sum(1 for i in range(len(res["disc"])) if res["chute_of"][i] == c and 0 <= res["disc"][i] <= t and (res["loaded"][i] < 0 or res["loaded"][i] > t))


@pytest.mark.parametrize("q", [1, 2, 4])
def test_fuellstand_hoechstens_q_und_gleich_der_zaehlung_aus_den_zeitstempeln(q):
    E, par, res, a, w, kz = _lauf("L", q=q)
    sz = Z.szene(par, res, VON, DAUER)
    assert len(sz["fuell"]) == par["C"] and all(len(z) == DAUER + 1 for z in sz["fuell"])
    for c in range(par["C"]):
        for j, n in enumerate(sz["fuell"][c]):
            assert 0 <= n <= q
            if j % 7 == 0 or j == DAUER:
                assert n == _belegung(res, c, VON - 1 + j), (c, j)
    assert [z[-1] for z in sz["fuell"]] == res["n_rutsche"]                                # Stand am Ende gleich den Zählern des Laufs
    assert any(n == q for z in sz["fuell"] for n in z)                                     # volle Rutschen kommen vor


def test_verpasser_nur_bei_voller_rutsche_und_abnahme_nur_bei_belegung_im_ausschnitt(basis):
    E, par, res, sz, kz = basis
    q = par["q"]
    pruefungen = 0
    for p in sz["pakete"]:
        f = sz["fuell"][p["ziel"]]
        for v in p["vp"]:
            if v >= VON - 1:
                assert f[v - (VON - 1)] == q                                               # beim Vorbeifahren ist die Rutsche voll
                pruefungen += 1
        if p["ab"] is not None and p["ab"] >= VON:
            assert 1 <= f[p["ab"] - (VON - 1)] <= q
            assert f[p["ab"] - (VON - 1)] == f[p["ab"] - VON] + 1 - sum(1 for x in sz["pakete"] if x["ziel"] == p["ziel"] and x["ve"] == p["ab"])
    assert pruefungen > 100


def test_raeumer_segmente_ueberlappen_nicht_und_dauer_gleich_der_raeumzeit_aus_dem_strom(basis):
    E, par, res, sz, kz = basis
    for liste in sz["raeumer"]:
        for a, b in zip(liste, liste[1:]):
            assert a[1] is not None and a[1] <= b[0]
    # Räumbeginn aus dem ganzen Protokoll: Verladung − Beginn = n-te Räumzeit der Rutsche (n = Platz in der FIFO-Liste)
    rb = Z.raeumbeginne(res, par["C"])
    geprueft = 0
    for c in range(par["C"]):
        fifo = sorted((i for i in range(len(res["disc"])) if res["chute_of"][i] == c and res["disc"][i] >= 0), key=lambda i: res["disc"][i])
        for n, i in enumerate(fifo):
            if res["loaded"][i] >= 0:
                assert res["loaded"][i] - rb[i] == E["svc"][c][n], (c, n)
                geprueft += 1
    assert geprueft > 100


# ---------------------------------------------------------------- Zähler
def test_zaehler_der_szene_gleich_den_zaehlern_des_laufs():
    """Ausschnitt = ganzer Lauf: Zähler der Szene gleich den Zählern des Laufs (Eingaben, Entnahmen, Verladungen, Verpasser) und dem Prüfer."""
    T = 600
    E, par, res, a, w, kz = _lauf("K", T=T, warm=0)
    sz = Z.szene(par, res, 0, T)
    assert sz["summe"]["aufgegeben"] == sum(1 for t in res["ind"] if t >= 0)
    assert sz["summe"]["abgenommen"] == sum(1 for t in res["disc"] if t >= 0)
    assert sz["summe"]["verpasser"] == sum(res["miss"])
    assert sz["summe"]["verladen"] == res["fenster"] == sum(1 for t in res["loaded"] if t >= 0)
    assert sz["summe"]["rutschen_ticks_voll"] == sum(1 for c in range(par["C"]) for j in range(1, T + 1) if sz["fuell"][c][j] == par["q"]) > 0
    assert sz["ende"] == {"schlange": res["queue"], "ring": res["in_ring"], "rutschen": res["n_rutsche"]}
    assert P.pruefe(E, par, res) == []
    assert len(sz["pakete"]) == len(res["ind"]) and sz["fuell"][0][0] == 0                  # Ausschnitt ab Tick 0: Anfangsstand leer


def test_zaehler_im_ausschnitt_gleich_den_zaehlern_aus_dem_protokoll_und_der_kennzahl(basis):
    E, par, res, sz, kz = basis
    L = par["L"]
    ind, disc, loaded, miss, stat, ziel = res["ind"], res["disc"], res["loaded"], res["miss"], res["stat"], res["chute_of"]
    vp = 0
    for i in range(len(ind)):
        if ind[i] >= 0:
            dist = (par["cpos"][ziel[i]] - par["spos"][stat[i]]) % L
            vp += sum(1 for k in range(miss[i]) if VON <= ind[i] + dist + L * k < BIS)
    s = sz["summe"]
    assert s["aufgegeben"] == sum(1 for t in ind if VON <= t < BIS)
    assert s["abgenommen"] == sum(1 for t in disc if VON <= t < BIS)
    assert s["verladen"] == sum(1 for t in loaded if VON <= t < BIS) == res["fenster"]    # Messfenster des Laufs = Ausschnitt (warm = VON)
    assert s["verladen"] == round(kz["X"] * DAUER)                                          # die Kennzahl der App (Durchsatz je Tick) über denselben Ausschnitt
    assert s["verpasser"] == vp > 100


# ---------------------------------------------------------------- Last der Zuordnung
def _anteile_unabhaengig(a, w, rutschen):
    """Anteil je Rutsche in Millionstel, in umgekehrter Reihenfolge der Ziele summiert (anderer Weg als `anteile`)."""
    m = [0.0] * rutschen
    for d in reversed(range(len(w))):
        m[a[d]] += w[d]
    return [int(x * 1000000 + 0.5) for x in m]


@pytest.mark.parametrize("s", [0.0, 0.4, 0.6, 1.0])
@pytest.mark.parametrize("regel", ["G", "K", "Z", "P", "L"])
def test_last_anteil_je_rutsche_und_heisseste_rutsche_stimmen_mit_der_zuordnung_ueberein(regel, s):
    w = gewichte(s)
    a = zuordnung(regel, w, SEED, C.RUTSCHEN)
    last = Z.last_der_zuordnung(a, w, C.RUTSCHEN)
    assert last["zuordnung"] == list(a) and len(last["gewicht_ppm"]) == len(w) == C.ZIELE
    unabh = _anteile_unabhaengig(a, w, C.RUTSCHEN)
    assert all(abs(x - y) <= 1 for x, y in zip(last["anteil_ppm"], unabh))                  # nur die Rundung der Summationsreihenfolge
    assert abs(sum(last["anteil_ppm"]) - 1000000) <= C.RUTSCHEN                              # die Anteile ergeben zusammen 1
    summe_aus_gewichten = [sum(last["gewicht_ppm"][d] for d in range(C.ZIELE) if a[d] == c) for c in range(C.RUTSCHEN)]
    assert all(abs(x - y) <= C.ZIELE for x, y in zip(last["anteil_ppm"], summe_aus_gewichten))
    groesster = max(last["anteil_ppm"])
    if last["heiss"] is None:
        assert s == 0.0 and max(unabh) - min(unabh) <= 1                                    # keine heißeste Rutsche nur bei gleichen Anteilen (s = 0)
    else:
        assert last["anteil_ppm"][last["heiss"]] == groesster
        assert all(last["anteil_ppm"][c] < groesster for c in range(last["heiss"]))          # bei Gleichstand die kleinste Nummer


def test_ohne_schiefe_gibt_es_keine_heisseste_rutsche_und_mit_schiefe_immer_eine():
    for regel in ("G", "K", "L", "P"):
        w0 = gewichte(0.0)
        assert Z.last_der_zuordnung(zuordnung(regel, w0, SEED, C.RUTSCHEN), w0, C.RUTSCHEN)["heiss"] is None, regel
    for s in (0.2, 0.6, 1.0):
        w = gewichte(s)
        for regel in ("G", "K", "L", "P", "Z"):
            assert Z.last_der_zuordnung(zuordnung(regel, w, SEED, C.RUTSCHEN), w, C.RUTSCHEN)["heiss"] is not None, (regel, s)


@pytest.mark.parametrize("regel", ["K", "L", "G", "P"])
def test_heisseste_rutsche_ist_die_des_haeufigsten_ziels_und_die_mit_den_meisten_paketen(regel):
    E, par, res, a, w, kz = _lauf(regel)
    sz = Z.szene(par, res, VON, DAUER, last=Z.last_der_zuordnung(a, w, C.RUTSCHEN), zd=E["zd"])
    heiss = sz["last"]["heiss"]
    assert heiss == a[0]                                                                    # Ziel 0 hat das größte Gewicht (s = 0,6), seine Rutsche ist die heißeste
    zahl_je_rutsche = [E["chute"].count(c) for c in range(C.RUTSCHEN)]                      # gezogene Pakete bis zum Ende des Ausschnitts
    assert zahl_je_rutsche.index(max(zahl_je_rutsche)) == heiss
    n = len(E["chute"])
    for c in range(C.RUTSCHEN):                                                            # gezogener Anteil nahe am Anteil der Zuordnung
        assert abs(zahl_je_rutsche[c] / n - sz["last"]["anteil_ppm"][c] / 1000000) < 0.04, (regel, c)


def test_paket_und_zuordnung_stimmen_ueberein(basis):
    E, par, res, sz, kz = basis
    zuord = sz["last"]["zuordnung"]
    assert all(zuord[p["zd"]] == p["ziel"] for p in sz["pakete"])
    assert zuord == zuordnung("K", gewichte(0.6), SEED, C.RUTSCHEN)


# ---------------------------------------------------------------- zwei Ringe: gepaarte Zufallsströme
@pytest.mark.parametrize("paar", [("K", "L"), ("G", "L"), ("K", "G"), ("Z", "P")])
def test_zwei_ringe_haben_dieselben_ankuenfte_ziele_und_raeumzeitstroeme(paar):
    ea, _, ra, aa, wa, _ = _lauf(paar[0])
    eb, _, rb, ab, wb, _ = _lauf(paar[1])
    assert ea["arr"] == eb["arr"] and ea["zd"] == eb["zd"] and len(ea["arr"]) > 1000          # Ankünfte und Ziele je Paket gleich
    assert ra["arr"] == rb["arr"]
    for c in range(C.RUTSCHEN):                                                              # Räumzeitstrom je Rutschennummer: der kürzere ist der Anfang des längeren
        n = min(len(ea["svc"][c]), len(eb["svc"][c]))
        assert n > 5 and ea["svc"][c][:n] == eb["svc"][c][:n]
    assert aa != ab                                                                          # nur die Zuordnung ist verschieden
    sa = Z.szene_live(paar[0], 0.6, 2, 24, "geo", SEED)
    sb = Z.szene_live(paar[1], 0.6, 2, 24, "geo", SEED)
    assert sa["kopf"]["regel"] == paar[0] and sb["kopf"]["regel"] == paar[1]
    for k in ("s", "r", "art", "rho", "seed", "q", "L", "C"):
        assert sa["kopf"][k] == sb["kopf"][k]
    pa, pb = {p["nr"]: p for p in sa["pakete"]}, {p["nr"]: p for p in sb["pakete"]}
    gemeinsam = sorted(set(pa) & set(pb))
    assert len(gemeinsam) > 500
    for nr in gemeinsam:
        assert pa[nr]["an"] == pb[nr]["an"] == ea["arr"][nr] and pa[nr]["zd"] == pb[nr]["zd"] == ea["zd"][nr]
        assert pa[nr]["ziel"] == sa["last"]["zuordnung"][pa[nr]["zd"]] and pb[nr]["ziel"] == sb["last"]["zuordnung"][pb[nr]["zd"]]
    assert sa["von"] == sb["von"] and sa["bis"] == sb["bis"]


def test_zwei_ringe_mit_verschiedener_regel_zeigen_verschiedene_laeufe_und_gleiche_regel_denselben():
    k, l_ = Z.szene_live("K", 0.6, 2, 24, "geo", SEED), Z.szene_live("L", 0.6, 2, 24, "geo", SEED)
    assert Z.szene_hash(k) != Z.szene_hash(l_) and k["summe"] != l_["summe"]
    assert Z.szene_live("K", 0.6, 2, 24, "geo", SEED) == k


# ---------------------------------------------------------------- Determinismus, Länge des Laufs, Herkunft
def test_szene_ist_deterministisch_und_haengt_vom_zufalls_seed_ab():
    a = Z.szene_live("K", 0.6, 2, 24, "geo", SEED)
    b = Z.szene_live("K", 0.6, 2, 24, "geo", SEED)
    c = Z.szene_live("K", 0.6, 2, 24, "geo", SEED + 1)
    assert a == b and Z.szene_hash(a) == Z.szene_hash(b) and Z.szene_text(a) == Z.szene_text(b)
    assert Z.szene_hash(a) != Z.szene_hash(c)
    assert json.loads(Z.szene_text(a)) == a                                                  # nur JSON-Typen, verlustfrei


@pytest.mark.parametrize("regel", ["K", "L"])
def test_hash_der_referenzszene_ist_auf_jeder_plattform_gleich(regel):
    assert Z.szene_hash(Z.szene_live(regel, 0.6, 2, 24, "geo", SEED)) == HASH_REFERENZ[regel]


def test_szene_haengt_nicht_von_der_laenge_des_laufs_ab(basis):
    """Ein längerer Lauf hat bis zum Ende des Ausschnitts dieselben Zeitstempel; die Szene schneidet alles ab `bis` ab und ist dieselbe."""
    E, par, res, sz, kz = basis
    E2, par2, res2, a2, w2, _ = _lauf("K", T=BIS + 2500)
    assert Z.szene(par2, res2, VON, DAUER, {"seed": SEED}, Z.last_der_zuordnung(a2, w2, C.RUTSCHEN), E2["zd"]) == sz


@pytest.mark.parametrize("regel", ["K", "L", "G"])
def test_szene_ist_der_anfang_des_laufs_der_reiter_e4(regel):
    """Die App sagt, die Draufsicht zeige den Beginn des Messfensters des Laufs, den E4 für jede Regel rechnet (`lauf_offen` mit 16000 Ticks, erster Zufalls-Seed): dieselben Zeitstempel."""
    w = gewichte(0.6)
    a = zuordnung(regel, w, SEED, C.RUTSCHEN)
    kz, lang, E = M.lauf_offen(SEED, s=0.6, assign=a, q=2, r=24, art="geo", rho=C.RHO_NOM)
    assert M.WARM_STANDARD == VON and M.T_STANDARD > BIS
    kopf = {"regel": regel, "s": 0.6, "r": 24, "art": "geo", "rho": C.RHO_NOM, "seed": SEED}
    assert Z.szene(M.std_par(q=2), lang, VON, DAUER, kopf, Z.last_der_zuordnung(a, w, C.RUTSCHEN), E["zd"]) == Z.szene_live(regel, 0.6, 2, 24, "geo", SEED)


def test_ausschnitt_der_app_liegt_im_messfenster():
    assert Z.SZENE_AB == M.WARM_STANDARD == 4000 and Z.SZENE_DAUER == 300 and Z.SZENE_AB + Z.SZENE_DAUER <= M.T_STANDARD


def test_die_zahlen_des_readme_abschnitts_draufsicht_sind_die_konstanten():
    readme = (DEMO / "README.md").read_text(encoding="utf-8")
    abschnitt = readme.split("## Draufsicht")[1].split("## Modell und Annahmen")[0]
    assert "%d Ticks ab dem Beginn des Messfensters (Tick %d)" % (Z.SZENE_DAUER, Z.SZENE_AB) in abschnitt
    assert "der erste des Hauptlaufs, %d" % C.LIVE_SEEDS[0] in abschnitt and "die %d Rutschen" % C.RUTSCHEN in abschnitt
    assert "rechnet nichts" in abschnitt and "Der Kern bleibt unverändert" in abschnitt


# ---------------------------------------------------------------- Randfälle
def test_q_gleich_1_jede_besetzte_rutsche_ist_voll():
    E, par, res, a, w, kz = _lauf("L", q=1)
    sz = Z.szene(par, res, VON, DAUER)
    assert sz["kopf"]["q"] == 1 and not sz["kopf"]["unbegrenzt"]
    assert all(n in (0, 1) for z in sz["fuell"] for n in z)
    assert sz["summe"]["rutschen_ticks_voll"] == sum(n for z in sz["fuell"] for n in z[1:]) > 0      # bei q = 1 ist „belegt“ gleich „voll“
    assert sz["summe"]["verpasser"] > 0


def test_q_unendlich_nie_voll_und_nie_ein_verpasser():
    E, par, res, a, w, kz = _lauf("L", q=UNENDLICH)
    sz = Z.szene(par, res, VON, DAUER)
    assert sz["kopf"]["unbegrenzt"] and sz["kopf"]["q"] == UNENDLICH
    assert sz["summe"]["verpasser"] == 0 and sz["summe"]["rutschen_ticks_voll"] == 0 and all(p["vp"] == [] for p in sz["pakete"])
    assert max(n for z in sz["fuell"] for n in z) >= 2                                        # mehrere Pakete je Rutsche zugleich möglich
    assert P.pruefe(E, par, res) == []
    for p in sz["pakete"]:
        if p["ab"] is not None:
            assert p["ab"] == p["ein"] + (par["cpos"][p["ziel"]] - par["spos"][p["stelle"]]) % par["L"]


def _fest(ankunft, ziel, par):
    return {"arr": list(ankunft), "chute": list(ziel), "svc": [[5] * 10 for _ in range(par["C"])], "zd": [0] * len(ankunft)}


def test_leerer_ausschnitt_und_szene_ohne_last():
    par = M.std_par(q=2)
    res = M.lauf(_fest([100], [0], par), par, 50)
    sz = Z.szene(par, res, 0, 50)
    assert sz["pakete"] == [] and sz["raeumer"] == [[] for _ in range(12)] and all(set(z) == {0} for z in sz["fuell"])
    assert sz["summe"] == {"aufgegeben": 0, "abgenommen": 0, "verpasser": 0, "verladen": 0, "rutschen_ticks_voll": 0} and sz["ende"]["rutschen"] == [0] * 12
    assert sz["last"] is None                                                                  # ohne Angabe keine Lastanzeige
    json.dumps(sz)
    # ein Ausschnitt nach der Räumung des einzigen Pakets ist ebenfalls leer
    res2 = M.lauf(_fest([3], [0], par), par, 400)
    assert res2["loaded"][0] > 0
    assert Z.szene(par, res2, 300, 50)["pakete"] == []
    assert [p["nr"] for p in Z.szene(par, res2, res2["loaded"][0], 10)["pakete"]] == [0]       # Verladung im ersten Tick des Ausschnitts: noch dabei
    assert Z.szene(par, res2, res2["loaded"][0] + 1, 10)["pakete"] == []
    assert Z.szene(par, res2, 0, 400)["pakete"][0]["zd"] is None                               # Ziel unbekannt, wenn nicht angegeben


def test_gesaettigter_lauf_hat_keine_schlange_und_ankunft_gleich_eingabe():
    w = gewichte(0.6)
    a = zuordnung("L", w, 12452, C.RUTSCHEN)
    par = M.std_par(q=2)
    E = M.eingaben(12452, T=400, assign=a, w=w, r=24, art="geo", C=C.RUTSCHEN, saturiert=True)
    res = M.lauf(E, par, 400, saturiert=True)
    sz = Z.szene(par, res, 100, 300)                                                           # bis = Ende des Laufs: der Stand am Ende ist der des Laufs
    assert sz["pakete"] and all(p["ein"] is not None and p["an"] == p["ein"] for p in sz["pakete"])
    assert sz["ende"]["schlange"] == 0 and sz["ende"]["ring"] == res["in_ring"]


def test_fehler_bei_unmoeglichem_ausschnitt_und_bei_widerspruch_im_protokoll(basis):
    E, par, res, sz, kz = basis
    with pytest.raises(ValueError):
        Z.szene(par, res, 0, 0)
    with pytest.raises(ValueError):
        Z.szene(par, res, -1, 10)
    falsch = dict(res, disc=[t + 1 if t >= 0 else t for t in res["disc"]])
    with pytest.raises(ValueError, match="Entnahme"):
        Z.szene(par, falsch, VON, DAUER)
    gleich = dict(par, cpos=[par["spos"][0]] + par["cpos"][1:])                                # Rutsche 0 am Ort der Stelle 0: nicht erlaubt
    res_g = M.lauf(E, gleich, BIS, warm=VON)
    with pytest.raises(ValueError, match="selben Ort"):
        Z.szene(gleich, res_g, VON, DAUER)


# ---------------------------------------------------------------- Form der Szene, Plattform
def test_nur_ganzzahlen_in_paketen_fuellstand_raeumern_und_last(basis):
    E, par, res, sz, kz = basis

    def ganz(x):
        if isinstance(x, list):
            return all(ganz(y) for y in x)
        return x is None or (isinstance(x, int) and not isinstance(x, bool))

    assert all(ganz([p[k] for k in p]) for p in sz["pakete"]) and ganz(sz["fuell"]) and ganz(sz["raeumer"]) and ganz(sz["ring"]["cpos"]) and ganz(sz["ring"]["spos"])
    assert all(ganz(sz["last"][k]) for k in ("zuordnung", "gewicht_ppm", "anteil_ppm", "heiss"))
    assert set(sz) == {"format", "kopf", "von", "bis", "ring", "pakete", "fuell", "raeumer", "summe", "ende", "last"} and sz["format"] == Z.FORMAT == 2
    assert set(sz["pakete"][0]) == {"nr", "ziel", "zd", "an", "ein", "stelle", "platz", "ab", "rb", "ve", "vp"}
    assert set(sz["last"]) == {"zuordnung", "gewicht_ppm", "anteil_ppm", "heiss"}


def test_szenenbau_benutzt_keine_gleitkomma_funktionen_der_c_bibliothek():
    """Kein `**`, kein pow, exp, log und kein math im Szenenbau (DEMO-PLAYBOOK §5, Letztes-Bit-Fallen unter Linux)."""
    baum = ast.parse((DEMO / "dzo_szene.py").read_text(encoding="utf-8"))
    for knoten in ast.walk(baum):
        assert not (isinstance(knoten, ast.BinOp) and isinstance(knoten.op, ast.Pow))
        assert not (isinstance(knoten, ast.Name) and knoten.id in ("pow", "exp", "log", "math"))
        assert not (isinstance(knoten, ast.Attribute) and knoten.attr in ("pow", "exp", "log"))
        assert not (isinstance(knoten, ast.Import) and any(a.name == "math" for a in knoten.names))
    text = (DEMO / "dzo_szene.py").read_text(encoding="utf-8")
    assert not re.search(r"(trägt|tragen|Saatwert|Schwanz|digitaler Zwilling)", text, flags=re.I) and not re.search(r"(?<!Zufalls-)Seeds?\b", text)


def test_der_kern_bleibt_unveraendert():
    """Die Szene hängt am Kern, ändert ihn aber nicht: kein Kernmodul importiert die Szene (die Prüfsummen der kopierten Teile prüft test_kern_kopie)."""
    for name in ("dzo_algorithm.py", "dzo_modell.py", "dzo_zuordnung.py", "dzo_zufall.py", "dzo_pruefer.py", "dzo_kette.py", "dzo_takt.py", "dzo_takt_modell.py", "dzo_rng.py"):
        assert "dzo_szene" not in (DEMO / name).read_text(encoding="utf-8"), name
