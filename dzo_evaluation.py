"""Kennzahlen, Zählungen und Verdikte als reine Funktionen (Eingabe: Zahlen, keine Zufalls-Seeds; Ausgabe: (Art, Text), die App ruft `getattr(st, Art)(Text)`).

Verdikte nennen Zahl, Zähleinheit und Voraussetzung im selben Satz; die Schwellen stehen als Konstanten hier und werden in `tests/test_verdicts.py` an den Grenzen
geprüft. Alle Zahlen im Text kommen aus den Argumenten, keine Zahl ist hier fest eingetragen, außer den Schwellen der Art."""

import math

from dzo_zufall import ZWECK_RASTER, strom

S_WERTE = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
PAARE = ((16, 32), (12, 36))
RASTER_SEED = 12250
SCHWELLE_LAGE_DURCHSATZ_PCT = 2.0      # größte Abweichung des Durchsatzes über die Lagen, inklusive
SCHWELLE_RING_SPANNE_PCT = 20.0        # Spanne der Ringfahrzeit (Regime N), inklusive
SCHWELLE_ZAEHLGRENZE_PCT = 5.0         # Verlust der Zählgrenze, inklusive: ab hier „kostet“
SCHWELLE_VORHERSAGE_ANTEIL = 0.8       # Anteil der Paare im Band, inklusive
BAND_VORHERSAGE = (0.85, 1.05)         # inklusive
NACHWEIS_SE = 4.0                      # „nachweisbar“: gepaarter Unterschied mindestens so viele Standardfehler


# ---------------------------------------------------------------- Statistik
def mittel_se(x):
    """Mittel und Standardfehler des Mittels (Stichprobe, n - 1); bei einem Wert Standardfehler 0."""
    x = [float(v) for v in x]
    n = len(x)
    m = sum(x) / n
    if n < 2:
        return m, 0.0
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1) / n)


def median(x):
    s = sorted(float(v) for v in x)
    n = len(s)
    if n == 0:
        raise ValueError("leere Liste")
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def abstand(gut, schlecht):
    """Abstand von `schlecht` unter `gut` in Anteilen von `gut`: (gut - schlecht) / gut; bei gut = 0 gibt es nichts zu vergleichen (0)."""
    return 0.0 if gut == 0 else (gut - schlecht) / gut


def spanne(x):
    """(Maximum - Minimum) / Mittel; bei Mittel 0: 0."""
    m = sum(x) / len(x)
    return 0.0 if m == 0 else (max(x) - min(x)) / m


