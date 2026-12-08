# BAUSTAND `drehkreuz-zuordnung-demo` (P2), Abschnitt S0 „Kern und Tests“

Stand 2026-12-08, Sitzung `hub-p2`. Alles lokal; kein Commit, kein Push, nichts gedeployt. Der Claim auf den Ordner bleibt bestehen (S1 bis S3 folgen).

## Festgeschriebene Dateien (vor jedem Messlauf geprüft)

| Datei | SHA-256 (Bytes, LF) |
|---|---|
| `BAU_HYPOTHESEN.md` | `66a2172bf84f7e967471133b76a3432c7ca982b59bb33e4a91538e9d4e187bce` |

`tools/dzo_messung_s0.py` bricht ab, wenn der SHA-256 von `BAU_HYPOTHESEN.md` nicht dem Wert in dieser Tabelle entspricht. Nach S0 neu nachgerechnet: unverändert.
Die Prüfsummen der Kern-Kopien (`dzo_takt.py` aus `terminalsimulation-planung/kern_simpy/ts_takt.py`, `dzo_rng.py` aus der Vorlage) stehen in `tests/kern_pruefsummen.json`.

## Was in S0 steht

* **Kern** (nur Standardbibliothek plus numpy, scipy, simpy): `dzo_zufall.py` (Ströme, Zipf-Gewichte, Poisson- und Räumzeit-Tabellen), `dzo_zuordnung.py` (G, K, Z, P, L, Lr, Kl, Lz, Lagen,
  Lastmaß, untere Schranke, Vorhersage), `dzo_modell.py` (Ring-Simulator), `dzo_takt_modell.py` (zweite Umsetzung auf dem Kern-Takt, bitgleich), `dzo_pruefer.py` (Prüfer aus Zeitstempeln),
  `dzo_kette.py` (exakte Kette), `dzo_evaluation.py` (Statistik, Raster, Verdikte als reine Funktionen), `dzo_messung.py` (Messfunktionen, Abschaltprüfung), `dzo_algorithm.py` (Schnittstelle, `simuliere`).
* **Beschreibung und Abgleich:** `KERN.md`, `kern_abgleich_konfigs.json` (240 Konfigurationen, Zufalls-Seeds 14000 bis 15673, also außerhalb 12200 bis 12249), `kern_abgleich_erwartet.json`
  (erzeugt mit `tools/dzo_abgleich_erzeugen.py`).
* **Messläufe S0:** `tools/dzo_messung_s0.py`, Ergebnisse in `tools/out_s0_*.txt` (Logs `tools/log_s0_*.txt`).
* **Schnittstelle zu P4 (PLAN-P4 §6a):** `zuordnung(regel, w, seed, C, zaehlgrenze, speeds)` mit G, K, Z, L (dazu P, Lr, Kl, Lz) und der Zählgrenze als Parameter. Ob die Tabellen G, K, Z, L mit der P4-Fassung
  bitgleich übereinstimmen, ist noch ungeprüft: der Test `tests/test_p4_zuordnungstabellen.py` ist ein Platzhalter und überspringt sich, bis `drehkreuz-gesamt-demo` eine Datei `dkg_*zuordnung*.py` hat (P4-Dateien nie angefasst).

## Tests (selbst ausgeführt)

Befehl: `_venvs/test/Scripts/python.exe -X utf8 -B -m pytest drehkreuz-zuordnung-demo/tests -q -x`, `OMP_NUM_THREADS=1`.
Ergebnis: **186 bestanden, 5 übersprungen, 0 fehlgeschlagen, 55 s.**

* Übersprungen: `test_app`, `test_footer`, `test_layout`, `test_presets` (Modul-Skip „S3“: `app.py` und die Gerüst-Module `dzo_constants`, `dzo_layout`, `dzo_presets`, `dzo_scenario`, `dzo_visualization` passen nicht zum neuen Kern
  und werden in S3 gebaut) sowie der Platzhalter für die P4-Tabellen.
* `test_handbeispiele.py`: alle 69 Prüfungen des Handbeispiels (`handbeispiele_P2.py`), je Teil gezählt (4 / 2 / 4 / 35 / 24), Gesamtzahl 69; Gegenprobe mit `hub_sim` aus V2, wenn der Ordner da ist.
* `test_oracle_drehkreuz_zuordnung.py`: Kette gegen die unabhängige Kette aus V2 (7 Fälle bis 10 279 Zustände), Gleitkomma gegen Bruchrechnung, Kette gegen Simulation, Simulator gegen `hub_sim` aus V2 (30 Konfigurationen),
  gegen den Vorgänger ohne Rutschenbegrenzung aus V2 (Lindley), LPT gegen Aufzählung mit Grahams Schranke, untere Schranke u*.
* `test_modell.py`: Ring-Simulator gegen den Vorgänger (40), gegen die zweite Umsetzung auf dem Kern-Takt (40), Prüfer ohne Fund in 150 Läufen, **Negativkontrolle je Prüfart (alle zehn)**, Stromtrennung, Lage-Strom, Randfälle.
* `test_abschaltpruefung.py`: 4 Bausteine mal 3 Prüfarten mit Abdeckung (je 24 beziehungsweise 48 Vergleiche, 0 Abweichungen) und drei Negativkontrollen.
* Weiter: `test_zufall.py`, `test_zuordnung.py`, `test_kern_kopie.py` (Prüfsumme, Test überspringt sich, wenn die Quelle fehlt), `test_edge_cases.py`, `test_verdicts.py` (jede Schwelle an der Grenze), `test_kern_abgleich.py`, `test_sprache.py`, `test_runtime_imports.py`.

## Messung gegen die festgeschriebenen Erwartungen (Zufalls-Seeds 12200 bis 12207, ρ_nom 1,2)

Erfüllt wie in der Vormessung: Z1 (Verlust der Zählgrenze 3: Median 10,3 %), Z2, Z3, S (0 Abweichungen in 192 Konfigurationen), V2, N3a (K unter G 43,0 %), N3b, N3c, N4a (größter Abstand 2,0 Pp),
R1 bis R4, N2a, N2b, L1 und L3 mit dem Räumzeitstrom am Lastrang (größte Abweichung über 9 Lagen 0,18 %), X3 (Kette gegen Simulation in beiden Fällen im Band, z = −0,51 und 0,74).

**Verschoben (Zahl weicht von der Vormessung ab, Urteil bleibt):**
* V1: Median X / X_vor 0,98 (Vormessung 1,01), Spanne 0,85 bis 1,01 (Vormessung bis 1,06), 59 von 60 Paaren im Band.
* Z1 je s: 0 / 0 / 9,6 / 19,2 / 10,3 / 5,4 % gegen erwartet 0 / 0 / 4,5 / 20,3 / 9,5 / 5,2 %.
* X / X_vor bei s = 0: Median etwa 0,85 (Vormessung 0,81).
* R1: L unter Lr: Anordnung A 28,0 %, B 50,9 %, zufälliger Gleichstand 35,8 % (Vormessung 30,5 / 46,2 / 34,8 %).

**Knapp erfüllt:** Z4 genau an der Schwelle (z = 4 verschieden von z = 3 in 16 von 24 Einstellungen, Schwelle 16).

