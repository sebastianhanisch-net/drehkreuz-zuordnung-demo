"""Draufsicht (`dzo_draufsicht.html`, gebaut mit `dzo_szene.seite`): die Seite ist selbstgenügend (keine Bibliothek, keine Adresse), die Szene lässt sich ohne Fehler im Datenblock
einbetten, das Skript wird mit Node gegen eine unabhängige Zählung aus den Rohfeldern der Szene, gegen die Last der Zuordnung (Anteil je Rutsche, heißeste Rutsche) und gegen ein
nachgebautes document/window geprüft (überspringt sich ohne Node), und die App bettet die Draufsicht mit den Szenen zu den Reglern der Seitenleiste ein."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import streamlit
from streamlit.testing.v1 import AppTest

import dzo_constants as C
import dzo_szene as Z

NODE = shutil.which("node")
DEMO = Path(__file__).resolve().parent.parent
VORLAGE = (DEMO / "dzo_draufsicht.html").read_text(encoding="utf-8")
PRUEFER = Path(__file__).with_name("draufsicht_pruefen.js")
NACHRICHT = "streamlit:iframe:setSize"
APP_PFAD = str(DEMO / "app.py")
TIMEOUT = 300
SEED = C.LIVE_SEEDS[0]


def _szene(**kw):
    args = dict(regel="K", s=0.6, q=2, r=24, art="geo", seed=SEED, von=Z.SZENE_AB, dauer=150)
    args.update(kw)
    return Z.szene_live(**args)


def _block(seite, id_):
    return re.search(r'<script id="%s"[^>]*>(.*?)</script>' % id_, seite, flags=re.S).group(1)


def _pruefe(tmp_path, felder, dunkel=False, name="seite.html"):
    seite = tmp_path / name
    seite.write_text(Z.seite(felder, dunkel), encoding="utf-8")
    return subprocess.run([NODE, str(PRUEFER), str(seite)], capture_output=True, text=True, encoding="utf-8", timeout=300)


# ---------------------------------------------------------------- Seite
def test_seite_ist_selbstgenuegend_ohne_bibliothek_und_ohne_adresse():
    seite = Z.seite([("Test", _szene())], False)
    for text in (VORLAGE, seite):
        assert not re.search(r"https?:|//[a-z]|src\s*=|href\s*=|<link|<img|<iframe|<object|<embed|@import|url\(|import\(|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|eval\(", text, flags=re.I)
        assert text.count("<script") == 3 and text.count("</script>") == 3 and text.count("<style>") == 1
    assert "__DATEN__" not in seite and VORLAGE.count("__DATEN__") == 1


def test_szene_ist_ohne_fehler_im_datenblock_einbettbar():
    """Ein Titel mit `</script>` oder `<!--` beendet den Block nicht: `<` steht als JSON-Escape; der Block liest sich verlustfrei zurück."""
    sz = _szene()
    boeser = '</script><script>alert(1)</script><!-- & "x"  '
    seite = Z.seite([(boeser, sz)], True)
    assert seite.count("</script>") == 3 and "<!--" not in _block(seite, "daten") and "<" not in _block(seite, "daten")
    daten = json.loads(_block(seite, "daten"))
    assert daten["dunkel"] is True and daten["felder"][0]["titel"] == boeser and daten["felder"][0]["szene"] == sz
    zwei = json.loads(_block(Z.seite([("A", sz), ("B", _szene(regel="L"))], False), "daten"))
    assert [f["titel"] for f in zwei["felder"]] == ["A", "B"] and zwei["dunkel"] is False
    assert [f["szene"]["kopf"]["regel"] for f in zwei["felder"]] == ["K", "L"]


def test_seite_meldet_ihre_hoehe_mit_der_nachricht_die_streamlit_versteht():
    assert NACHRICHT in VORLAGE
    dateien = list((Path(streamlit.__file__).parent / "static" / "static" / "js").glob("IFrame*.js"))
    assert dateien and any(NACHRICHT in d.read_text(encoding="utf-8") for d in dateien)


def test_hell_und_dunkel_reduzierte_bewegung_und_tastatur_stehen_in_der_seite():
    assert "html.dunkel" in VORLAGE and "classList.add(\"dunkel\")" in VORLAGE and "prefers-reduced-motion: reduce" in VORLAGE
    for taste in ("ArrowLeft", "ArrowRight", "Home", "End", "Space", "keydown"):
        assert taste in VORLAGE, taste
    for knopf in ("b-anfang", "b-zurueck", "b-spiel", "b-vor", "tempo", "regler", "hervor", "vergleich"):
        assert 'id="%s"' % knopf in VORLAGE, knopf
    assert 'aria-live="off"' in VORLAGE and "sr-only" in VORLAGE and "tabindex" in VORLAGE
    assert not re.search(r"(trägt|tragen|Saatwert|Schwanz|digitale[rn]? Zwilling)", VORLAGE, flags=re.I)
    assert not re.search(r"(?<!Zufalls-)Seeds?\b", VORLAGE)


def test_palette_hat_je_rutsche_eine_eigene_farbe_und_die_nummer_steht_im_paket():
    farben = re.search(r"var FARBEN = \[(.*?)\];", VORLAGE, flags=re.S).group(1)
    liste = re.findall(r'"(#[0-9A-Fa-f]{6})"', farben)
    assert len(liste) == len(set(liste)) >= C.RUTSCHEN
    assert "String(ziel + 1)" in VORLAGE                                                        # Farbe plus Nummer (Farbblinde)
    assert '"R" + (c + 1)' in VORLAGE                                                           # Beschriftung der Rutsche
    # nicht nur Farbe: volle Rutsche mit Schraffur und dickem Rand, Verpasser mit Rand und Kreuz
    assert "schraffur(ctx, 0, -g.breite / 2, g.laenge, g.breite, pal.voll" in VORLAGE and "pal.verpasser" in VORLAGE


def test_heisseste_rutsche_ist_nicht_nur_durch_farbe_erkennbar():
    """Gestrichelter Rahmen um die Rutsche und ihr Namensschild, in der Liste fette Schrift, gestrichelter Rand und ★; die Legende nennt sie."""
    assert VORLAGE.count("setLineDash([5, 3])") >= 2 and "setLineDash([4, 3])" in VORLAGE and "z.heiss === c" in VORLAGE
    assert ".lastliste li.heiss { border: 2px dashed var(--fg); font-weight: 700; }" in VORLAGE and '" ★"' in VORLAGE
    assert '["heiss", "Heißeste Rutsche' in VORLAGE and 'case "heiss":' in VORLAGE
    assert "heiss: \"#000000\"" in VORLAGE and "heiss: \"#ffffff\"" in VORLAGE                  # Rahmenfarbe hell und dunkel, nicht die Farbe einer Rutsche


# ---------------------------------------------------------------- Skript mit Node
SZENEN = [
    ("k_standard", dict(regel="K", dauer=300)),
    ("l_standard", dict(regel="L", dauer=300)),
    ("g_q1_schief", dict(regel="G", q=1, s=1.0, seed=12202, dauer=200)),
    ("p_q4_konstant", dict(regel="P", q=4, art="det", r=16, seed=12203, dauer=200)),
    ("z_mittlere_schiefe", dict(regel="Z", s=0.4, r=32, seed=12204, dauer=200)),
    ("k_gleichverteilt_keine_heisse", dict(regel="K", s=0.0, seed=12205, dauer=200)),
    ("l_q_unendlich", dict(regel="L", q=10 ** 9, seed=12206, von=0, dauer=200)),
    ("k_ab_tick_null", dict(regel="K", seed=12207, von=0, dauer=150)),
]


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
@pytest.mark.parametrize("name,kw", SZENEN, ids=[n for n, _ in SZENEN])
def test_skript_der_draufsicht_mit_einem_ring(tmp_path, name, kw):
    lauf = _pruefe(tmp_path, [(name, _szene(**kw))], dunkel=name.startswith("g_"))
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr
    assert "Fehler: 0" in lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
@pytest.mark.parametrize("a,b", [("K", "L"), ("G", "L"), ("K", "G"), ("K", "K")])
def test_skript_mit_zwei_ringen_und_vergleichstabelle(tmp_path, a, b):
    lauf = _pruefe(tmp_path, [("Ring A, Regel " + a, _szene(regel=a, dauer=200)), ("Ring B, Regel " + b, _szene(regel=b, dauer=200))], dunkel=True)
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr
    assert "Fehler: 0" in lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_skript_nimmt_die_vorgegebene_hervorhebung_aus_dem_kopf(tmp_path):
    sz = _szene(dauer=100)
    sz["kopf"]["hervor"] = 3
    lauf = _pruefe(tmp_path, [("Hervor", sz)])
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr
    assert 'Vorgabe kopf.hervor' not in lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_skript_kommt_auch_ohne_last_zurecht(tmp_path):
    sz = _szene(dauer=100)
    sz["last"] = None
    lauf = _pruefe(tmp_path, [("ohne Last", sz)])
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr


# Negativkontrollen: stimmt etwas in der Szene nicht, schlägt die JS-Prüfung an (sie prüft also wirklich)
def _verfaelscht(tmp_path, aendere, erwartet, zwei=False):
    sz = _szene(dauer=100)
    aendere(sz)
    felder = [("kaputt", sz)] + ([("heil", _szene(regel="L", dauer=100))] if zwei else [])
    lauf = _pruefe(tmp_path, felder)
    assert lauf.returncode != 0 and erwartet in lauf.stdout, lauf.stdout


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_einen_falschen_fuellstand(tmp_path):
    _verfaelscht(tmp_path, lambda sz: sz["fuell"][0].__setitem__(50, sz["fuell"][0][50] + 1), "Füllstand")


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_eine_falsche_heisseste_rutsche(tmp_path):
    def andere(sz):
        sz["last"]["heiss"] = 5                                                                # Rutsche 6 hat nicht den größten Anteil
    _verfaelscht(tmp_path, andere, "heißeste Rutsche")


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_einen_falschen_anteil(tmp_path):
    def andere(sz):
        sz["last"]["anteil_ppm"][3] += 5000
    _verfaelscht(tmp_path, andere, "Anteil Rutsche 3")


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_ein_paket_mit_falscher_zielrutsche(tmp_path):
    def andere(sz):
        p = sz["pakete"][0]
        p["zd"] = next(d for d in range(C.ZIELE) if sz["last"]["zuordnung"][d] != p["ziel"])                # ein Ziel, das zu einer anderen Rutsche gehört
    _verfaelscht(tmp_path, andere, "Zielrutsche des Pakets")


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_eine_keine_heisseste_rutsche_bei_ungleichen_anteilen(tmp_path):
    def andere(sz):
        sz["last"]["heiss"] = None
    _verfaelscht(tmp_path, andere, "keine heißeste Rutsche, aber ungleiche Anteile")


@pytest.mark.skipif(NODE is None, reason="Node ist nicht installiert")
def test_der_pruefer_des_skripts_findet_einen_falschen_zaehler_im_vergleich(tmp_path):
    """Die Vergleichstabelle der Seite wird gegen die Auswertung geprüft: ein verfälschtes Protokoll im ersten Ring ändert beide Seiten gleich, also verfälschen wir die Seite selbst."""
    seite = tmp_path / "seite.html"
    text = Z.seite([("A", _szene(regel="K", dauer=100)), ("B", _szene(regel="L", dauer=100))], False)
    seite.write_text(text.replace('setzeText(zellen[1], String(b));', 'setzeText(zellen[1], String(b + 1));'), encoding="utf-8")
    assert 'String(b + 1)' in seite.read_text(encoding="utf-8")
    lauf = subprocess.run([NODE, str(PRUEFER), str(seite)], capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert lauf.returncode != 0 and "Vergleich" in lauf.stdout


# ---------------------------------------------------------------- Einbindung in die App
def _iframe_daten(at):
    rahmen = [e for e in at.main if e.type == "iframe"]
    assert len(rahmen) == 1
    return json.loads(_block(rahmen[0].proto.srcdoc, "daten"))


def test_app_bettet_die_draufsicht_mit_zwei_ringen_zu_den_reglern_der_seitenleiste_ein():
    at = AppTest.from_file(APP_PFAD, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    daten = _iframe_daten(at)
    assert len(daten["felder"]) == 2 and daten["dunkel"] is False
    a, b = daten["felder"][0]["szene"], daten["felder"][1]["szene"]
    assert (a["kopf"]["regel"], b["kopf"]["regel"]) == ("K", "L")                              # Standard: Zuordnungsregel K gegen Vergleichsregel L
    for sz in (a, b):
        kopf = sz["kopf"]
        assert (kopf["s"], kopf["q"], kopf["r"], kopf["art"], kopf["rho"], kopf["seed"]) == (0.6, 2, 24, "geo", C.RHO_NOM, SEED)
        assert (sz["von"], sz["bis"]) == (Z.SZENE_AB, Z.SZENE_AB + Z.SZENE_DAUER)
    assert a == Z.szene_live("K", 0.6, 2, 24, "geo", SEED) and b == Z.szene_live("L", 0.6, 2, 24, "geo", SEED)
    assert [f["titel"] for f in daten["felder"]] == ["Ring A, Regel " + C.REGEL_NAMEN["K"], "Ring B, Regel " + C.REGEL_NAMEN["L"]]
    texte = " ".join(c.value for c in at.caption)
    assert "Die Draufsicht rechnet nichts, sie spielt das Protokoll des Laufs ab; Zähler gelten nur für diesen Ausschnitt" in texte
    assert "dieselben Ankünfte, Ziele und Räumzeitströme" in texte and "heißeste Rutsche" in texte
    assert any("Draufsicht" in m.value for m in at.markdown)
    assert not [i for i in at.info if "dieselbe Regel" in i.value]                              # bei zwei verschiedenen Regeln kein Hinweis


def test_app_zeigt_nach_einem_reglerwechsel_die_neuen_laeufe_und_warnt_bei_gleicher_regel():
    at = AppTest.from_file(APP_PFAD, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    at.select_slider(key="s_regler").set_value(1.0)
    at.slider(key="q_regler").set_value(3)
    at.selectbox(key="regel_regler").set_value("G")
    at.selectbox(key="regel_b_regler").set_value("P")
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    a, b = (f["szene"] for f in _iframe_daten(at)["felder"])
    assert (a["kopf"]["regel"], b["kopf"]["regel"]) == ("G", "P") and a["kopf"]["s"] == b["kopf"]["s"] == 1.0 and a["kopf"]["q"] == b["kopf"]["q"] == 3
    assert a == Z.szene_live("G", 1.0, 3, 24, "geo", SEED) and b == Z.szene_live("P", 1.0, 3, 24, "geo", SEED)
    at.selectbox(key="regel_b_regler").set_value("G")
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert [i for i in at.info if "dieselbe Regel" in i.value]
    a2, b2 = (f["szene"] for f in _iframe_daten(at)["felder"])
    assert a2 == b2


def test_app_ohne_schiefe_zeigt_keine_heisseste_rutsche():
    at = AppTest.from_file(APP_PFAD, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    at.select_slider(key="s_regler").set_value(0.0)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    for f in _iframe_daten(at)["felder"]:
        assert f["szene"]["last"]["heiss"] is None


def test_vergleichsregel_steht_in_der_seitenleiste_im_permalink_und_in_den_optionen():
    assert C.OPTIONEN["regel_b_regler"] == ("regelb", "L", ("G", "K", "Z", "P", "L")) and C.OPTIONEN["regel_regler"][1] == "K"
    assert set(C.OPTIONEN["regel_b_regler"][2]) == set(C.REGEL_NAMEN)
