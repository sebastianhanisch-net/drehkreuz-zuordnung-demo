"""Konstanten: Regler (Auswahl und Standard), feste Annahmen, Farben, Presets und Namen der Regeln.

Alle Regler der App sind Auswahlregler mit endlich vielen Werten (`OPTIONEN`): Die Vorrechnungen in `data/` gelten für das Raster
`S_WERTE`; die Live-Rechnungen nehmen die ersten n der Zufalls-Seeds des Hauptlaufs (`LIVE_SEEDS`)."""

S_WERTE = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
SEEDS_HAUPT = tuple(range(12200, 12208))          # Hauptlauf der Vorrechnung
SEEDS_BESTAETIGUNG = tuple(range(12210, 12218))   # Bestätigung auf anderen Zufalls-Seeds
LIVE_SEEDS = SEEDS_HAUPT                          # Live: die ersten n davon
RHO_NOM = 1.2                                     # Überlast: der Durchsatz ist dann die Kapazität unter der Zuordnung
RUTSCHEN, ZIELE, RINGGROESSE = 12, 36, 60

# Zählgrenzen: Auswahlwert -> Zahl (None: keine Grenze)
ZAEHLGRENZEN = {"3": 3, "4": 4, "6": 6, "inf": None}
PAARE = {"16/32": (16, 32), "12/36": (12, 36)}
ANTEILE5 = {"0,5 / 0,5": (0.5, 0.5), "0,7 / 0,3": (0.7, 0.3), "0,3 / 0,7": (0.3, 0.7)}

# Regler: Name des Session-State-Schlüssels -> (Parameter der Adresszeile, Standard, erlaubte Werte)
OPTIONEN = {
    "s_regler": ("s", 0.6, S_WERTE),
    "q_regler": ("q", 2, (1, 2, 3, 4)),
    "art_regler": ("art", "geo", ("geo", "det")),
    "r_regler": ("r", 24, (16, 24, 32)),
    "seeds_regler": ("n", 4, (2, 3, 4, 5, 6, 7, 8)),
    "regel_regler": ("regel", "K", ("G", "K", "Z", "P", "L")),
    "regel_b_regler": ("regelb", "L", ("G", "K", "Z", "P", "L")),
    "zaehlgrenze_regler": ("z", "3", tuple(ZAEHLGRENZEN)),
    "regime_regler": ("regime", "N", ("N", "R")),
    "strom_regler": ("strom", "lastrang", ("lastrang", "rutschennummer")),
    "paar_regler": ("paar", "16/32", tuple(PAARE)),
    "anordnung_regler": ("anord", "A", ("A", "B")),
    "q5_regler": ("q5", 1, (1, 2)),
    "anteil5_regler": ("a5", "0,5 / 0,5", tuple(ANTEILE5)),
}

ART_NAMEN = {"geo": "geometrisch verteilt", "det": "konstant"}
ZAEHLGRENZE_NAMEN = {"3": "3 Ziele je Rutsche", "4": "4 Ziele je Rutsche", "6": "6 Ziele je Rutsche", "inf": "keine Grenze (∞)"}
REGIME_NAMEN = {"N": "heißeste Rutsche zu 50 % ausgelastet (Regime N)", "R": "ρ_nom 0,5 (heißeste Rutsche überlastet, Regime R)"}
STROM_NAMEN = {"lastrang": "am Lastrang (gepaart)", "rutschennummer": "an der Rutschennummer (Falle)"}
REGEL_NAMEN = {
    "G": "G: gleichmäßig verteilen (LPT mit Zählgrenze 3)",
    "K": "K: klumpend, die schwersten Ziele zusammen",
    "Z": "Z: zufällige Aufteilung",
    "P": "P: Last wie K, Rutschen am Ring verteilt",
    "L": "L: LPT ohne Zählgrenze",
}
REGEL_KURZ = {"G": "G", "K": "K", "Z": "Z", "P": "P", "L": "L", "Lr": "Lr", "Kl": "Kl", "Lz": "Lz"}

COLOR_A = "#2F6B65"
COLOR_B = "#C46A2B"
COLOR_GRAU = "rgba(150,150,150,0.65)"
COLOR_LINE = "#4c78a8"
REGEL_FARBEN = {"G": "#2F6B65", "K": "#C46A2B", "Z": "#8e6bb0", "P": "#4c78a8", "L": "#59a14f", "Lr": "#1b5e20", "Kl": "#b07aa1", "Lz": "#9c9c9c"}

PRESETS = {
    "Standardfall: schiefe Last (s = 0,6)": {},
    "Gleichverteilt (s = 0)": {"s_regler": 0.0},
    "Mittlere Schiefe (s = 0,4)": {"s_regler": 0.4},
    "Sehr schief (s = 1,0): ein Ziel begrenzt": {"s_regler": 1.0, "q_regler": 3},
    "Gemischte Räumzeiten, Anordnung B": {"s_regler": 0.8, "anordnung_regler": "B", "art_regler": "det"},
    "Falle: Räumzeitstrom an der Rutschennummer": {"s_regler": 0.8, "strom_regler": "rutschennummer"},
    "Kleiner Fall von Hand (q = 2)": {"q5_regler": 2, "anteil5_regler": "0,7 / 0,3"},
}
PRESET_HELP = {
    "Standardfall: schiefe Last (s = 0,6)": "Zipf-Schiefe 0,6, Kapazität 2, Räumzeit geometrisch mit Mittel 24, vier Zufalls-Seeds live. Hier kostet die Zählgrenze 3 am meisten Durchsatz.",
    "Gleichverteilt (s = 0)": "Alle Ziele gleich häufig: die fünf Regeln liefern fast denselben Durchsatz, und das Lastmaß überschätzt ihn (X / X_vor im Median 0,84 bis 0,85 je Regel); Lesart, nicht gemessen: der Ring begrenzt.",
    "Mittlere Schiefe (s = 0,4)": "Lesart, nicht gemessen: Rutschen und Ring begrenzen zugleich; das Lastmaß überschätzt hier den Durchsatz von L am stärksten (Median X / X_vor über je 4 Einstellungen: L 0,93 in beiden Messungen, G, K, Z und P 0,97 bis 1,03).",
    "Sehr schief (s = 1,0): ein Ziel begrenzt": "Das schwerste Ziel allein begrenzt jede Zuordnung; die Zählgrenze kostet hier am wenigsten.",
    "Gemischte Räumzeiten, Anordnung B": "Räumzeiten 16 und 32 (Mittel 24), konstant; die langsamen Rutschen haben die kleinen Nummern. Die lastblinde Regel L verliert hier am meisten.",
    "Falle: Räumzeitstrom an der Rutschennummer": "Der Zufallsstrom der Räumzeit hängt an der Rutschennummer statt an der Last: Rauschen sieht dann wie ein Lage-Effekt aus.",
    "Kleiner Fall von Hand (q = 2)": "Kleinster Fall (Ring der Länge 6, zwei Rutschen): exakter Durchsatz der Markow-Kette für Anteile 0,7 / 0,3.",
}