**Verfehlt (wie schon in der Vormessung):**
* N3d: Z unter G Median 8,4 % (Erwartung 10 bis 25 %: außerhalb), Z unter L 18,1 % (Erwartung 18 bis 32 %: gerade innerhalb); das Urteil ist verfehlt, weil beide Bänder gelten müssen.
* V3: X / X_vor unter 0,85 in 13 von 40 Paaren mit s ≤ 0,2 (32 %, Schwelle 50 %); Median 0,91. Bei niedriger Schiefe begrenzt die heißeste Rutsche den Durchsatz nicht allein.

**Neu gegen die Hypothese ausgewiesen (Kontrolle, keine Hypothese):** L1 mit dem Räumzeitstrom an der Rutschennummer statt am Lastrang: größte Abweichung über 9 Lagen 5,85 %, nur 6 von 12 Einstellungen
innerhalb 2 %. Die Abweichung hängt hier am Zufallsstrom, der mit der Rutschennummer wechselt, nicht an der Lage der Last; die Messung führt den Strom am Lastrang (siehe KERN.md, Abschnitt 6).

## Entscheidungen und Abweichungen vom Plan

1. **Ankünfte als Poisson je Tick aus einer Tabelle** (eine Ziehung je Tick) statt Exponentialabständen mit `exact_log`: 48 µs je Aufruf, rund 0,3 s je Lauf, zu langsam. Die Tabelle wird mit `decimal` plattformfest gebaut.
2. **Räumzeit geometrisch über eine Inversionstabelle** (eine Ziehung je Räumzeit) statt „Versuche bis Erfolg“; die letzte Schwelle jeder Tabelle ist 2^53.
3. **Stellenorte** für andere k als 4: auf halbe Schritte aufgerundet (`5 · ((j · C + k // 2) // k)`).
4. **Raster-Zufalls-Seed 12250** für Raster A, Raster B und die zufälligen Lagen (Ströme Zweck 7 und 8).
5. **Kette-Zufalls-Seeds:** Messung 13000 bis 13399 und 13400 bis 13799; die Tests nehmen 13800 und höher.
6. **Kette für mehr als 2500 Zustände:** dünn besetztes Gleichungssystem ohne die dichte Normierungszeile (die erste Fassung war bei 169 357 Zuständen nach mehreren Minuten nicht fertig); gleiche Ergebnisse wie die V2-Kette
   bis 1e-9 relativ. Die Messung X3 lief mit der dichten Lösung (727 und 1271 Zustände); der dichte Zweig ist unverändert.
7. **Gerüst-Tests** der Vorlage (`test_app`, `test_footer`, `test_layout`, `test_presets`) per Modul-Skip bis S3 abgeschaltet; `test_edge_cases`, `test_verdicts`, `test_oracle_*` sind echte Tests.
8. **requirements.txt:** `scipy>=1.11` und `simpy>=4.1` ergänzt (der Kern importiert beide).
9. **Zusätzlicher Test** `test_sprache.py`: keine verbotenen Wörter (siehe den Test), „Zufalls-Seed“ nie allein, keine `assert … or True`-Zeilen.
10. Beim Messen lief kurz ein dritter Python-Prozess neben den zwei erlaubten (Skriptänderung); danach nicht wieder.

## Offen für S1 bis S3

* Erklärung und README neu (Zahlen aus den Messläufen, Voraussetzungen nennen), App, Presets, Layout, Visualisierung auf den neuen Kern (S3); alte Gerüst-Module ersetzen.
* Haupt- und Bestätigungsmessung der übrigen Hypothesen (Zufalls-Seeds 12210 bis 12217, N1, F1, K1 bis K3, X1, X2) und die Lage-Nachprobe 12200 bis 12231.
* Platzhalter-Test für die P4-Tabellen scharf stellen, sobald P4 seine Zuordnungsdatei hat.
* N3d und V3 sind in der Vormessung und im Bau verfehlt: die README darf sie nur als Negativbefund führen.
* Z4 liegt genau an der Schwelle; bei einer zweiten Stichprobe kann es kippen.

---

# Abschnitt S2 „Vorrechnen und Bestätigen“

Stand 2026-12-08, Sitzung `hub-p2` (Helfer S2). Lokal, kein Commit, kein Push. `BAU_HYPOTHESEN.md` unverändert (SHA-256 `66a2172b…` wie oben; die Werkzeuge prüfen ihn vor jedem Lauf, jede Datei in `data/` führt ihn im Kopf als `hypothesen_sha256`).
Der Kern `dzo_*.py` wurde nicht geändert; kein Fehler gefunden.

## Werkzeuge und Dateien (alle deterministisch, ohne Zeitstempel, Rechenzeit je Teil unter 6 Minuten)

Aufruf: `_venvs/test/Scripts/python.exe -X utf8 -B tools/<werkzeug>.py <teil> [--check]` (`alle` = alle Teile nacheinander), `OMP_NUM_THREADS=1`. Ohne `--check` wird `data/<datei>.json` geschrieben, mit `--check` neu gerechnet und mit der gespeicherten Datei **Byte für Byte** verglichen.
**Alle 16 Teile der Vorrechen-Werkzeuge und die Auswertung wurden mit `--check` neu gerechnet** (Ergebnis siehe unten, „Neu-Rechnen und Tests“).

| Werkzeug | Teile (Datei) | Zufalls-Seeds | Rechenzeit |
|---|---|---|---|
| `dzo_make_raster.py` | `zaehlgrenze_haupt`, `zaehlgrenze_best`, `regeln_haupt`, `regeln_best`, `gemischt_haupt`, `gemischt_best` (`raster_<abschnitt>_<menge>.json`), `abschalt` (`raster_abschalt.json`) | Hauptlauf 12200 bis 12207, Bestätigung 12210 bis 12217 (je 8); Abschaltprüfung 12200 und 12201; Raster A und B aus dem Raster-Zufalls-Seed 12250 | 45 bis 56 s je Teil, `abschalt` 3 s |
| `dzo_make_lage.py` | `nachprobe_lastrang`, `nachprobe_nummer` (`lage_nachprobe_*.json`); `ring_R_haupt`, `ring_N_haupt`, `ring_R_best`, `ring_N_best` (`lage_ring_*.json`) | Nachprobe 12200 bis 12231 (32, 16 Einstellungen aus Raster A: 12 mit s ≥ 0,6 und 4 mit s = 0); Ringfahrzeit Hauptlauf 12200 bis 12223, Bestätigung 12224 bis 12247 (je 24); zufällige Lagen aus dem Raster-Zufalls-Seed 12250 (Strom Zweck Lage, `lagen(12, Nummer in Raster A)`) | Nachprobe 279 und 310 s, Ringfahrzeit 127 bis 175 s |
| `dzo_make_exakt.py` | `kette` (`exakt_kette.json`: M5 mit 2 × 6 Fällen, Handbeispiel L = 6, Brüche L = 3 und L = 4), `x3` (`exakt_x3.json`) | `kette` ohne Zufall; `x3` je Fall 400 paarweise verschiedene Zufalls-Seeds: 13000 bis 13399 und 13400 bis 13799 (außerhalb 12200 bis 12249, wie in S0) | 35 s und 110 s |
| `dzo_make_streuung.py` | `streuung` (`streuung.json`): N4 aus den Zuordnungen, keine Simulation | Zuordnung Z mit 12200 bis 12249 (50 Zuordnungen) und 100000 bis 115999 (2000 Gruppen zu je 8, nur Zufalls-Seeds der Zuordnung) | 2 s |
| `dzo_urteile.py` | liest nur `data/*.json`, schreibt `data/urteile.json` und `tools/out_s2_urteile.txt`; `--check` | – | wenige Sekunden |
| `dzo_vorrechnen_lib.py` | gemeinsame Hilfen (Hypothesen-Prüfsumme, kanonisches JSON, `--check`) | – | – |