def raenge(x):
    """Ränge (1 = kleinster), Gleichstände bekommen den mittleren Rang."""
    idx = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and x[idx[j + 1]] == x[idx[i]]:
            j += 1
        for t in range(i, j + 1):
            r[idx[t]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return r


def spearman(a, b):
    """Rangkorrelation; nan, wenn eine Reihe konstant ist."""
    ra, rb = raenge(a), raenge(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    sa = math.sqrt(sum((v - ma) ** 2 for v in ra))
    sb = math.sqrt(sum((v - mb) ** 2 for v in rb))
    if sa == 0 or sb == 0:
        return float("nan")
    return sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / (sa * sb)


def nachweisbar(d):
    """Gepaarte Differenzen d (je Zufalls-Seed): Betrag des Mittels mindestens NACHWEIS_SE Standardfehler (Standardfehler 0: nachweisbar nur bei Mittel ungleich 0)."""
    m, se = mittel_se(d)
    return (m != 0) if se == 0 else abs(m) / se >= NACHWEIS_SE


def zaehlung(k, m, einheit):
    """„k von m Einheiten“ als Text (Zählungen stehen immer mit ihrer Zähleinheit)."""
    return "%d von %d %s" % (k, m, einheit)


def zahl(x, stellen=1):
    """Zahl mit Dezimalkomma."""
    text = "%.*f" % (stellen, x)
    if float(text) == 0:
        text = text.lstrip("-")          # kein „-0,0“
    return text.replace(".", ",")


def lastmass_aus_laeufen(gezaehlt, C=12):
    """Zweiter Weg zum Lastmaß (ohne `anteile`): größter gemessener Anteil einer Rutsche an den Paketen eines Laufs; `gezaehlt` = Zahl der Pakete je Rutsche."""
    n = sum(gezaehlt)
    return max(gezaehlt) / n if n else 0.0


# ---------------------------------------------------------------- Raster
def raster_a(raster_seed=RASTER_SEED):
    """24 Einstellungen ohne Doppelplätze: je s vier mit q = 1, 2, 3, 4 je einmal, zweimal geo und zweimal det, r zufällig aus 16, 24, 32."""
    rng = strom(raster_seed, ZWECK_RASTER, 0)
    out = []
    for s in S_WERTE:
        qs = [1, 2, 3, 4]
        arts = ["geo", "geo", "det", "det"]
        rng.shuffle(qs)
        rng.shuffle(arts)
        for q, art in zip(qs, arts):
            out.append({"s": s, "q": q, "art": art, "r": (16, 24, 32)[rng.below(3)]})
    return out


def raster_b(raster_seed=RASTER_SEED):
    """12 Grund-Einstellungen (je s zwei Paare (16, 32) und (12, 36), q und Art zufällig, Mittel 24)."""
    rng = strom(raster_seed, ZWECK_RASTER, 1)
    return [{"s": s, "paar": paar, "q": 1 + rng.below(4), "art": ("geo", "det")[rng.below(2)], "r": 24} for s in S_WERTE for paar in PAARE]


def r_vektor(paar, anordnung, C=12):
    """Räumzeiten je Rutsche: Anordnung A gerade Rutschen schnell, Anordnung B die Rutschen 0 bis C/2 - 1 langsam."""
    schnell, langsam = paar
    if anordnung == "A":
        return [schnell if c % 2 == 0 else langsam for c in range(C)]
    if anordnung == "B":
        return [langsam if c < C // 2 else schnell for c in range(C)]
    raise ValueError(anordnung)


# ---------------------------------------------------------------- Verdikte
def s_text(s):
    """„s = 0,6“ aus einer Zahl; ein Text (etwa „s ≥ 0,6“) wird unverändert übernommen."""
    return s if isinstance(s, str) else "s = %s" % zahl(s)


def verdikt_lage_durchsatz(s, abw_pct, n_lagen, n_seeds, strom_an="lastrang", n_einstellungen=None, regel=None):
    """Durchsatz über die Lagen derselben Last: Schwelle SCHWELLE_LAGE_DURCHSATZ_PCT inklusive; hängt der Räumzeitstrom an der Rutschennummer, ist Rauschen kein Lage-Effekt."""
    wo = "" if n_einstellungen is None else " in %d Einstellungen" % n_einstellungen
    last = "Last" if regel is None else "Last (Regel %s)" % regel
    kopf = "Bei %s weichen %d Lagen derselben %s%s im Durchsatz höchstens %s %% voneinander ab (%d Zufalls-Seeds, " % (s_text(s), n_lagen, last, wo, zahl(abw_pct, 2 if abw_pct < 1 else 1), n_seeds)
    if strom_an != "lastrang":
        return "info", kopf + "Räumzeitstrom an der Rutschennummer: die Abweichung ist Zufallsrauschen der Ströme, kein Lage-Effekt; mit dem Strom am Lastrang ist sie kleiner)."
    if abw_pct <= SCHWELLE_LAGE_DURCHSATZ_PCT:
        return "success", kopf + "gepaarte Zufallsströme, Räumzeitstrom je Lastrang): Der Durchsatz hängt dann an der Last, nicht an ihrer Lage (für Rutschen, die gleichmäßig am Ring verteilt sind; hängt der Strom an der Rutschennummer, ist die Abweichung größer, siehe „Nicht bestätigt“)."
    return "warning", kopf + "gepaarte Zufallsströme): mehr als %s %%, Lage-Effekt und Rauschen sind hier nicht getrennt." % zahl(SCHWELLE_LAGE_DURCHSATZ_PCT, 0)


def verdikt_lage_ring(s, spanne_pct, null_pct, regime, n_nachweisbar, n_einstellungen, rang=None, einheit="Einstellungen", im_median=False):
    """Mittlere Ringfahrzeit über die 9 Lagen. Regime 'N': heißeste Rutsche zu 50 % ausgelastet, 'R': ρ_nom 0,5 (heißeste Rutsche überlastet).
    Bei s = 0 ist die Spanne die Null (Rauschen). `null_pct`: größte Spanne bei s = 0. `rang` = (k, m): Rangkorrelation Fahrstreckenmaß gegen Ringfahrzeit ≥ 0,9 in k von m Einstellungen."""
    if s == 0:
        return "info", "Bei s = 0 (alle Rutschen gleich belastet) schwankt die mittlere Ringfahrzeit über die 9 Lagen um %s %%: das ist die Null des Rauschens." % zahl(spanne_pct)
    zaehl = zaehlung(n_nachweisbar, n_einstellungen, einheit)
    med = "im Median " if im_median else ""
    if regime == "N":
        fahrt = "" if rang is None else " (Rangkorrelation mit dem Fahrstreckenmaß mindestens 0,9 in %s)" % zaehlung(rang[0], rang[1], einheit)
        if spanne_pct >= SCHWELLE_RING_SPANNE_PCT:
            return "success", ("Ohne überlastete Rutsche schwankt die mittlere Ringfahrzeit über die 9 Lagen %sum %s %% (Null bei s = 0: höchstens %s %%; nachweisbar in %s): im Modell "
                               "vereinbar mit der Fahrstrecke ab Stelle 0%s; der Mechanismus „Stelle 0 wird zuerst bedient“ ist ungeprüft (N1f verfehlt), eine Konvention des Modells." % (med, zahl(spanne_pct), zahl(null_pct), zaehl, fahrt))
        return "info", "Ohne überlastete Rutsche beträgt die Spanne der mittleren Ringfahrzeit %snur %s %% (Null bei s = 0: höchstens %s %%; nachweisbar in %s)." % (med, zahl(spanne_pct), zahl(null_pct), zaehl)
    return "info", ("Bei Überlast der heißesten Rutsche (ρ_nom 0,5) beträgt die Spanne der mittleren Ringfahrzeit %s%s %% (Null bei s = 0: höchstens %s %%); nachweisbar in %s: "
                    "der Effekt ist in diesem Betrieb klein und nicht durchgängig nachweisbar." % (med, zahl(spanne_pct), zahl(null_pct), zaehl))


def verdikt_zaehlgrenze(s, verlust3_pct, verlust4_pct, n_einstellungen, n_seeds):
    """Verlust der Zählgrenze 3 gegen keine Grenze (Median über Einstellungen, bei einer Einstellung diese); ab SCHWELLE_ZAEHLGRENZE_PCT (inklusive) „kostet“."""
    wer = "diese Einstellung" if n_einstellungen == 1 else "Median über %d Einstellungen" % n_einstellungen
    basis = "Bei %s (%s, %d Zufalls-Seeds)" % (s_text(s), wer, n_seeds)
    if verlust3_pct >= SCHWELLE_ZAEHLGRENZE_PCT:
        return "warning", "%s kostet die Grenze von 3 Zielen je Rutsche %s %% Durchsatz gegen keine Grenze; die Grenze von 4 kostet %s %%." % (basis, zahl(verlust3_pct), zahl(verlust4_pct))
    return "info", "%s kostet die Grenze von 3 Zielen je Rutsche %s %% Durchsatz gegen keine Grenze (unter %s %%); die Grenze von 4 kostet %s %%." % (
        basis, zahl(verlust3_pct), zahl(SCHWELLE_ZAEHLGRENZE_PCT, 0), zahl(verlust4_pct))


def verdikt_k_abstand(k_g_pct, k_l_pct, n_einstellungen, n_groesser):
    """Abstand der klumpenden Zuordnung K unter G (mit Zählgrenze 3) und unter L (ohne). Ist er gegen L nicht größer, erklärt die Grenze ihn."""
    zaehl = zaehlung(n_groesser, n_einstellungen, "Einstellungen" if n_einstellungen != 1 else "Einstellung")
    wer = "im Median " if n_einstellungen != 1 else ""
    kopf = "K liegt %s%s %% unter G (Zählgrenze 3, bezogen auf G) und %s %% unter L (ohne Zählgrenze, bezogen auf L); gegen L ist der Abstand größer in %s" % (wer, zahl(k_g_pct), zahl(k_l_pct), zaehl)
    if k_l_pct > k_g_pct:
        return "info", kopf + ": Die Zählgrenze erklärt den Abstand von K nicht."
    return "warning", kopf + ": Hier erklärt die Zählgrenze einen Teil des Abstands."


def verdikt_gemischt(a_pct, b_pct, lz_pct, n_zellen, n_seeds):
    """Lastblinde Regel L unter der r-bewussten Lr, getrennt nach Anordnung (feste Gleichstandsregel nach Rutschennummer) und mit zufälligem Gleichstand."""
    wer = "im Median " if n_zellen != 1 else ""
    ort = "Anordnungen A und B je %d Zellen, zufälliger Gleichstand %d Zellen" % (n_zellen // 2, n_zellen) if n_zellen != 1 else "diese Einstellung"
    return "info", ("Bei gemischten Räumzeiten liegt die lastblinde Regel L bei Gleichstand nach Rutschennummer %s%s %% (Anordnung A) bzw. %s %% (Anordnung B) unter der "
                    "r-bewussten Lr, bei zufälligem Gleichstand %s %% (%s, %d Zufalls-Seeds)." % (wer, zahl(a_pct), zahl(b_pct), zahl(lz_pct), ort, n_seeds))


def verdikt_vorhersage(median_verhaeltnis, n_band, n_paare, s_bereich="s ≥ 0,6"):
    """Lastmaß als Vorhersage des Durchsatzes: Anteil der Paare (Einstellung, Regel) im Band BAND_VORHERSAGE, Schwelle SCHWELLE_VORHERSAGE_ANTEIL inklusive."""
    kopf = "Bei ρ_nom 1,2 (Überlast, heißeste Rutsche gesättigt) und %s liegt der gemessene Durchsatz im Median bei %s × Vorhersage (%s im Band %s bis %s; die Paare sind keine unabhängigen Fälle)" % (
        s_bereich, zahl(median_verhaeltnis, 2), zaehlung(n_band, n_paare, "Paaren"), zahl(BAND_VORHERSAGE[0], 2), zahl(BAND_VORHERSAGE[1], 2))
    if n_paare > 0 and n_band / n_paare >= SCHWELLE_VORHERSAGE_ANTEIL:
        return "success", kopf + "."
    return "warning", kopf + ": weniger als %s %% der Paare; hier begrenzt nicht (nur) die heißeste Rutsche." % zahl(100 * SCHWELLE_VORHERSAGE_ANTEIL, 0)


def verdikt_vorhersage_flach(median_verhaeltnis, n_unter, n_paare):
    """Negativbefund V3: bei s ≤ 0,2 war erwartet, dass die Formel in mindestens der Hälfte der Paare mehr als 15 % zu hoch liegt (Verhältnis unter 0,85); das trat nicht ein."""
    return "warning", ("Nicht bestätigt: Bei s ≤ 0,2 liegt der gemessene Durchsatz in %s unter dem 0,85-fachen der Vorhersage (erwartet: mindestens die Hälfte); Median %s × Vorhersage. "
                       "Bei niedriger Schiefe begrenzt die heißeste Rutsche den Durchsatz nicht allein; das Verhältnis hängt stark von q ab, und die Formel kennt q nicht." % (zaehlung(n_unter, n_paare, "Paaren"), zahl(median_verhaeltnis, 2)))


def verdikt_exakt(x_g, x_k, q):
    """Exakter Durchsatz kleiner Fall (L = 6, zwei Rutschen): G gegen K."""
    if x_g > x_k:
        return "success", "Im Fall L = 6 mit q = %d liegt der exakte Durchsatz von G bei %s gegen %s von K." % (q, zahl(x_g, 3), zahl(x_k, 3))
    return "warning", "Im Fall L = 6 mit q = %d liegt der exakte Durchsatz von G (%s) nicht über dem von K (%s)." % (q, zahl(x_g, 3), zahl(x_k, 3))


def verdikt_z(z_g_pct, q05_pct, q95_pct, n_zuordnungen):
    """„Z unter G“ ist eine Zufallsgröße: Mittel über n Zuordnungen mit 5-/95-%-Bereich der Einzelwerte (nie als Einzelzahl)."""
    return "info", "Z liegt im Mittel über %d zufälligen Zuordnungen %s %% unter G (Einzelwerte im 5- bis 95-%%-Bereich: %s bis %s %%)." % (
        n_zuordnungen, zahl(z_g_pct), zahl(q05_pct), zahl(q95_pct))
