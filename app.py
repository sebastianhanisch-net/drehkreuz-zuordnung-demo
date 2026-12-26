"""Welche Rutsche für welches Ziel? Zuordnung im Ringsorter - interaktive Konzepte-Demo (Linie Paket-Hub)
Sebastian Hanisch - Operations Research und Machine Learning

Ausgedachtes Modell, keine Branchendaten. Gemessene Zahlen stehen in data/*.json (Vorrechnung mit `tools/`), die Live-Rechnungen sind kleine Fassungen davon.

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import dzo_constants as C
import dzo_daten as D
import dzo_evaluation as ev
import dzo_live as L
import dzo_ring_hinweis as RH
import dzo_szene as SZ
from dzo_evaluation import zahl
from dzo_layout import dunkles_design, kopf_css
from dzo_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from dzo_visualization import (
    build_anteile,
    build_exakt,
    build_gemischt,
    build_lage_balken,
    build_verlust,
    build_vorhersage,
)

st.set_page_config(page_title="Zuordnung Ziel zu Rutsche im Ringsorter – Sebastian Hanisch", layout="wide")


# ---------------------------------------------------------------- Live-Rechnungen (gecacht, im Spinner)
@st.cache_data(show_spinner=False)
def _lage(s, regel, q, r, art, regime, strom_an, n):
    return L.lage_live(s, regel, q, r, art, regime, strom_an, n)


@st.cache_data(show_spinner=False)
def _zaehlgrenze(s, q, r, art, n):
    return L.zaehlgrenze_live(s, q, r, art, n)


@st.cache_data(show_spinner=False)
def _gemischt(s, paar, q, art, n):
    return L.gemischt_live(s, paar, q, art, n)


@st.cache_data(show_spinner=False)
def _vorhersage(s, q, r, art, n):
    return L.vorhersage_live(s, q, r, art, n)


@st.cache_data(show_spinner=False)
def _kette(q, ant):
    return L.kette_live(q, ant)


@st.cache_data(show_spinner=False)
def _szene(regel, s, q, r, art, seed):
    """Szene der Draufsicht: ein Lauf bis zum Ende des Ausschnitts (Bruchteil einer Sekunde); die Szene bildet nur sein Protokoll ab."""
    return SZ.szene_live(regel, s, q, r, art, seed)


@st.cache_data(show_spinner=False)
def _spur():
    return L.handbeispiel_spur()


def komma(v):
    return zahl(v, 1)


def zeige(verdikt):
    """Verdikt aus den reinen Funktionen von dzo_evaluation: (Art, Text) -> st.success / st.info / st.warning."""
    art, text = verdikt
    getattr(st, art)(text)


def live_block(key, knopf, args, rechne, zeichne, dauer):
    """Live-Rechnung auf Knopfdruck: das Ergebnis bleibt stehen, solange die Einstellungen dieselben sind (Muster aus dem Gerüst: eigener Knopf, Spinner, Prüfung gegen die aktuelle Einstellung)."""
    if st.button(knopf, key="start_" + key, help="Rechnet mit den Reglern der Seitenleiste. " + dauer):
        st.session_state["live_" + key] = args
    if st.session_state.get("live_" + key) == args:
        with st.spinner("Rechne live (%s) ..." % dauer):
            erg = rechne(*args)
        zeichne(erg)
    elif "live_" + key in st.session_state:
        st.caption("Die Einstellungen haben sich geändert: Knopf erneut drücken, um neu zu rechnen.")


# ---------------------------------------------------------------- Kopf und Einleitung
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Welche Rutsche für welches Ziel?")
st.markdown(
    """
Ein **Ringsorter** legt Pakete auf einen umlaufenden Ring; jede **Rutsche** nimmt die Pakete ihrer Ziele ab. Kommen manche Ziele viel häufiger vor als andere (**Zipf-Schiefe s**),
entscheidet die **Zuordnung der Ziele zu den Rutschen**, wie viel Durchsatz der Ring schafft. Diese Demo zeigt in einem **ausgedachten Modell** (keine Branchendaten, Parameter selbst gesetzt, nicht an eine reale Anlage angebunden),
was dabei zählt: die **Last** der heißesten Rutsche, nicht ihre **Lage** am Ring; was die **Zählgrenze** „drei Ziele je Rutsche“ kostet; und wann **gemischte Räumzeiten** die Regel „gleich viel Last“ falsch machen.

