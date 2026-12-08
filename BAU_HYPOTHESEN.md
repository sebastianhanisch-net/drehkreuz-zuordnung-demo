# BAU_HYPOTHESEN: Erwartungen und Schwellen für den Bau von `drehkreuz-zuordnung-demo` (P2)

Stand 2026-12-08, geschrieben **vor dem ersten Messlauf des Baus** und danach nicht geändert; der SHA-256 dieser Datei steht in `BAUSTAND.md` (Zeile „BAU_HYPOTHESEN.md“), er wird vor jedem Messlauf neu gegen die Datei geprüft. Es gab davor nur Einzeltests der Bausteine (Handbeispiel, Bilanz, Laufzeit eines Laufs); keine Hypothese dieser Datei wurde damit geprüft.

**Was diese Datei ist.** Die Zahlen unten stammen aus den Vormessungen (`lagersimulation-planung\plaene\PLAN-P2-zuordnung.md` §2.2 und §9, Skripte `plaene\messungen\p2_*.py`, `vormessung\v2\`). Sie sind **Erwartungen mit Fundstelle, keine Ergebnisse der Demo**: Die Vormessungen rechneten mit numpy `default_rng`, der Bau rechnet mit SplitMix64 (`dzo_rng.py`, Ströme je Zufalls-Seed, Zweck, Nummer), mit Poisson-Ankünften je Tick aus einer Tabelle und mit Räumzeiten aus einer Tabelle (`KERN.md`). Jede Zahl der README kommt aus einer Messung der Demo, nie aus dieser Datei. Gleiches Modell (V2 §0 und §1), andere Zufallszahlen: gemessene Werte können um das Zufallsrauschen abweichen; Abweichungen werden in `BAUSTAND.md` als **bestätigt, verschoben oder widerlegt** benannt.

**Gemeinsame Voraussetzung.** Ring L = 60, 12 Rutschen an den Orten 5c + 2, vier Eingabestellen (Orte 0, 15, 30, 45, g = 4, gemeinsame Schlange), 36 Ziele mit Zipf-Gewicht 1/(d+1)^s, Rutschenkapazität q, ein Räumer je Rutsche, offener Lauf T = 16 000 Ticks, Einschwingzeit 4 000, Messfenster [4 000, 16 000), ρ_nom = 1,2 (Überlast; X ist dann die Kapazität unter der Zuordnung) wenn nicht anders genannt. Durchsatz X = beendete Räumungen je Tick im Fenster, Mittel über Zufalls-Seeds, Vergleiche gepaart (gleiche Ankünfte, Ziele und Räumzeitströme). **Zähleinheit jeder Zählung: Einstellungen (bzw. Zellen, Paare), nicht Läufe.**

## Zufalls-Seeds und Raster (vor dem Lauf festgelegt)

| Zweck | Zufalls-Seeds |
|---|---|
| Hauptlauf (M1 bis M4, N2, N3) | 12200 bis 12207 (8) |
| Bestätigung | 12210 bis 12217 (8) |
| Nachprobe Lage (Durchsatz, gepaart) | 12200 bis 12231 (32) |
| N1 Ringfahrzeit Hauptlauf / Bestätigung | 12200 bis 12223 / 12224 bis 12247 (je 24) |
| Z-Streuung N4 (nur Zuordnungen) | 12200 bis 12249 plus abgeleitete Permutationen (Strom Zweck „Zuordnung“) |
| Eingangsprüfung Kette gegen Simulation (Fall 1 / Fall 2) | 13000 bis 13399 / 13400 bis 13799 (je 400, außerhalb der reservierten 50, paarweise verschieden) |
| Raster A und B (Ziehung der Einstellungen) | Raster-Zufalls-Seed 12250 (eigener Zweck, nicht Messung) |

**Raster A (24 Einstellungen, ohne Doppelplätze):** je s ∈ {0; 0,2; 0,4; 0,6; 0,8; 1,0} vier Einstellungen mit q = 1, 2, 3, 4 je einmal (Reihenfolge zufällig), Räumzeitart je zweimal geometrisch und konstant, r ∈ {16, 24, 32} zufällig. Damit entfällt die Lücke der Vormessung (bei s = 0,6 fehlten q = 1 und 2).
**Raster B (12 Grund-Einstellungen × 2 Anordnungen = 24 Zellen):** s wie oben, je zwei Paare (16, 32) und (12, 36), Mittel 24, q und Art zufällig; Anordnung A: gerade Rutschen schnell, Anordnung B: Rutschen 0 bis 5 langsam.

## Erwartungen und Schwellen (Schwelle vorab; Erwartung = Wert der Vormessung mit Fundstelle)

Fundstelle „Plan §2.2“ = `PLAN-P2-zuordnung.md`, Tabelle der Hypothesen; „Plan §9“ = Aussagenliste.

| Nr | Hypothese und Schwelle | Erwartung (Vormessung) | Messung im Bau |
|---|---|---|---|
| **Z1** | s ≥ 0,6: z = 3 liegt im Median ≥ 5 % unter z = ∞ (12 Einstellungen); Verlust je s steigt von 0,6 über 0,8 zu 1,0 nicht (Reihenfolge 0,6 > 0,8 > 1,0 erwartet) | Median 9,5 % (je s 20,3 / 9,5 / 5,2 %), Bestätigung 9,7 %; Plan §2.2 Z1, §3 | S0 (Hauptlauf), S2 (Bestätigung) |
| **Z2** | s ≥ 0,6: z = 4 im Median ≤ 2 % unter z = ∞; ≤ 3 % in ≥ 9 von 12 | 0,0 %; 12 von 12; Plan Z2 | S0 |
| **Z3** | Monotonie X₃ ≤ X₄ ≤ X₆ ≤ X_∞ (Toleranz 1 %) in ≥ 12 von 16 (s ≥ 0,4) | 16 von 16; Plan Z3 | S0 |
| **Z4** | z = 4 verschieden von z = 3 in ≥ 16 von 24 Einstellungen; s = 0: alle z gleich und bitgleich in 4 von 4 | **16 von 24 (Schwelle 16: knapp)**, 4 von 4; Plan Z4. **Warnung:** Das Raster des Baus ist ein anderes (q gleichmäßig); die Zahl 16 ist keine Erwartung für den Bau, nur die Schwelle gilt. Verfehlt der Bau sie, heißt das „Z4 verschoben“, nicht Fehler | S0 |
| **S** | Stromtrennung: Hash von Ankünften und Zielfolge je (Einstellung, Zufalls-Seed) gleich über alle z und alle Lagen: 0 Abweichungen | 0 in 192 Konfigurationen; Plan S | S0 (Test) |
| **R1** | s ≥ 0,4: L liegt im Median ≥ 3 % unter Lr (16 Zellen) | 37,1 % (A 30,5 %, B 46,2 %); Plan R1 | S0/S2 |
| **R2** | G im Median ≥ 10 % unter Lr (24 Zellen); Lr ≥ 99 % von G in ≥ 22 von 24 | 36,8 %; 24 von 24 | S2 |
| **R3** | s ≥ 0,6: X_L(B) ≤ 0,97 · X_L(A) in ≥ 4 von 6 | 6 von 6 | S2 |
| **R4** | s ≥ 0,6: \|X_Lr(A) − X_Lr(B)\| ≤ 3 % in ≥ 5 von 6 | 6 von 6 | S2 |
| **L1** | s ≥ 0,6: größte Abweichung des Durchsatzes über 9 Lagen ≤ 2 % in ≥ 10 von 12 (Räumzeitstrom am **Lastrang**, 32 Zufalls-Seeds) | Nachprobe: 12 von 12, größte 0,14 % (Strom am Lastrang); **L1 im Hauptlauf mit Strom an der Nummer verfehlt (7 von 12), in der Bestätigung 10 von 12 (Schwelle 10: knapp)**; Plan §2.2 L1 und Nachprobe | S2 (mit Lastrang-Strom und mit Nummer-Strom beide gemessen) |
| **L3** | s = 0: Spanne von X über 9 Lagen ≤ 2 % in 4 von 4 | 3 von 4, größte 2,12 %: **verfehlt in der Vormessung** (Rauschen); erwartet wieder knapp | S2 |
| **V1** | s ≥ 0,6: X / X_vor in [0,85; 1,05] in ≥ 80 % der 60 Paare | 57 von 60 (95 %), Median 1,01; Plan V1 | S0 (M4) |
| **V2** | s ≥ 0,4: Rangkorrelation X_vor gegen X über 5 Regeln ≥ 0,8 in ≥ 12 von 16 | 16 von 16 | S0 (M4) |
| **V3** | s ≤ 0,2: X / X_vor < 0,85 in ≥ 50 % der 40 Paare | **13 von 40 (32 %): verfehlt**; Spanne 0,56 bis 1,07, Median 0,89; erwartet wieder verfehlt | S0 (M4) |
| **N1a** | Ringfahrzeit, Null s = 0 (4 Einstellungen): höchstens 1 nachweisbar (≥ 4 gepaarte Standardfehler) | 0 von 4 | S2 |
| **N1b** | Regime R (ρ_nom 0,5), konstante Räumzeit, s ≥ 0,6: nachweisbar in ≥ 5 von 7 und Median der Spanne ≥ 3 % | **2 von 7 (verfehlt)**; Median 5,2 % | S2 |
| **N1c** | Regime R, geometrische Räumzeit, s ≥ 0,6: nachweisbar in ≤ 2 von 5 | 0 von 5 | S2 |
| **N1d** | Regime N (heißeste Rutsche 50 %), s ≥ 0,6: Spanne ≥ 20 % in ≥ 10 von 12 und nachweisbar in ≥ 11 von 12 | 12 von 12 und 12 von 12; Median 45,1 % (31,0 bis 78,3 %) | S2 |
| **N1e** | Regime N, s = 0: Spanne ≤ 5 % in 4 von 4 | größte 2,5 % | S2 |
| **N1f** | Anteil der Pakete an Stelle 0, Median über 12: N ≥ 0,8, R < 0,5 | N 0,825; R 0,228 (N knapp) | S2 |
| **N1g** | Regime N: Spearman Fahrstreckenmaß gegen Ringfahrzeit über 9 Lagen ≥ 0,9 in ≥ 10 von 12 | 12 von 12 (kleinster 0,90) | S2 |
| **N2a** | Median Lz unter Lr (16 Zellen) zwischen L(A) und L(B) | Lz 34,8 % zwischen A 29,7 % und B 46,4 % | S0/S2 |
| **N2b** | 6 Grund-Einstellungen s ≥ 0,6: \|Lz(A) − Lz(B)\| ≤ 10 % in ≥ 4; L(B) ≤ 0,97 L(A) in ≥ 4 | 5 von 6; 6 von 6 | S2 |
| **N3a** | K unter G im Median in [38, 48] %, K unter L mindestens 3 Pp mehr | 42,8 % und 50,0 % | S0 |
| **N3b** | K unter L > K unter G in ≥ 11 von 12 | 12 von 12 | S0 |
| **N3c** | G unter L (Kosten der Zählgrenze) im Median in [5, 15] % | 10,5 % | S0 |
| **N3d** | Z unter G in [10, 25] % und Z unter L in [18, 32] % | **8,3 % (verfehlt)** und 18,0 % (Rand); Z ist eine Zufallsgröße, in zwei Mengen 16,5 % und 8,3 %; erwartet breit streuend | S0 |
| **N4a** | Vorhersage „Z unter G“ = 1 − m_G · Mittel(1 / m_Z) stimmt auf ≤ 3 Pp mit der Messung | 6 von 6, größter Abstand 2,1 Pp | S0 |
| **N4b** | Breite 5- bis 95-%-Quantil der 8er-Mittel von „Z unter G“ ≥ 5 Pp je s | 11,0 / 10,9 / 10,4 Pp | S2 |
| **X1** | exakte Kette (L = 6, 3 Rutschen, q = 1, Anteile 0,6 / 0,3 / 0,1): relative Spannweite über 6 Anordnungen ≤ 1e-6 | 3,6e-15; 0,488725087 für alle Anordnungen; bis 14 116 Zustände | S0 (scipy, übersprungen ohne) |
| **X2** | Handbeispiel (Teil E): L = 6, Rutschen 2 und 5, q = 1 und 2, Räumzeit geometrisch mit Mittel 3: X(0,5 / 0,5) = 0,484395 / 0,561101, X(0,7 / 0,3) = 0,439317 / 0,471729 auf 6 Stellen; L = 4 sechs Fälle derselbe Bruch | Handbeispiel (69 Prüfungen) und V2 H6f | S0 (Test, exakt) |
| **X3** | Simulation gegen Kette: je Fall **400 paarweise verschiedene Zufalls-Seeds**, 60 000 Ticks, \|relativer Abstand\| ≤ 0,3 % | beide z der Vormessung (40 Zufalls-Seeds) negativ (−1,13 und −0,70), knapp belegt; Plan §8, §9 A14 | S0 |
| **F1** | Zahl der Prüfungen: das Handbeispiel hat 69 Prüfungen, alle als Tests abgedeckt | `handbeispiele_P2.py` letzte Zeile | S0 (Test zählt) |
| **K1** | Abschaltprüfung: z = 3 gleich G (V2), z = ∞ gleich L (V2), Lage id gleich K, Lr mit gleichen Räumzeiten gleich L: 0 Abweichungen; **Negativkontrolle:** z = 4 unterscheidet sich von z = 3 | 0 Abweichungen in 48 Vergleichen (Plan §8) | S0 (Test) |
| **K2** | schneller Simulator bitgleich der zweiten Umsetzung auf dem unveränderten Kern-Takt (`dzo_takt.py`): 0 Abweichungen in 40 Konfigurationen | V2 K2 (0 Abweichungen) | S0 (Test) |
| **K3** | Prüfer aus Zeitstempeln: 0 Funde in 150 Läufen; der Prüfer findet bei jeder gezielt eingebauten Verfälschung (Negativkontrolle) den Fehler | V2 K3 | S0 (Test) |

## Erwartungen zur Zählweise (nicht Schwellen, nur Lesehilfe)

* **Z als Zufallsgröße:** „Z unter G“ liegt je 8er-Menge zwischen etwa 8 und 19 % (s = 0,6), die einzelne Zuordnung zwischen 1 und 32 % (5- bis 95-%-Quantil); der Bau zeigt kein einzelnes Ergebnis ohne Streuung.
* **X / X_vor bei s = 0** wird bei etwa 0,81 erwartet (Ring begrenzt, Plateau aus P1), bei s = 0,4 für L etwa 0,81, für G etwa 0,92.
* **L1 mit Strom an der Nummer** (nicht am Lastrang) wird wieder Rauschen zeigen (Abweichungen bis mehrere Prozent); mit Strom am Lastrang höchstens etwa 0,2 %.

## Was ausdrücklich nicht gemessen wird (steht später unter „Bewusst nicht enthalten“)

q = 2 der exakten Kette bei drei Rutschen; Lage der Rutschen in der Mehrstellen-Anlage; andere Stellenreihenfolge als „Stelle 0 zuerst“; ungleiche Zielzahl (z · C ≠ 36 als Messung); r-bewusste Vorhersage; Teilung schwerer Ziele; dynamisches Umordnen; reale Anlagen.