Überschneidungen der Zufalls-Seed-Blöcke (dokumentiert, nicht vermeidbar bei 50 reservierten Werten): Nachprobe Lage (32) und Ringfahrzeit-Hauptlauf (24) enthalten auch die Zufalls-Seeds von Hauptlauf (12200 bis 12207) und Bestätigung (12210 bis 12217) der Raster-Messungen; es sind verschiedene Messungen mit verschiedenen Zuordnungen und Zuflüssen, und die Bestätigung der Ringfahrzeit (12224 bis 12247) ist vom Hauptlauf der Ringfahrzeit getrennt. Die Abschaltprüfung nimmt 12200 und 12201.

## Vormessung gegen Bau

Maßstab: das Urteil gegen die **Schwelle** von `BAU_HYPOTHESEN.md` heißt „erfüllt“ oder „verfehlt“ (`data/urteile.json`, `tools/out_s2_urteile.txt`). Gegen die **Erwartung** (Zahl der Vormessung) heißt es hier **bestätigt** (Urteil und Größenordnung gleich), **verschoben** (Urteil gleich, Zahl merklich anders, oder Urteil knapp gekippt) oder **widerlegt** (Urteil kehrt sich um und bleibt in beiden Mengen so). Die Zahlen der Vormessung sind Erwartungen mit Fundstelle, keine Ergebnisse; jede Zahl unten ist im Bau mit `dzo_rng.py`, Poisson-Tabelle und Räumzeit-Tabelle gemessen. Zähleinheit jeder Zählung: Einstellungen beziehungsweise Zellen, Paare, nicht Läufe. „Haupt“ = Zufalls-Seeds 12200 bis 12207, „Best“ = 12210 bis 12217 (8 Zufalls-Seeds je Menge).

**Knapp erfüllte Schwellen ausdrücklich:** **Z4** liegt in Haupt **und** Best genau auf der Schwelle (z = 4 verschieden von z = 3 in **16 von 24** Einstellungen, Schwelle 16: kein Spielraum; kippt bei einer Einstellung weniger). **N1d** (Regime N, Spanne ≥ 20 %): **10 von 12** in Haupt und Best, Schwelle 10: kein Spielraum. **N1g** (Rangkorrelation Fahrstrecke ≥ 0,9): **10 von 12**, Schwelle 10: kein Spielraum. **N2b** in Best: Unterschied zwischen den Anordnungen bei zufälligem Gleichstand ≤ 10 Pp in **4 von 6**, Schwelle 4: kein Spielraum. **L1 mit Strom an der Rutschennummer und 32 Zufalls-Seeds:** 11 von 12 (Schwelle 10), größte Abweichung 2,28 %: nur knapp über dem Band. **L1 mit Lastrang-Strom hat den Vormessungswert (10 von 12, knapp) nicht reproduziert, sondern deutlich übertroffen** (12 von 12, siehe unten): die Knappheit der Vormessung betraf den Strom an der Nummer.

### Zählgrenze (M1, Raster A, ρ_nom 1,2)

| Nr | Erwartung | Haupt | Best | Urteil gegen die Erwartung |
|---|---|---|---|---|
| Z1 | Median 9,5 %, je s (0,6 / 0,8 / 1,0) 20,3 / 9,5 / 5,2 %; Best 9,7 % | **10,3 %**; je s 19,2 / 10,3 / 5,4 % (bei s = 0,4: 9,6 %, Vormessung 4,5 %) | **9,9 %**; 18,6 / 9,9 / 5,2 % (s = 0,4: 7,2 %) | bestätigt; Reihenfolge 0,6 > 0,8 > 1,0 gilt in beiden. Verschoben nur bei s = 0,4 (mehr Verlust als erwartet) |
| Z2 | z = 4 im Median 0,0 %, 12 von 12 | **0,0 %**, 12 von 12 | **0,0 %**, 12 von 12 | bestätigt |
| Z3 | 16 von 16 | **16 von 16** | **16 von 16** | bestätigt |
| Z4 | 16 von 24 (**Schwelle 16: knapp**), s = 0: 4 von 4 | **16 von 24** (**Schwelle 16: knapp**), s = 0: 4 von 4 | **16 von 24** (**knapp**), 4 von 4 | bestätigt, **ohne jeden Spielraum**; z = ∞ ist in 16 von 24 verschieden von z = 3 (gleiche Einstellungen) |
| S | 0 in 192 | **0 in 192** Konfigurationen | **0 in 192** | bestätigt |

### Regeln und Lastmaß (M4), Kosten der Zählgrenze (N3), Vorhersage von Z (N4a)

| Nr | Erwartung | Haupt | Best | Urteil gegen die Erwartung |
|---|---|---|---|---|
| V1 | 57 von 60 (95 %), Median 1,01 | **59 von 60** (98 %), Median 0,98, Spanne 0,85 bis 1,01 | **59 von 60**, Median 1,00, Spanne 0,84 bis 1,03 | bestätigt (Urteil), **verschoben** im Median (0,98 gegen 1,01 im Hauptlauf) und im oberen Ende (Vormessung bis 1,06, Bau bis 1,01 und 1,03) |
| V2 | 16 von 16 | **16 von 16** | **16 von 16** | bestätigt |
| V3 | **13 von 40, verfehlt**, Median 0,89, Spanne 0,56 bis 1,07 | **13 von 40 (32 %): verfehlt**, Median 0,91, Spanne 0,64 bis 1,01 | **13 von 40: verfehlt**, Median 0,92, Spanne 0,63 bis 1,04 | **verfehlt wie erwartet, nicht behoben**; der kleinste Wert ist weniger tief (0,64 und 0,63 gegen 0,56). Median X / X_vor bei s = 0: 0,85 / 0,85 / 0,85 / 0,84 / 0,85 (Haupt, G K Z P L), Vormessung 0,81: verschoben |
| N3a | K unter G 42,8 %, K unter L 50,0 % | **43,0 %** und **48,2 %** | **43,3 %** und **48,2 %** | bestätigt; K unter L **verschoben** (48,2 statt 50,0 %), der Abstand zu K unter G ist 5,2 und 4,9 Pp (Schwelle 3) |
| N3b | 12 von 12 | **12 von 12** | **12 von 12** | bestätigt |
| N3c | 10,5 % | **10,3 %** | **9,9 %** | bestätigt |
| N3d | **verfehlt**: Z unter G 8,3 %, Z unter L 18,0 % (Rand) | **verfehlt**: Z unter G **8,4 %** (Band 10 bis 25 %), Z unter L 18,1 % (Band 18 bis 32 %) | **verfehlt**: Z unter G **9,8 %**, Z unter L 18,8 % | **verfehlt wie erwartet, nicht behoben**; in Best nur 0,2 Pp unter dem Band. Z unter G je s (0,6 / 0,8 / 1,0): 10,6 / 8,8 / 5,0 % (Haupt), 13,1 / 9,8 / 8,2 % (Best): die Menge der 8 Zufalls-Seeds streut stark (Z ist eine Zufallsgröße) |
| N4a | 6 von 6 innerhalb 3 Pp, größter Abstand 2,1 Pp | größter Abstand **2,0 Pp** (3 von 3) | größter Abstand **1,3 Pp** (3 von 3) | bestätigt (6 von 6) |
| N4b | Breite 11,0 / 10,9 / 10,4 Pp | `streuung.json`: **10,5 / 10,5 / 10,3 Pp** (2000 Gruppen zu 8 Zuordnungen) | – | bestätigt. Einzelne Zuordnung: 5-/95-%-Bereich von „Z unter G“ bei s = 0,6: 1,9 bis 26,9 % (50 Zuordnungen, Zufalls-Seeds 12200 bis 12249), Mittel 10,6 %; bei 0,8: 1,4 bis 25,6 %, Mittel 9,1 %; bei 1,0: 0,9 bis 22,7 %, Mittel 7,3 % |