Weiter unten: die **Kernfragen** mit gemessenen Verdikten, die **Draufsicht** zweier Zuordnungen zum Abspielen, fünf **Reiter** (E1 bis E5) mit Live-Rechnung, die **Bestätigung auf anderen Zufalls-Seeds**, was **nicht bestätigt** ist,
und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/welche-rutsche-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Ringsorter trägt Pakete im Kreis an Rutschen vorbei, und jede Rutsche sammelt die Pakete bestimmter Ziele. Manche Ziele bekommen viel mehr Pakete als andere. Kommen mehr Pakete, als die Anlage schafft, bremst vor allem die Rutsche mit der meisten Arbeit alles. Gleich viele Ziele je Rutsche heißen deshalb nicht gleich viel Arbeit. Räumt eine Rutsche langsamer, sollte sie weniger Pakete bekommen. Wo die am stärksten belastete Rutsche am Ring sitzt, war im Modell für die Menge fast gleichgültig, solange die Rutschen gleichmäßig verteilt sind. Alle Zahlen stammen aus einem ausgedachten Modell, nicht aus einer echten Anlage.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/welche-rutsche-erklaert.html)
        """
    )
# erklaerseite:einfach:end
st.warning(
    "**Ausgedachtes Modell, keine Branchendaten, Parameter selbst gesetzt, nicht an eine reale Anlage angebunden.** Alle Zahlen sind Ergebnisse dieses Modells bei den genannten Einstellungen (Überlast ρ_nom 1,2, 36 Ziele, 12 Rutschen, "
    "Ring mit 60 Plätzen); sie sagen nichts über reale Anlagen. Die Regel L ist die LPT-Regel der Maschinenbelegung (Graham 1969), auf Ziele und Rutschen übertragen."
)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Last und Rutschen")
    s = st.select_slider("Zipf-Schiefe s", options=list(C.S_WERTE), key="s_regler", format_func=komma,
                         help="Gewicht des Ziels d ist proportional zu 1/(d+1)^s. s = 0: alle 36 Ziele gleich häufig; s = 1: das häufigste Ziel hat rund ein Viertel aller Pakete.")
    q = st.slider("Kapazität q je Rutsche", *bounds("q_regler"), key="q_regler", help="Wie viele Pakete gleichzeitig in einer Rutsche sein dürfen (das geräumte eingeschlossen). Ein Räumer je Rutsche.")
    art = st.radio("Räumzeit", options=list(C.ART_NAMEN), key="art_regler", format_func=C.ART_NAMEN.get, help="Geometrisch verteilt (Werte 1, 2, 3, ...) oder konstant, jeweils mit Mittel r.")
    r = st.slider("Mittlere Räumzeit r (Ticks)", 16, 32, step=8, key="r_regler", help="Gilt in E1, E2 und E4. In E3 bestimmt das Paar (schnell, langsam) die Räumzeiten.")
    n_seeds = st.slider("Zufalls-Seeds live", *bounds("seeds_regler"), key="seeds_regler",
                        help="Die Live-Rechnungen nehmen die ersten n Zufalls-Seeds des Hauptlaufs (12200 bis 12207). Mehr Zufalls-Seeds: genauer, aber langsamer.")
    st.header("🧩 Zuordnung (E1, E2, E4)")
    regel = st.selectbox("Zuordnungsregel", options=list(C.REGEL_NAMEN), key="regel_regler", format_func=C.REGEL_NAMEN.get,
                         help="E1: Last, die auf die neun Lagen gelegt wird. E4: hervorgehobene Regel. Draufsicht: Regel von Ring A. Z ist eine Zufallsbelegung (Zufalls-Seed 12200).")
    zaehlgrenze = st.select_slider("Zählgrenze (E2)", options=list(C.ZAEHLGRENZEN), key="zaehlgrenze_regler", format_func=C.ZAEHLGRENZE_NAMEN.get,
                                   help="Höchstens so viele Ziele je Rutsche bei Regel G. Bei 36 Zielen und 12 Rutschen erzwingt 3 genau drei Ziele je Rutsche.")
    st.header("🗺️ Draufsicht")
    regel_b = st.selectbox("Vergleichsregel (Ring B)", options=list(C.REGEL_NAMEN), key="regel_b_regler", format_func=C.REGEL_NAMEN.get,
                           help="Die Draufsicht zeigt zwei Ringe mit denselben Ankünften, Zielen und Räumzeitströmen: Ring A mit der Zuordnungsregel oben, Ring B mit dieser Regel. Zipf-Schiefe, Kapazität und Räumzeit gelten für beide.")
    st.header("📍 Lage der Last (E1)")
    regime = st.radio("Betrieb für die Ringfahrzeit", options=list(C.REGIME_NAMEN), key="regime_regler", format_func=C.REGIME_NAMEN.get,
                      help="Regime N: Zufluss so, dass die heißeste Rutsche zu 50 % ausgelastet ist. Regime R: ρ_nom 0,5. Überlastet ist die heißeste Rutsche dann, wenn sie mehr als ein Sechstel der Pakete bekommt: bei den Zuordnungen K und P ab s = 0,4, bei Z ab 0,6, bei G und L ab 0,8.")
    strom_an = st.radio("Räumzeitstrom hängt", options=list(C.STROM_NAMEN), key="strom_regler", format_func=C.STROM_NAMEN.get,
                        help="Am Lastrang behält die Last ihre Folge von Räumzeiten, wenn sie auf eine andere Rutsche wandert. An der Nummer bekommt sie eine andere Folge: Rauschen.")
    st.header("⏱️ Gemischte Räumzeiten (E3)")
    paar = st.selectbox("Paar (schnell / langsam)", options=list(C.PAARE), key="paar_regler", format_func=lambda v: v.replace("/", " / ") + " Ticks (Mittel 24)",
                        help="Die Hälfte der Rutschen räumt schnell, die andere langsam; das Mittel ist 24 Ticks.")
    anordnung = st.radio("Hervorgehobene Anordnung", options=["A", "B"], key="anordnung_regler",
                         format_func=lambda v: "A: gerade Rutschen schnell" if v == "A" else "B: Rutschen 0 bis 5 langsam",
                         help="E3 rechnet beide Anordnungen; diese wird in der Tabelle hervorgehoben.")
    st.header("🔬 Kleiner Fall (E5)")
    q5 = st.radio("Kapazität q (kleiner Fall)", options=[1, 2], key="q5_regler", horizontal=True, help="Ring der Länge 6, zwei Rutschen auf den Plätzen 2 und 5.")
    anteil5 = st.selectbox("Anteile der beiden Rutschen", options=list(C.ANTEILE5), key="anteil5_regler", help="Anteil der Pakete, der zu Rutsche 0 und zu Rutsche 1 gehört.")

sync_query_params({k: st.session_state[k] for k in C.OPTIONEN})

# ---------------------------------------------------------------- Annahmen
with st.expander("📋 Annahmen des Modells (alle Zahlen gelten nur dafür)", expanded=True):
    st.markdown(
        """
* **Ring:** 60 Plätze, ein Ringschritt je Tick; **12 Rutschen** auf den Plätzen 5c + 2; **4 Eingabestellen** auf den Plätzen 0, 15, 30 und 45 mit gemeinsamer Warteschlange und mindestens 4 Ticks zwischen zwei Eingaben derselben Stelle.
  Die Stellen werden je Tick in der Reihenfolge 0 bis 3 bedient (Konvention des Modells).
* **Ziele:** 36 Ziele mit Zipf-Gewicht 1/(d+1)^s; jedes Ziel gehört zu genau einer Rutsche (die **Zuordnung**); Rutschen und Ziele sind unteilbar.
* **Rutschen:** Kapazität q, ein Räumer je Rutsche, Räumzeit geometrisch verteilt oder konstant mit Mittel r; ist die Rutsche voll, fährt das Paket eine Runde weiter (**Verpasser**).
* **Zufluss:** Poisson-Ankünfte je Tick. Für den Durchsatz gilt **ρ_nom = 1,2**: Ankunftsrate λ = 1,2 · 12 / r̄ mit der mittleren Räumzeit r̄ („Überlast“ ist auf diese mittlere Räumzeit bezogen). Bei gleichen Räumzeiten und beim Paar (16, 32) kommt so mehr an, als alle Rutschen zusammen räumen können, beim Paar (12, 36) weniger (0,60 gegen 0,67 Pakete je Tick). Auch dort liegt der gemessene Durchsatz in allen vorgerechneten Läufen unter der Ankunftsrate (unter 0,59); er ist dann die Kapazität unter der Zuordnung. In der Live-Rechnung (E3) kann er beim Paar (12, 36) dagegen die Ankunftsrate erreichen (etwa Regel Lr bei s = 0,6, konstanter Räumzeit und q = 4); dann begrenzt der Zufluss, nicht die Zuordnung. Messfenster Tick 4000 bis 16000 (Einschwingzeit 4000 Ticks abgetrennt).
* **Gepaarte Vergleiche:** Ankünfte, Ziele und Räumzeitströme sind in allen verglichenen Läufen dieselben; Zählungen zählen **Einstellungen**, Zellen oder Paare, nie Läufe.
* **Regeln:** G = LPT (schwerste Ziele zuerst, jedes auf die Rutsche mit der kleinsten Last) mit höchstens 3 Zielen je Rutsche; L = LPT ohne Grenze; K = die schwersten Ziele zusammen auf eine Rutsche;
  P = Last wie K, aber die Rutschen am Ring verteilt; Z = zufällige Aufteilung; Lr = LPT mit Räumzeiten (E3); Kl = schwerste Ziele auf die langsamsten Rutschen (Gegenpol, E3); Lz = L mit zufälligem Gleichstand (E3).
  LPT (Longest Processing Time) ist die Regel der Maschinenbelegung, nach der eine freie Maschine stets den längsten noch offenen Auftrag beginnt (Graham 1969, SIAM J. Appl. Math. 17(2)); hier sind die Ziele die Aufträge und die Rutschen die Maschinen.