### Gemischte Räumzeiten (M2, Raster B, 24 Zellen)

| Nr | Erwartung | Haupt | Best | Urteil gegen die Erwartung |
|---|---|---|---|---|
| R1 | L unter Lr 37,1 % (A 30,5, B 46,2) | **33,9 %** (A **28,0**, B **50,9**, Lz 35,8) | **33,9 %** (A 29,8, B 49,7, Lz 37,3) | bestätigt (Urteil); **verschoben**: B liegt 3,5 bis 4,7 Pp höher als in der Vormessung, A 0,5 bis 2,5 Pp niedriger, der Median über 16 Zellen 3,2 Pp niedriger; die Zahl „37 %“ der Vormessung steht nicht mehr |
| R2 | G unter Lr 36,8 %, 24 von 24 | **40,5 %**, 24 von 24 | **40,5 %**, 24 von 24 | bestätigt; **verschoben** um 4 Pp nach oben |
| R3 | 6 von 6 | **6 von 6**, Abfall 26 bis 53 % | **6 von 6**, Abfall 20 bis 50 % | bestätigt (Vormessung: 20 bis 51 %) |
| R4 | 6 von 6 | **6 von 6** | **6 von 6** | bestätigt |
| N2a | Lz 34,8 % zwischen A 29,7 und B 46,4 | Lz **35,8 %** zwischen **28,0** und **50,9** | Lz **37,3 %** zwischen 29,8 und 49,7 | bestätigt |
| N2b | 5 von 6; 6 von 6 | **6 von 6**; 6 von 6 | **4 von 6 (Schwelle 4: knapp)**; 6 von 6 | bestätigt, in Best **ohne Spielraum** |
| A7 (keine Hypothese) | Lr auf der unteren Schranke in 10 von 24 | **10 von 24** | **10 von 24** | bestätigt |

### Lage der Last (L1, L3: Durchsatz; Nachprobe 32 Zufalls-Seeds, 12 beziehungsweise 4 Einstellungen, 9 Lagen)

| Messung | Erwartung | 32 Zufalls-Seeds (12200 bis 12231) | nur Haupt (8) | nur Best (8) | Urteil gegen die Erwartung |
|---|---|---|---|---|---|
| **L1, Strom am Lastrang** (Schwelle ≥ 10 von 12 mit Abweichung ≤ 2 %) | 12 von 12, größte 0,14 %; Plan: höchstens etwa 0,2 % | **12 von 12**, größte **0,12 %**, Median 0,04 % | 12 von 12, größte **0,18 %** | 12 von 12, größte **0,53 %** | bestätigt; bei nur 8 Zufalls-Seeds liegt die größte Abweichung in Best (0,53 %) **über** der erwarteten 0,2 %: verschoben, im Band |
| **L1, Strom an der Rutschennummer** (Kontrolle: Rauschen) | Hauptlauf 7 von 12 (bis 6,64 %), Best 10 von 12 (knapp); Nachprobe: Median der geometrischen 2,55 % | **11 von 12**, größte **2,28 %**, Median der 6 geometrischen Einstellungen 1,13 % | **6 von 12 (verfehlt)**, größte **5,85 %** | **9 von 12 (verfehlt)**, größte 2,41 % | **verfehlt bei 8 Zufalls-Seeds** wie erwartet (Haupt 6 gegen 7); in Best **9 statt 10: gekippt** (Vormessung knapp erfüllt, Bau verfehlt); mit 32 Zufalls-Seeds sinkt die größte Abweichung auf 2,28 %: das Rauschen schrumpft, ist aber noch nicht unter 2 %. Konstante Räumzeit: höchstens 0,18 % (Haupt), 0,53 % (Best), 0,09 % (32) |
| **L3, Strom am Lastrang** (s = 0, Spanne ≤ 2 % in 4 von 4) | 3 von 4, größte 2,12 %: **verfehlt in der Vormessung** | **4 von 4**, größte 0,47 % | 4 von 4, 0,82 % | 4 von 4, **1,45 %** | **widerlegt** (die Vormessung war verfehlt, der Bau erfüllt: die Spanne liegt durchweg unter 2 %); in Best mit 1,45 % nicht weit von der Schwelle |
| **L3, Strom an der Nummer** | wie oben | **4 von 4**, größte 0,64 % | 4 von 4, 1,15 % | 4 von 4, 1,45 % | wie L3 oben |

Ehrlich zur Hypothese L1 des Plans (Hauptlauf verfehlt, Räumzeitstrom an der Nummer): im Bau verfehlt der Strom an der Nummer bei 8 Zufalls-Seeds in **beiden** Mengen (6 und 9 von 12); der Strom am Lastrang erfüllt L1 in allen drei Zufalls-Seed-Mengen. Die Lesart „Lage verändert den Durchsatz nicht merklich, die Abweichungen sind Rauschen der Ströme“ bleibt nach diesen Zahlen, nur für dieses Modell und für diese 16 Einstellungen.

### Ringfahrzeit je Lage (N1, Regime R und N, 24 Zufalls-Seeds, Strom am Lastrang)

Hinweis zur Zählung: Raster A des Baus hat bei s ≥ 0,6 genau **6 konstante und 6 geometrische** Einstellungen (Vormessung: 7 und 5); die Schwellen N1b (≥ 5 von 7) und N1c (≤ 2 von 5) wurden mit ihren **absoluten Zahlen** (5 und 2) auf die 6 angewendet.