"""
    )

# ---------------------------------------------------------------- Kernfragen
st.markdown("## ❓ Kernfragen und gemessene Verdikte")
st.caption(
    "Hauptlauf der Vorrechnung (Zufalls-Seeds 12200 bis 12207, Lage-Nachprobe 12200 bis 12231, Ringfahrzeit 12200 bis 12223). Jede Zahl steht mit Bezug und Voraussetzung im Satz; "
    "die Bestätigung auf anderen Zufalls-Seeds folgt unter den Reitern."
)
for titel, art_k, text in D.kernfragen():
    st.markdown("**%s**" % titel)
    getattr(st, art_k)(text)

# ---------------------------------------------------------------- Draufsicht
st.markdown("## 🗺️ Draufsicht")
st.caption(
    "Gezeigt werden zwei Läufe mit den Reglern der Seitenleiste (Zipf-Schiefe s = %s, Kapazität q = %d, Räumzeit %s mit Mittel %d Ticks, Überlast ρ_nom %s) und dem ersten Zufalls-Seed des Hauptlaufs (%d): "
    "die Ticks %d bis %d, also der Beginn des Messfensters. Ring A hat die Zuordnungsregel %s, Ring B die Vergleichsregel %s; beide Ringe haben dieselben Ankünfte, Ziele und Räumzeitströme (gepaart), "
    "nur die Zuordnung der Ziele zu den Rutschen ist verschieden. Die Draufsicht rechnet nichts, sie spielt das Protokoll des Laufs ab; Zähler gelten nur für diesen Ausschnitt. "
    "Die Farbe eines Pakets ist seine Zielrutsche, ein Paket mit rotem Rand ist an einer vollen Rutsche vorbeigefahren (Verpasser); die heißeste Rutsche (größte Last der Zuordnung) hat einen gestrichelten Rahmen, "
    "und die Liste unter jedem Ring zeigt den Anteil der Pakete je Rutsche. Die Regel G gilt hier mit der Zählgrenze 3." % (
        zahl(s), q, C.ART_NAMEN[art], r, zahl(C.RHO_NOM), C.LIVE_SEEDS[0], SZ.SZENE_AB, SZ.SZENE_AB + SZ.SZENE_DAUER - 1, regel, regel_b)
)
if regel == regel_b:
    st.info("Beide Ringe haben dieselbe Regel und zeigen deshalb denselben Lauf. Eine andere Vergleichsregel wählen Sie in der Seitenleiste unter „🗺️ Draufsicht“.")
with st.spinner("Rechne die Läufe für die Draufsicht ..."):
    szene_a, szene_b = _szene(regel, s, q, r, art, C.LIVE_SEEDS[0]), _szene(regel_b, s, q, r, art, C.LIVE_SEEDS[0])
st.iframe(SZ.seite([("Ring A, Regel %s" % C.REGEL_NAMEN[regel], szene_a), ("Ring B, Regel %s" % C.REGEL_NAMEN[regel_b], szene_b)], dunkles_design()), height="content")

st.markdown("---")

# ---------------------------------------------------------------- Reiter
tab1, tab2, tab3, tab4, tab5 = st.tabs(["E1 Last statt Lage", "E2 Zählgrenze", "E3 Gemischte Räumzeiten", "E4 Lastmaß als Vorhersage", "E5 Kleiner Fall"])

# ---- E1
with tab1:
    st.subheader("🔬 E1: Last statt Lage")
    st.markdown(
        "**Frage:** Hängt der Durchsatz an der **Last** der Rutschen oder an ihrer **Lage** am Ring? Dieselbe Last (Zuordnung K) wird auf neun Lagen gelegt (id, P, sieben zufällige); "
        "die Rutschen liegen dabei gleichmäßig am Ring."
    )
    st.markdown("**Gemessen (vorgerechnet):**")
    l1a = D.lage("lastrang_alle32", "L1")["zahlen"]
    zeige(ev.verdikt_lage_durchsatz("s ≥ 0,6", l1a["groesste_pct"], 9, 32, "lastrang", n_einstellungen=l1a["von"], regel="K"))
    for variante, seeds_n in (("nummer_haupt8", 8), ("nummer_alle32", 32)):
        z_ = D.lage(variante, "L1")["zahlen"]
        zeige(ev.verdikt_lage_durchsatz("s ≥ 0,6", z_["groesste_pct"], 9, seeds_n, "rutschennummer", n_einstellungen=z_["von"], regel="K"))
    nd, ng, ne = D.z("ring_N_haupt", "N1d"), D.z("ring_N_haupt", "N1g"), D.z("ring_N_haupt", "N1e")
    st.markdown("**Mittlere Ringfahrzeit, ohne überlastete Rutsche** (Regime N, 24 Zufalls-Seeds, 12 Einstellungen):")
    zeige(ev.verdikt_lage_ring("s ≥ 0,6", nd["median_spanne_pct"], ne["groesste_pct"], "N", nd["nachweisbar"], nd["von"], rang=(ng["spearman_ge_09"], ng["von"]), im_median=True))
    st.markdown("**Bei Überlast** der heißesten Rutsche (Regime R, ρ_nom 0,5, Zuordnung K; je 6 Einstellungen mit s ≥ 0,6):")
    nul_r = D.z("ring_R_haupt", "zusatz_spanne_s0_median_pct")["groesste_pct"]
    for titel_r, nr_r in (("Konstante Räumzeit", "N1b"), ("Geometrische Räumzeit", "N1c")):
        a_r = D.z("ring_R_haupt", nr_r)
        st.caption(titel_r)
        zeige(ev.verdikt_lage_ring("s ≥ 0,6", a_r["median_spanne_pct"], nul_r, "R", a_r["nachweisbar"], a_r["von"], im_median=True))
    st.markdown("**Live mit Ihren Einstellungen** (Regel, Räumzeitstrom und Betrieb aus der Seitenleiste):")
    args1 = (s, regel, q, r, art, regime, strom_an, n_seeds)

    def zeichne1(e):
        c1, c2 = st.columns(2)
        with c1:
            st.caption("Durchsatz je Lage (ρ_nom 1,2)")
            st.plotly_chart(build_lage_balken(e["x_mittel"], "Durchsatz (Räumungen je Tick)"), width="stretch", key="e1_x")
        with c2:
            st.caption("Mittlere Ringfahrzeit je Lage (%s)" % C.REGIME_NAMEN[regime])
            st.plotly_chart(build_lage_balken(e["ring_mittel"], "Ringfahrzeit (Ticks)", C.COLOR_B), width="stretch", key="e1_ring")
        zeige(ev.verdikt_lage_durchsatz(s, e["abweichung_pct"], e["lagen"], e["n_seeds"], strom_an, regel=regel))
        null = D.z("ring_%s_haupt" % regime, "N1e")["groesste_pct"] if regime == "N" else nul_r
        rang = None if e["rang"] != e["rang"] else (1 if e["rang"] >= 0.9 else 0, 1)
        zeige(RH.verdikt_ring_live(s, e, regime, r, null, rang=rang))
        st.caption("Fahrstreckenmaß ab Stelle 0 je Lage: %s Ticks (Rangkorrelation mit der Ringfahrzeit: %s)." % (
            " / ".join(zahl(v, 0) for v in e["fahrstrecke"]), "nicht definiert" if e["rang"] != e["rang"] else zahl(e["rang"], 2)))

    live_block("lage", "Neun Lagen live rechnen", args1, _lage, zeichne1, "etwa %d bis %d Sekunden" % (max(1, n_seeds // 2), max(2, n_seeds)))
    st.info(
        "**Falle:** Hängt der Zufallsstrom der Räumzeit an der Rutschennummer statt an der Last, bekommt die Last beim Umlagern eine andere Folge, und Rauschen sieht wie ein Lage-Effekt aus "
        "(Regler „Räumzeitstrom hängt“). **Grenzen:** Gemessen ist die Lage der **Last** auf gleichmäßig am Ring verteilten Rutschen; die Lage der Rutschen selbst (ungleiche Abstände, Nähe zu einer Eingabestelle) "
        "ist nicht gemessen. Vermutung, nicht geprüft: Die Ringfahrzeit-Spanne könnte an der Konvention hängen, die Eingabestellen in der Reihenfolge 0 bis 3 zu bedienen (die Reihenfolge wurde nicht variiert)."
    )

# ---- E2
with tab2:
    st.subheader("🔬 E2: Zählgrenze")
    st.markdown("**Frage:** Was kostet die Grenze „höchstens drei Ziele je Rutsche“ gegen keine Grenze, und erklärt sie, warum die klumpende Zuordnung K so weit zurückliegt?")
    st.markdown("**Gemessen (vorgerechnet, Median über je 4 Einstellungen, 8 Zufalls-Seeds):**")
    je_s = D.zaehlgrenze_je_s("haupt")
    st.plotly_chart(build_verlust({komma(float(k)): (v["v3"], v["v4"]) for k, v in je_s.items() if k in ("0.0", "0.2", "0.4", "0.6", "0.8", "1.0")}), width="stretch", key="e2_verlust")
    for titel_k, art_k, text_k in D.kernfragen():
        if titel_k.startswith("Zählgrenze") or titel_k == "K gegen G und L":
            getattr(st, art_k)(text_k)
    st.markdown("**Anteile je Rutsche** bei s = %s (keine Simulation; Regel G mit der gewählten Grenze, K und L zum Vergleich):" % zahl(s))
    anteile = L.anteile_je_rutsche(s, C.ZAEHLGRENZEN[zaehlgrenze])
    st.plotly_chart(build_anteile(anteile), width="stretch", key="e2_anteile")
    st.caption("Größter Rutschenanteil m_max: G (%s) %s %%, K %s %%, L %s %% (gleichmäßig wären 8,3 %%)." % (
        C.ZAEHLGRENZE_NAMEN[zaehlgrenze], zahl(100 * max(anteile["G"])), zahl(100 * max(anteile["K"])), zahl(100 * max(anteile["L"]))))
    st.markdown("**Live mit Ihren Einstellungen:**")
    args2 = (s, q, r, art, n_seeds)

    def zeichne2(e):
        st.dataframe([{"Zählgrenze": C.ZAEHLGRENZE_NAMEN[k], "Durchsatz": round(e["X"][k], 4), "m_max (%)": round(100 * e["m_max"][k], 1),
                       "Verlust gegen keine Grenze (%)": round(100 * ev.abstand(e["X"]["inf"], e["X"][k]), 1)} for k in ("3", "4", "6", "inf")], hide_index=True)
        zeige(ev.verdikt_zaehlgrenze(s, e["verlust3_pct"], e["verlust4_pct"], 1, e["n_seeds"]))
        zeige(ev.verdikt_k_abstand(e["k_unter_g_pct"], e["k_unter_l_pct"], 1, 1 if e["k_unter_l_pct"] > e["k_unter_g_pct"] else 0))
        st.caption("Stromtrennung: %d Abweichungen im Hash von Ankünften und Zielfolge über die vier Grenzen." % e["hash_abweichungen"])

    live_block("zaehlgrenze", "Zählgrenzen live rechnen", args2, _zaehlgrenze, zeichne2, "etwa 1 bis %d Sekunden" % max(2, n_seeds // 2))
    st.info(
        "**Falle:** Bei 36 Zielen und 12 Rutschen heißt „Grenze 3“ **genau drei** Ziele je Rutsche (12 · 3 = 36); „gleichmäßig verteilt“ ist nicht „gleichverteilt“. **Grenzen:** Bei s ≤ 0,2 kostet die Grenze nichts "
        "(G gibt mit jeder der vier Grenzen dieselbe Zuordnung), bei s = 1,0 begrenzt das schwerste Ziel jede Zuordnung. Über q ist nichts gesagt; „Z unter G“ ist eine Zufallsgröße (siehe „Nicht bestätigt“)."
    )

# ---- E3
with tab3:
    st.subheader("🔬 E3: Gemischte Räumzeiten")
    st.markdown("**Frage:** Wenn die Hälfte der Rutschen langsamer räumt, ist „gleich viel Last“ dann noch die richtige Regel? Verglichen werden L (lastblind, Gleichstand nach Rutschennummer) und Lr (r-bewusst).")
    zr = D.z("gemischt_haupt", "R1")
    zeige(ev.verdikt_gemischt(zr["anordnung_a_pct"], zr["anordnung_b_pct"], zr["lz_pct"], zr["zellen"], D.n_seeds("raster_gemischt_haupt")))
    r3 = D.z("gemischt_haupt", "R3")
    st.caption("Gleichstandsfalle: Vertauscht man, welche Rutschen langsam sind (A gegen B), fällt der Durchsatz von L in %d von %d Grund-Einstellungen mit s ≥ 0,6 auf höchstens das 0,97-fache (Abfall %s bis %s %%); "
               "Lr ändert sich dabei höchstens um 3 %% (%d von %d). Mit zufälligem Gleichstand schrumpft der Unterschied zwischen A und B nur teilweise." % (
                   r3["l_b_le_097_l_a"], r3["von"], zahl(r3["abfall_min_max_pct"][0]), zahl(r3["abfall_min_max_pct"][1]), D.z("gemischt_haupt", "R4")["lr_a_b_innerhalb_3pct"], r3["von"]))
    st.markdown("**Live mit Ihren Einstellungen** (Paar %s, beide Anordnungen):" % paar.replace("/", " / "))
    args3 = (s, C.PAARE[paar], q, art, n_seeds)

    def zeichne3(e):
        st.plotly_chart(build_gemischt({"A": e["A"]["X"], "B": e["B"]["X"]}), width="stretch", key="e3_x")
        eh = e[anordnung]
        st.dataframe([{"Regel": k, "Durchsatz": round(eh["X"][k], 4), "u_max (Ticks je Paket)": round(eh["umax"][k], 2), "unter Lr (%)": round(100 * ev.abstand(eh["X"]["Lr"], eh["X"][k]), 1)}
                      for k in ("G", "L", "Lr", "Kl", "Lz")], hide_index=True)
        st.caption("Anordnung %s hervorgehoben; untere Schranke u* = %s Ticks je Paket (kleiner kann die größte Auslastung bei keiner Zuordnung werden)." % (anordnung, zahl(eh["u_stern"], 2)))
        zeige(ev.verdikt_gemischt(e["A"]["l_unter_lr_pct"], e["B"]["l_unter_lr_pct"], 0.5 * (e["A"]["lz_unter_lr_pct"] + e["B"]["lz_unter_lr_pct"]), 1, e["n_seeds"]))

    live_block("gemischt", "Gemischte Räumzeiten live rechnen", args3, _gemischt, zeichne3, "etwa %d bis %d Sekunden" % (max(1, n_seeds // 2), max(2, n_seeds)))
    st.info(
        "**Falle:** Die r-blinde Regel L bricht Gleichstände nach der Rutschennummer; liegen die langsamen Rutschen bei den kleinen Nummern, trifft das schwerste Ziel eine langsame Rutsche. "
        "Das ist keine Eigenschaft des Umnummerierens, sondern der Gleichstandsregel. **Grenzen:** Der Abstand folgt zum Teil schon aus der Arithmetik (Auslastung = Anteil mal Räumzeit; nicht getrennt gemessen) und hängt am gewählten "
        "Verhältnis der Räumzeiten (Faktor 2 bis 3). Lr erreicht die untere Schranke nur in %d von %d Zellen (Vermutung, nicht geprüft: weil Ziele unteilbar sind)." % (
            D.z("gemischt_haupt", "A7_lr_auf_unterer_schranke")["zellen"], D.z("gemischt_haupt", "A7_lr_auf_unterer_schranke")["von"])
    )

# ---- E4
with tab4:
    st.subheader("🔬 E4: Lastmaß als Vorhersage")
    st.markdown("**Frage:** Sagt das Lastmaß (größter Anteil mal Räumzeit) den Durchsatz voraus, ohne zu simulieren?")
    v1, v3 = D.z("regeln_haupt", "V1"), D.z("regeln_haupt", "V3")
    zeige(ev.verdikt_vorhersage(v1["median"], v1["im_band"], v1["von"]))
    zeige(ev.verdikt_vorhersage_flach(v3["median"], v3["unter_085"], v3["von"]))
    st.plotly_chart(build_vorhersage(D.z("regeln_haupt", "X_durch_Xvor_je_s_G_K_Z_P_L")), width="stretch", key="e4_je_s")
    st.caption("Median über je 4 Einstellungen (Hauptlauf, 8 Zufalls-Seeds, ρ_nom 1,2), Band 0,85 bis 1,05 gestrichelt. Bei s ≥ 0,6 ist die heißeste Rutsche gesättigt, das Ergebnis folgt dort zum großen Teil aus der Definition "
               "des Engpasses; bei s = 0 liegt das Verhältnis um 0,85 (Lesart, nicht gemessen: der Ring begrenzt), bei s = 0,4 liegt es bei L unter 1 und bei den anderen Regeln nahe 1 (Lesart, nicht gemessen: Ring und Rutsche begrenzen zugleich).")
    st.markdown("**Live mit Ihren Einstellungen** (alle fünf Regeln, hervorgehoben: %s):" % regel)
    args4 = (s, q, r, art, n_seeds)

    def zeichne4(e):
        c1, c2, c3 = st.columns(3)
        c1.metric("Gemessener Durchsatz (Regel %s)" % regel, "%s" % zahl(e["X"][regel], 4))
        c2.metric("Vorhersage X_vor", "%s" % zahl(e["X_vor"][regel], 4))
        c3.metric("Verhältnis", zahl(e["verhaeltnis"][regel], 2), delta=zahl(e["verhaeltnis"][regel] - 1, 2) + " gegen 1", delta_color="off")
        st.dataframe([{"Regel": k, "Durchsatz": round(e["X"][k], 4), "Vorhersage": round(e["X_vor"][k], 4), "Verhältnis": round(e["verhaeltnis"][k], 2)} for k in e["X"]], hide_index=True)
        ratios = list(e["verhaeltnis"].values())
        im_band = sum(ev.BAND_VORHERSAGE[0] <= v <= ev.BAND_VORHERSAGE[1] for v in ratios)
        zeige(ev.verdikt_vorhersage(ev.median(ratios), im_band, len(ratios), "s = %s" % zahl(s)))
        st.caption("Hinweis zur gewählten Regel: %s." % L.bindet(e["verhaeltnis"][regel], s))

    live_block("vorhersage", "Vorhersage live prüfen", args4, _vorhersage, zeichne4, "etwa 1 bis %d Sekunden" % max(2, n_seeds // 2))
    st.info(
        "**Falle:** Die Formel gilt nur, wo **eine** Rutsche begrenzt. Bei s = 0 liegt das Verhältnis um 0,85 (Lesart, nicht gemessen: der Ring begrenzt), bei s = 0,4 bei L unter 1 (Lesart, nicht gemessen: Ring und Rutsche begrenzen zugleich). **Grenzen:** Der Test bei ρ_nom 1,2 ist teilweise zirkulär "
        "(gesättigte Rutsche); Werte über 1 deuten wir (nicht geprüft) als Wirkung des tatsächlich gezogenen Zielanteils der heißesten Rutsche. Die Formel enthält q nicht; der Einfluss von q ist nicht einzeln gemessen."
    )

# ---- E5
with tab5:
    st.subheader("🔬 E5: Kleiner Fall von Hand und exakt")
    st.markdown(
        "**Frage:** Was zeigt der kleinste Fall (Ring der Länge 6, Rutschen auf den Plätzen 2 und 5, eine Eingabestelle, Räumzeit 3), den man von Hand nachrechnen kann? "
        "Acht Pakete mit den Zielen a a b d c b a c und den Gewichten 0,4 / 0,3 / 0,2 / 0,1; G legt a und d auf Rutsche 0 und b und c auf Rutsche 1, K legt a und b auf Rutsche 0."
    )
    sp = _spur()
    for regel_t in ("G", "K"):
        st.markdown("**Regel %s** (Tick-Tabelle, q = 1):" % regel_t)
        e_ = sp[regel_t]
        st.dataframe([{"Paket": i + 1, "Ziel": L.ZIELE_HANDBEISPIEL[i], "Rutsche": e_["rutsche"][i], "Eingabe": e_["eingabe"][i], "Entnahme": e_["entnahme"][i], "Verladung": e_["verladung"][i],
                       "Verpasser": e_["verpasser"][i]} for i in range(8)], hide_index=True)
    st.info(
        "**Maßfalle (Gleichzeitigkeit prüfen):** Die letzte Verladung ist bei G und K gleich (%d). Die Zahl der Verpasser (%d gegen %d) und die Summe der Verladezeitpunkte (%d gegen %d) unterscheiden sich: "
        "ein einzelnes Maß verdeckt den Unterschied (acht Pakete im endlichen Stapel)." % (
            sp["G"]["letzte_verladung"], sp["G"]["verpasser_summe"], sp["K"]["verpasser_summe"], sp["G"]["verladung_summe"], sp["K"]["verladung_summe"])
    )
    st.markdown("**Exakter Durchsatz der Markow-Kette** (stationär, Räumzeit geometrisch mit Mittel 3, eine gesättigte Stelle), q = %d:" % q5)
    ant = C.ANTEILE5[anteil5]
    ek = _kette(q5, ant)
    werte = {name: _kette(q5, a)["X"] for name, a in C.ANTEILE5.items()}
    st.plotly_chart(build_exakt(werte), width="stretch", key="e5_exakt")
    st.metric("Exakter Durchsatz bei Anteilen %s" % anteil5, zahl(ek["X"], 6), help="%d Zustände der Kette, größter Restfehler der stationären Gleichung %.1e" % (ek["zustaende"], ek["rest"]))
    zeige(ev.verdikt_exakt(werte["0,5 / 0,5"], werte["0,7 / 0,3"], q5))
    st.caption("Die Anteile 0,7 / 0,3 und 0,3 / 0,7 geben denselben Durchsatz (auf 1e-12): im kleinen Fall zählt die Last, nicht ihre Lage.")
    x3 = D.z("exakt", "X3")
    st.caption("Kette gegen Simulation (je Fall %d paarweise verschiedene Zufalls-Seeds, 60 000 Ticks): Abstand %s %% (Fall q = 1) und %s %% (Fall q = 2), z = %s und %s." % (
        x3["fall1"]["n"], zahl(x3["fall1"]["abstand_pct"], 3), zahl(x3["fall2"]["abstand_pct"], 3), zahl(x3["fall1"]["z"], 2), zahl(x3["fall2"]["z"], 2)))
    st.info(
        "**Grenzen:** Die exakte Aussage gilt für diesen kleinen Fall (eine gesättigte Stelle, Ring der Länge 6, zwei Rutschen, q = 1 und 2; für drei Rutschen nur q = 1). Ein Beweis für den Ring mit 60 Plätzen ist das nicht."
    )

st.markdown("---")

# ---------------------------------------------------------------- Bestätigung
st.markdown("## ✅ Bestätigung auf frischen Zufalls-Seeds")
st.markdown(
    "Jede Hypothese wurde auf dem **Hauptlauf** (Zufalls-Seeds 12200 bis 12207; Ringfahrzeit 12200 bis 12223; Lage 8 Zufalls-Seeds) und auf einer **Bestätigung** mit anderen Zufalls-Seeds "
    "(12210 bis 12217; Ringfahrzeit 12224 bis 12247) gerechnet. Die Schwellen standen vorab fest (`BAU_HYPOTHESEN.md`); das Urteil heißt „erfüllt“, „knapp erfüllt“ (Zählung genau auf der Schwelle) oder „verfehlt“. "
    "Zähleinheit: Einstellungen, Zellen oder Paare, nicht Läufe."
)
st.dataframe(
    [{"Nr": row["nr"], "Aussage": row["aussage"], "Hauptlauf": row["haupt"], "Bestätigung": row["best"], "Urteil Hauptlauf": row["urteil_haupt"], "Urteil Bestätigung": row["urteil_best"]} for row in D.bestaetigung()],
    hide_index=True,
)
k1 = D.z("abschalt", "K1")
st.markdown(
    "**Abschaltprüfung** (Baustein aus gleich Vorgänger): %d Vergleiche, %d Abweichungen. Je Baustein (Zählgrenze 3 gleich unabhängiger LPT mit 3, Zählgrenze ∞ gleich L, Lage id gleich K, Lr mit gleichen Räumzeiten gleich L) "
    "und Prüfart (Zuordnungstabelle, Zeitstempel eines Laufs, Hash der Ströme): 24 beziehungsweise 48 Vergleiche, jeweils 0 Abweichungen. Negativkontrolle: Grenze 4 unterscheidet sich von Grenze 3 in %d von 24 Einstellungen." % (
        k1["vergleiche"], k1["abweichungen"], D.z("zaehlgrenze_haupt", "Z4")["z4_verschieden_von_z3"])
)

# ---------------------------------------------------------------- Nicht bestätigt
st.markdown("## ⚠️ Nicht bestätigt")
st.markdown("Diese Erwartungen aus der Vormessung sind im Bau **nicht** eingetreten oder liegen ohne Spielraum auf der Schwelle; sie stehen hier, weil sie die Aussagen oben begrenzen:")
for nr, text in D.nicht_bestaetigt():
    st.warning("**%s:** %s" % (nr, text))
st.markdown(
    "**Regel Z:** Zufallsbelegung; ein weiteres Stück der Linie nutzt andere Zufallsströme, Tabellen und Zahlen zu Z sind dort nicht Zufalls-Seed für Zufalls-Seed gleich; "
    "G, K, L und P sind gleich (getestet, solange dessen Ordner neben diesem liegt)."
)

# ---------------------------------------------------------------- Formeln
with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/welche-rutsche-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind die Zuordnung der Ziele zu den Rutschen und die mittleren Räumzeiten; gesucht ist, wie viele Pakete der Ring je Tick höchstens schaffen kann. Die Formeln unten sind eine Skizze dafür, kein vollständiges Modell des Ringsorters.

| Symbol | Bedeutung |
|---|---|
| $C$, $c$ | Zahl der Rutschen, eine Rutsche |
| $m_c$, $m_{\max}$ | Anteil der Pakete, die zu Rutsche $c$ gehören; der größte dieser Anteile |
| $r_c$, $r$ | mittlere Räumzeit der Rutsche $c$ in Ticks; bei gleichen Räumzeiten $r$ |
| $\lambda$ | Ankunftsrate in Paketen je Tick |
| $w_{\max}$ | Anteil des häufigsten Ziels |
| $u_{\max}$ | Lastmaß: größtes Produkt aus Anteil und Räumzeit einer Rutsche, in Ticks je Paket |
| $X_{\mathrm{vor}}$ | vorhergesagte Obergrenze des Durchsatzes |
| $u^{*}$ | Wert, unter den die größte Auslastung bei keiner Zuordnung fallen kann |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/welche-rutsche-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        "**Lesehilfe.** Gegeben sind die Zuordnung der 36 Ziele zu den 12 Rutschen und die mittleren Räumzeiten; gesucht ist der Durchsatz im Messfenster. Die drei Formeln unten sind das, womit die App "
        "ohne Simulation rechnet; sie sind **kein vollständiges Modell** des Ringsorters (das steht als Ablauf je Tick in `KERN.md`)."
    )
    st.markdown(
        "| Symbol | Bedeutung |\n|---|---|\n| $C$ | Zahl der Rutschen (12) |\n| $m_c$ | Anteil der Pakete, die zu Rutsche $c$ gehören (Summe der Zielgewichte der Rutsche) |\n"
        "| $r_c$, $r$ | mittlere Räumzeit der Rutsche $c$ in Ticks, bei gleichen Räumzeiten $r$ |\n| $\\lambda$ | Ankunftsrate (Pakete je Tick) |\n| $w_{\\max}$ | Gewicht des häufigsten Ziels |"
    )
    st.markdown("Lastmaß (größte Auslastung einer Rutsche, Ticks je Paket):")
    st.latex(r"u_{\max} = \max_{c}\; m_c \, r_c")
    st.markdown("Vorhersage des Durchsatzes bei gleichen Räumzeiten (Ankünfte, Rutschenkapazität, Auslastungsgrenze der heißesten Rutsche):")
    st.latex(r"X_{\mathrm{vor}} = \min\!\Big(\lambda,\; \frac{C}{r},\; \frac{1}{m_{\max}\, r}\Big)")
    st.markdown("Untere Schranke der größten Auslastung bei gemischten Räumzeiten (Last teilbar angenommen):")
    st.latex(r"u^{*} = \max\!\Big(\frac{1}{\sum_{c} 1/r_c},\; w_{\max}\, \min_c r_c\Big)")
    st.markdown("Abstände sind immer relativ zur besseren Regel: „A liegt $x$ unter B“ heißt $x = (X_B - X_A)/X_B$.")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