| Nr | Erwartung | Haupt (12200 bis 12223) | Best (12224 bis 12247) | Urteil gegen die Erwartung |
|---|---|---|---|---|
| N1a (R und N) | höchstens 1 von 4 nachweisbar; R 0, N 0 | R **0 von 4**, N **0 von 4** | R 0 von 4, N 0 von 4 | bestätigt |
| N1b (R, konstante Räumzeit, s ≥ 0,6) | nachweisbar in ≥ 5 von 7: **2 von 7 (verfehlt)**, Median der Spanne 5,2 % | **1 von 6: verfehlt**, Median der Spanne 5,6 % | **0 von 6: verfehlt**, Median 5,0 % | **verfehlt wie erwartet**, noch weniger nachweisbar als in der Vormessung; die Spannen (5 bis 6 %) liegen im Rauschen der konstanten Einstellungen (Null bei s = 0: Median 1,0 %, größte 1,7 %), nur zwei Einstellungen (s = 1,0 mit q = 4 und mit q = 1) haben große Spannen (9 bis 29 %), und ihr größtes |t| liegt bei höchstens 4,6 (nachweisbar nur s = 1,0 mit q = 4 im Hauptlauf) |
| N1c (R, geometrisch, s ≥ 0,6) | nachweisbar in ≤ 2 von 5; 0 von 5, Median der Spanne 0,9 % | **3 von 6: verfehlt**, Median der Spanne 1,0 % | **3 von 6: verfehlt**, Median 0,9 % | **widerlegt** (in beiden Mengen dieselben drei Einstellungen nachweisbar: s = 0,6 mit q = 3, s = 0,8 mit q = 1, s = 1,0 mit q = 2; |t| 4,2 bis 8,8); der Effekt ist **klein** (Spanne dieser drei Einstellungen 0,9 bis 1,7 %), aber vorhanden: „im Rauschen“ darf die README für Regime R und geometrische Räumzeit nicht sagen |
| N1f (R) | Anteil an Stelle 0 im Median < 0,5; 0,228 | **0,217: erfüllt** | 0,216: erfüllt | bestätigt |
| N1d (N, Wirkung) | Spanne ≥ 20 % in ≥ 10 von 12 und nachweisbar in ≥ 11 von 12; **12 von 12 und 12 von 12**, Median 45,1 % (31,0 bis 78,3 %) | **10 von 12 (Schwelle 10: knapp)** und 12 von 12; Median **41,7 %**, kleinste **14,7 %**, größte 80,9 % | **10 von 12 (knapp)** und 12 von 12; Median 42,3 %, kleinste 14,9 %, größte 84,2 % | **erfüllt, aber verschoben**: zwei Einstellungen liegen unter 20 % (beide mit q = 1: s = 0,6 und s = 0,8); der Median ist 3 Pp niedriger, die kleinste Spanne 15 gegen 31 %. Nachweisbar bleibt der Effekt in 12 von 12 |
| N1e (N, Null s = 0) | Spanne ≤ 5 % in 4 von 4; größte 2,5 % | **4 von 4**, größte 1,7 % | 4 von 4, größte 1,6 % | bestätigt |
| N1f (N) | Median des Anteils an Stelle 0 ≥ 0,8; **0,825 (knapp)** | **0,773: verfehlt** | **0,781: verfehlt** | **widerlegt in beiden Mengen** (die Schwelle war in der Vormessung nur knapp erreicht). Nach der vorab festgelegten Folge-Regel („N1f verfehlt: der Mechanismus steht als ungeprüft da“, `p2_HYPOTHESEN_NACHMESSUNG.md` §1, Punkt 4) darf die README den Mechanismus „Stelle 0 zuerst“ nicht als gesichert nennen; N1g (unten) stützt ihn, sichert ihn aber nicht allein |
| N1g (N, Fahrstrecke) | Spearman ≥ 0,9 in ≥ 10 von 12; 12 von 12 (kleinster 0,90) | **10 von 12 (Schwelle 10: knapp)**, kleinster **0,80** | **10 von 12 (knapp)**, kleinster 0,88 | erfüllt, **verschoben** (zwei Einstellungen unter 0,9, in der Vormessung keine) |

### Exakte Kette und Abschaltprüfung

| Nr | Erwartung | Bau | Urteil gegen die Erwartung |
|---|---|---|---|
| X1 | Spannweite 3,6e-15; 0,488725087; bis 14 116 Zustände | relative Spannweite **4,5e-16** (verteilt {1,3,5}), 7,9e-16 (benachbart {2,3,4}); Mittel 0,488725; 14 116 Zustände; Unterschied der beiden Ortsmengen 2e-14 % | bestätigt |
| X2 | 0,484395 / 0,561101 (G), 0,439317 / 0,471729 (K) auf 6 Stellen; L = 4: sechs Fälle derselbe Bruch | alle vier Werte auf 6 Stellen gleich (aus dem Kern gerechnet), K mit 0,7 / 0,3 und 0,3 / 0,7 gleich auf 1e-12; L = 4: **1 verschiedener Bruch in 6 Fällen**; L = 3: Brüche symmetrisch | bestätigt |
| X3 | beide z negativ (−1,13 und −0,70), 40 Zufalls-Seeds | je Fall 400 Zufalls-Seeds: Fall 1 (q = 1) Abstand **−0,012 %**, z = −0,51; Fall 2 (q = 2) **+0,024 %**, z = +0,74; Band ± 0,3 % | bestätigt; die Vorzeichen sind verschieden (kein einseitiger Verzug) |
| K1 | 0 Abweichungen in 48 Vergleichen | **0 in 480 Vergleichen** (4 Bausteine × 3 Prüfarten: Zuordnung 24, Lauf 48, Strom 48 je Baustein); Negativkontrolle: z = 4 verschieden von z = 3 in 16 von 24 Einstellungen und die Negativkontrollen in `tests/test_abschaltpruefung.py` | bestätigt |
| F1, K2, K3 | 69 Prüfungen; 0 Abweichungen in 40 Konfigurationen; 0 Funde in 150 Läufen | Tests (`test_handbeispiele.py`, `test_modell.py`), Lauf siehe unten | bestätigt (S0), im Testlauf von S2 erneut grün |

### Was sich gegenüber der Vormessung verschoben, gekippt oder nicht behoben hat (Kurzfassung)

* **Widerlegt (Urteil der Vormessung kehrt sich um, in beiden Mengen):** N1c (Regime R, geometrische Räumzeit: kein „im Rauschen“, 3 von 6 nachweisbar), N1f (Anteil an Stelle 0 im Regime N: 0,77 und 0,78 gegen die Schwelle 0,8), L3 (die Vormessung war verfehlt, der Bau erfüllt).
* **Verfehlt, nicht behoben (wie in der Vormessung):** V3 (13 von 40 in beiden Mengen), N3d (Z unter G 8,4 und 9,8 %), N1b (Regime R, konstante Räumzeit: 1 und 0 von 6 nachweisbar), L1 mit dem Räumzeitstrom an der Rutschennummer bei 8 Zufalls-Seeds (6 und 9 von 12).
* **Knapp erfüllt (kein Spielraum):** Z4 (16 von 24, zweimal), N1d (10 von 12, zweimal), N1g (10 von 12, zweimal), N2b in Best (4 von 6), L1 an der Nummer mit 32 Zufalls-Seeds (11 von 12, aber größte Abweichung 2,28 %).
* **Verschoben (Urteil gleich, Zahl anders):** R1 (L unter Lr 33,9 statt 37,1 %; A 28,0 / B 50,9 statt 30,5 / 46,2 %), R2 (40,5 statt 36,8 %), N3a (K unter L 48,2 statt 50,0 %), V1 (Median 0,98 / 1,00 statt 1,01), N1d (Median 41,7 / 42,3 statt 45,1 %, kleinste 14,7 statt 31,0 %), N1g (kleinster Wert 0,80 / 0,88 statt 0,90), Z1 bei s = 0,4 (9,6 / 7,2 statt 4,5 %), X / X_vor bei s = 0 (0,85 statt 0,81).

### Wo der Plan etwas nicht trug

* N1b und N1c waren auf das Raster der Vormessung (7 konstante und 5 geometrische Einstellungen) zugeschnitten; Raster A des Baus hat 6 und 6. Angewendet mit absoluten Zahlen (siehe oben); ein anderes Verhältnis hätte die Urteile nicht gedreht (N1b: 1 und 0 von 6, weit unter 5; N1c: 3 von 6, über 2).
* „Der Mechanismus Stelle 0 zuerst“ (N1f) ist im Bau schwächer belegt als im Plan angenommen; zu den Verdikten in E1 gehört deshalb der Zusatz „im Modell über die Fahrstrecke“, nicht „weil Stelle 0 zuerst bedient wird“.
* Die Aussage des Plans „L1 bei Strom an der Nummer: Rauschen“ stimmt, aber nicht „im Rauschen verschwindet bei 32 Zufalls-Seeds unter 2 %“: 2,28 % bleiben.

### Neu-Rechnen und Tests

Neu-Rechnen aller Teile mit `--check`: Protokolle `tools/log_s2_check_a.txt` und `tools/log_s2_check_b.txt`; Ergebnis im nächsten Absatz.

**Neu-Rechnen:** alle 16 Teile (`dzo_make_raster.py` 7, `dzo_make_lage.py` 6, `dzo_make_exakt.py` 2, `dzo_make_streuung.py` 1) und `dzo_urteile.py` mit `--check`: **bitgleich** (Protokolle `tools/log_s2_check_a.txt`, `log_s2_check_b.txt`, `log_s2_check_c.txt`; Erstläufe `log_s2_*.txt`). Unter Windows; ein Lauf unter Linux (Docker, S4) steht aus.
**Tests (selbst ausgeführt):** `_venvs/test/Scripts/python.exe -X utf8 -B -m pytest drehkreuz-zuordnung-demo/tests -q`, `OMP_NUM_THREADS=1`: **236 bestanden, 5 übersprungen, 0 fehlgeschlagen, 88 s** (S0: 186 bestanden). Neu: `tests/test_vorgerechnet.py` (50 Tests: Kopf mit Hypothesen-Prüfsumme je Datei, Zufalls-Seeds je Datei, Längen, Stichprobe je Raster-Datei und je Lage-Datei neu gerechnet bitgleich, `streuung.json` ganz neu gerechnet, Zusammenhang der exakten Dateien, Abschaltzählungen, keine Nullspalten und keine toten Spalten, `urteile.json` gleich neu ausgewertet, festgehaltene Negativbefunde bleiben „verfehlt“). Die 5 Übersprungenen sind unverändert die aus S0 (Modul-Skips `test_app`, `test_footer`, `test_layout`, `test_presets` bis S3 und der P4-Platzhalter).
Beim ersten Testlauf schlugen drei Tests fehl, zwei durch Fehler in meinen neuen Tests (X3 rechnet mit dem Anteil 1 − 0,7 = 0,30000000000000004, das Handbeispiel mit 0,3: die exakten Werte unterscheiden sich in der letzten Binärstelle; L1 mit dem Strom an der Nummer ist bei 32 Zufalls-Seeds knapp erfüllt, nicht verfehlt) und einer durch ein verbotenes Wort in diesem Dokument (`test_sprache`); alle drei behoben, nichts am Kern geändert.

## Offen nach S2

* README, App und Verdikte (S3) dürfen die Verfehlungen oben nur als Negativbefund führen: V3, N3d, N1b, N1c, N1f, L1 mit Strom an der Nummer. N1f verfehlt heißt: der Mechanismus „Stelle 0 zuerst“ ist **ungeprüft**; E1 darf nur „im Modell über die Fahrstrecke ab Stelle 0 (Rangkorrelation ≥ 0,9 in 10 von 12 Einstellungen)“ sagen und nennt die zwei Ausnahmen.
* Der Verdikt-Satz zu E1 aus dem Plan („bei Betrieb ‚heißeste Rutsche 50 %‘ im Median 45 % (31 bis 78 %, 12 von 12)“) gilt **nicht** mehr mit diesen Zahlen: im Bau Median 41,7 % (Haupt) und 42,3 % (Best), Spanne je Einstellung 14,7 bis 80,9 % beziehungsweise 14,9 bis 84,2 %, nachweisbar in 12 von 12, Spanne ≥ 20 % in 10 von 12; bei Überlast (ρ_nom 0,5) bei geometrischer Räumzeit **nicht** „im Rauschen“ (3 von 6 nachweisbar, Spanne 0,9 bis 1,7 %).
* Zahlen für die README immer aus `data/urteile.json` beziehungsweise den Rohdateien lesen (Claims-Tests), nicht aus diesem Dokument oder dem Plan.
* Abgleich der Zuordnungstabellen mit P4 (`tests/test_p4_zuordnungstabellen.py`) weiter Platzhalter; Linux-Lauf der Vorrechen-Werkzeuge (S4) steht aus.

---

# Abschnitt S3 „App und README“ (2026-12-08)

Lokal, kein Commit, kein Push, nichts gedeployt; der Claim bleibt bestehen. `BAU_HYPOTHESEN.md` und die P4-Dateien nicht angefasst; die Kerndateien `dzo_modell`, `dzo_zuordnung`, `dzo_kette` unverändert (kein Fehler gefunden).

* **Neu oder neu geschrieben:** `app.py` (Kernfragen, Reiter E1 bis E5 mit Live-Rechnung auf Knopfdruck, Bestätigungstabelle, „Nicht bestätigt“, 📐-Expander), `dzo_constants.py`, `dzo_presets.py` (13 Regler, 7 Presets, Permalink),
  `dzo_visualization.py`, `dzo_daten.py` (gespeicherte Messungen), `dzo_live.py` (Live-Rechnungen), `README.md`, `tests/test_claims.py`, `tests/test_daten_live.py`, `tests/test_presets.py`, `tests/test_layout.py` (angepasst), `tests/test_app.py` (Rauchtest-Vorlage),
  `tests/test_p4_zuordnungstabellen.py` (liest `drehkreuz-gesamt-demo/dkg_scenario.py` nur lesend: G, K, L, P in 640 Vergleichen gleich, Z in 160 verschieden). Gelöscht: `dzo_scenario.py`.
* **Verdikte** nur aus den reinen Funktionen in `dzo_evaluation.py` (Textteil neu; Statistik und Raster unverändert; `test_verdicts.py` unverändert grün). Neu: `verdikt_vorhersage_flach` (V3 als „Nicht bestätigt“).
* **KERN.md:** Abschnitt 11 „Präzisierungen“ angefügt (aus `kern_zweit/LUECKEN.md`); nichts Bestehendes geändert. Lücken 15, 31 bis 33 stehen als „im Kern so festgelegt, im Abgleich nicht belegt“.
* **Tests:** 310 bestanden, 0 übersprungen, 0 fehlgeschlagen (rund 100 s). `readme_test_counts.py check`: ok. `text_lint.py --demos drehkreuz-zuordnung-demo`: 0 Fehler, 0 Warnungen.
* **Footer:** die Demo ist auf der Website nicht eingetragen; `set_demo_footer.py` meldet keine Abweichung. App und README haben den Standardfuß mit „Interaktive Demos“ (Rückfall). Nach der Einbindung neu laufen lassen.
* **Gegenüber dem Plan (README und App führen sie als „nicht bestätigt“):** V3, N3d, N1b, N1c, N1f, L1 mit dem Räumzeitstrom an der Rutschennummer. Knapp ohne Spielraum: Z4, N1d, N1g (beide Mengen), N2b in der Bestätigung.
* **Offen:** App nicht im Browser angesehen (macht der Aufrufer); Website-Einbindung, Karten, Erklärseite, Demo-Repo in `sebastianhanisch-net`, Push und Deploy; die gespeicherte Live-Zeit der vier Rechenknöpfe liegt bei 1 bis 3 Sekunden mit 4 Zufalls-Seeds (8 Zufalls-Seeds entsprechend länger, mit Spinner).

---

# Abschnitt S4 „Prüfen“ (2026-12-08)

Lokal, kein Commit, kein Push, nichts gedeployt.

* **Werkzeuge:** `requirements_check.py --pip`, `readme_links.py --offline`, `readme_test_counts.py check` (310) und `text_lint.py --demos`: ohne Befund (4 Warnungen `prozent-richtung` behoben). `oracle_coverage`, `legal_check`, `claims_drift`: nicht anwendbar (Demo nicht im Verzeichnis der Website).
* **Linux (Docker, `demo_linux_check.py`):** erster Lauf 1 rot (`tests/test_vorgerechnet.py::test_exakt_stichprobe_und_zusammenhang_der_dateien`): die Kette (lineares Gleichungssystem, BLAS) lieferte 0,48439487849052476 statt 0,4843948784905247, ein Unterschied im letzten Bit. Der Test vergleicht jetzt mit `pytest.approx(rel=1e-12)` statt bitgleich. Danach Linux **296 bestanden, 14 übersprungen** (Teile, die andere Ordner brauchen: Modell V2, Kern-Quellen, P4-Zuordnung), Windows 310 bestanden. Nach den Textänderungen unten Linux erneut (siehe Ende dieses Abschnitts).
* **`--check` unter Linux** (Docker, `OMP_NUM_THREADS=1`): alle Teile von `dzo_make_raster`, `dzo_make_lage`, `dzo_make_exakt`, `dzo_make_streuung` und `dzo_urteile`: bitgleich.
* **Aussagenprüfung (von Hand, Klassen aus DEMO-PLAYBOOK §11a), Befunde und Stand:**
  * Textfehler, behoben: Basis „bezogen auf“ (Lint); Voraussetzung s ≥ 0,6 im Kern-Satz; „höchstens 0,1 %“ war 0,119 % (jetzt 0,12 %); Preset s = 0,4 nannte G zu Unrecht (nur L liegt tiefer); „alle Zuordnungen gleich“ (E2) präzisiert; E5 hat keinen Knopf; Räumzeiten, Anordnung A/B und Vorhersage X_vor stehen jetzt in der README.
  * B, behoben: Ursachen ohne Messung („Ring begrenzt“, „Ring und Rutsche zugleich“, Stellenreihenfolge, „weil Ziele unteilbar“) stehen als Lesart oder Vermutung, nicht geprüft; Presetnamen ohne Deutung; „Last statt Lage“ nennt die Regel K (Verdikt-Funktion mit Parameter `regel`); „die falsche Regel“ entschärft; „verschwindet“ (N2b) zu „schrumpft, ohne ganz zu verschwinden“; README nennt die teilweise Zirkularität von V1; keine Namen unveröffentlichter Stücke in README und App-Texten (Test in `test_claims.py`).
  * C, offen: Zweitumsetzung mit Toleranz 1e-12 und 33 Lücken (`kern_zweit/`) steht nicht in der README; Zeitangaben der Live-Rechnungen auf Streamlit Cloud nicht gemessen; Literaturangaben (Stufe K) ohne Web nicht geprüft; in der CI überspringen sich die Tests gegen V2, Kern-Quellen und die P4-Zuordnung (die README sagt „solange dessen Ordner neben diesem liegt“).

---

# Abschnitt „Draufsicht“ (Sitzung `hub-anim2`, 2026-12-08)

Lokal, kein Commit, kein Push, nichts gedeployt. Der Kern ist unverändert (`git status` zeigt nur `README.md`, `app.py`, `dzo_constants.py`, `requirements.txt`, `tests/test_claims.py` als geändert; ein Test prüft, dass kein Kernmodul `dzo_szene` importiert).

* **Neu:** `dzo_szene.py` (Szene aus dem Protokoll von `lauf_offen`, Format 2), `dzo_draufsicht.html` (Seite mit Skript; Kopie der Komponente aus der Ringsorter-Demo, angepasst), `tests/draufsicht_pruefen.js` (Prüfung mit Node), `tests/test_szene.py`, `tests/test_draufsicht.py`. Abschnitt „🗺️ Draufsicht“ in `app.py` (nach den Kernfragen) und in `README.md`; Dateiliste, Verifikation und Testzahl (400) der README nachgezogen; `requirements.txt` verlangt Streamlit ab 1.64 (`st.iframe`).
* **Entscheidung (Empfehlung des Auftrags): zwei Ringe nebeneinander.** Ring A hat die Zuordnungsregel der Seitenleiste (Standard K), Ring B die neue Vergleichsregel `regel_b_regler` (Adresszeile `regelb`, Standard L; neuer Eintrag in `OPTIONEN`, Permalink und Seitenleiste „🗺️ Draufsicht“). Beide Läufe nehmen s, q, Räumzeit und art aus der Seitenleiste, ρ_nom 1,2 und den ersten Zufalls-Seed des Hauptlaufs (12200); die Zählgrenze der Regel G ist der Standard 3 (der E2-Regler gilt nur dort). Ankünfte, Ziele und Räumzeitströme sind gepaart (Test: gleiche Ankünfte und Ziele je Paketnummer, Räumzeitströme je Rutschennummer gleich im gemeinsamen Anfang). Ausschnitt: 300 Ticks ab Tick 4000.
* **Szene (gegenüber der Vorlage):** je Paket `zd` (Ziel); `last` mit `zuordnung`, `gewicht_ppm`, `anteil_ppm` (Millionstel, ganzzahlig) und `heiss` (Rutsche mit dem größten Anteil, Gleichstand: kleinste Nummer; `None`, wenn alle Anteile gleich sind, also bei s = 0). Pakete sind nach der Zielrutsche eingefärbt wie in der Vorlage. Der Kasten „Vergleich“ (Zähler beider Ringe, Unterschied B − A) steht nur bei zwei Ringen.
* **Anzeige:** heißeste Rutsche mit gestricheltem Rahmen um Rutsche und Namensschild (auch ohne Farbe erkennbar) und in der Liste „Last je Rutsche“ fett mit gestricheltem Rand und ★; je Ring eine aufklappbare Liste „welche Ziele gehören zu welcher Rutsche“.
* **Tests (selbst ausgeführt, Windows):** ganze Suite 400 bestanden, 0 übersprungen (rund 110 s); darunter `tests/test_szene.py` und `tests/test_draufsicht.py` (jedes Paket genau einmal, Ort = (Platz + t) mod L zu jedem Tick, Füllstand höchstens q und gleich der Zählung, Zähler gleich Lauf, Prüfer und Kennzahl X, Heißeste-Rutsche-Markierung gegen Zuordnung und gegen die gezogenen Ziele, gepaarte Ströme bei vier Regelpaaren, Hash der Referenzszenen K und L, Szene unabhängig von der Lauflänge und gleich dem Anfang des Laufs der Reiter, JS-Prüfung mit 1,9 Millionen Einzelprüfungen für K gegen L, Negativkontrollen für Füllstand, heißeste Rutsche, Anteil, Zielrutsche, Vergleichstabelle, drei AppTests mit Reglerwechsel). `text_lint.py --demos drehkreuz-zuordnung-demo`: 0 Fehler, 0 Warnungen; `readme_test_counts.py check`: ok; `ruff check` für die neuen und geänderten Dateien: ohne Befund.
* **Browser-Pane (Sichtprüfung):** App auf Port 11302 gestartet; Seite hell und dunkel, schmal (Ringe untereinander) und breit (nebeneinander) angesehen. Das Bild eines Ticks, die Zähler und die Vergleichstabelle wurden angesehen (die Zahlen prüft Node gegen die Auswertung, nicht die Sichtprüfung). Das Browser-Fenster der Entwicklung liefert keine Animationsbilder (`requestAnimationFrame` feuert nicht); die Wiedergabe wurde dort mit einem Ersatz für diese Funktion angestoßen (Tick 119 und 170 erreicht, Zähler laufen), sonst nur in Node gegen ein nachgebautes `document` und `window` geprüft.
* **Offen:** (1) Linux (Docker): Hash der Referenzszenen in `tests/test_szene.py` (`HASH_REFERENZ`) und die Suite dort, `demo_linux_check.py` nicht gelaufen. (2) Echter Browser mit Bildschirmausgabe: Animation im Dauerlauf, Tastatur, reduzierte Bewegung nur in Node geprüft. (3) Farbwahrnehmung der Palette (Farbenblinde) nicht simuliert. (4) Die Szene enthält die ganze Warteschlange (bei Überlast beim Standardfall mehr als 1 000 Pakete je Ring, Seite für K gegen L rund 380 KB); eine gekürzte Darstellung der Pakete, die den ganzen Ausschnitt in der Schlange bleiben, wäre möglich, ist aber nicht gebaut. (5) Kein Lesetest der Beschriftungen; die Kopfzeile des Vergleichs („Ring A“, „Ring B“) ist fest, die Regel steht im Feldtitel. (6) Die Zählgrenze der Regel G ist in der Draufsicht nicht einstellbar.
* **Nicht Teil des Auftrags und nicht getan:** Commit, Push, Deploy, Website-Einbindung, Neuerzeugung von `ANIMATION.md` für diese Demo (die Schnittstelle steht im Kopf von `dzo_szene.py`).

## Draufsicht: Linux, Prüfwerkzeuge und Aussagenprüfung (Sitzung `hub-pruef`, 2026-12-08)

* **Linux (`demo_linux_check.py`, Docker, Python 3.12, frische Installation):** grün, 366 bestanden, 34 übersprungen (20 Skriptprüfungen der Draufsicht, weil der Container kein Node hat; 14 Tests, die Nachbarordner der Linie lesen und im Container fehlen, wie in der CI). Der Hash der Referenzszenen `HASH_REFERENZ` stimmt unter Linux. Kein Fehler, nichts am Code geändert. Damit ist Offen (1) oben erledigt.
* **Windows nach den Textänderungen:** 400 bestanden. `requirements_check.py --pip`, `text_lint.py --demos`, `readme_links.py`, `readme_test_counts.py check`: ohne Befund.
* Befunde der Textprüfung (nur neue Texte; A = falsche oder unbelegte Sachaussage, B = irreführend oder ohne Beleg, C = Schönheit): keine A-Befunde. B behoben: die Aussage „farbblind-taugliche Palette“ war nicht belegt (Farbwahrnehmung nicht simuliert) und steht nun als „Palette nach Okabe und Ito, ergänzt aus Tol, nicht auf Farbenblindheit geprüft; die Nummer steht zusätzlich im Paket, sobald es groß genug ist“ (README, Kommentar in der HTML-Seite, HTML-Kommentar). B behoben: die Überschrift der Vergleichstabelle nannte alle Zeilen „Zähler seit Beginn des Ausschnitts“, die Zeile „Rutschen voll jetzt“ ist aber ein Stand; die Überschrift sagt es nun. README: die Zeile „Nicht geprüft: Lauf unter Linux“ durch die Angabe des Linux-Laufs ersetzt (ohne Zahlen, damit der Claims-Test greift). Gegengeprüft: „bei s = 0 gibt es keine heißeste Rutsche“ gilt für alle fünf Regeln (G, K, Z, P, L, gerechnet). Geprüft ohne Befund: keine verbotenen Wörter der Projektregeln (Wortlisten der Sprachtests), „bewiesen/kippt“ in den neuen Texten, keine lokalen Pfade oder Benutzernamen in den neuen Dateien (nur die Standard-Fußzeile mit dem Namen des Portfolios), keine Aussage, die aus der Animation abgeleitet wird (die Texte sagen: ein einzelner Lauf, rechnet nichts). Barrierefreiheit (Lesen des Codes, kein Screenreader- oder Farbtest): Beschriftung zusätzlich zur Farbe (Nummer im Paket, Rand, Kreuz, Schraffur), Tastatur (Leertaste, Pfeile, Pos1, Ende, Plus, Minus; alle Bedienelemente erreichbar, sichtbarer Fokus), Reduce-Motion (kein Gleiten, Tempo 2), Hell und Dunkel mit eigener Palette, Absatz für Screenreader (Stand wird nicht laufend angesagt, `aria-live="off"`). 
* **Offen (B/C):** Punkte (2) bis (6) der Liste oben unverändert; zusätzlich: die Palette (C, siehe oben), der Rahmen der heißesten Rutsche ist gestrichelt und damit auch ohne Farbe erkennbar (geprüft im Code).
* Nicht getan: Commit, Push, Deploy.
