# Welche Rutsche für welches Ziel? Zuordnung im Ringsorter – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-drehkreuz-zuordnung-demo.streamlit.app/)**

Fall-Demo für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (`demos.html`).
Sie zeigt in einem **ausgedachten Modell** eines Ringsorters (keine Branchendaten, Parameter selbst gesetzt, nicht an eine reale Anlage angebunden), wie die Zuordnung der Ziele zu den Rutschen den Durchsatz bestimmt.
Alle Zahlen sind Ergebnisse dieses Modells bei den genannten Einstellungen; sie sagen nichts über reale Anlagen.

## Kernfrage

Wenn Ziele ungleich oft vorkommen: Wie viel Durchsatz kostet eine schlechte Zuordnung der Ziele zu den Rutschen, und woran sieht man es vorab?

## Kern in drei Sätzen

Im Modell entscheidet die größte Auslastung einer Rutsche (Anteil mal Räumzeit), nicht die Lage der Last auf den Rutschen (gemessen an der Zuordnung K), über den Durchsatz (Voraussetzung: Rutschen gleichmäßig am Ring verteilt, Überlast ρ_nom 1,2, s ≥ 0,6, Räumzeitstrom je Lastrang; der Test der Vorhersage ist teilweise zirkulär, weil die heißeste Rutsche dort gesättigt ist).
Die Zählgrenze „höchstens drei Ziele je Rutsche“ kostet bei s ≥ 0,6 (Median über je 4 Einstellungen) je nach Schiefe zwischen 5,4 % (s = 1,0) und 19,2 % (s = 0,6) des Durchsatzes gegen keine Grenze, erklärt aber den Abstand der klumpenden Zuordnung K nicht (K liegt im Median 43,0 % unter G und 48,2 % unter L, bezogen auf den Durchsatz von G bzw. L).
Bei verschieden schnellen Rutschen verliert die lastblinde Regel „gleiche Last“ (L) gegen die räumzeit-bewusste Regel Lr: 28,0 % bzw. 50,9 % Durchsatz unter Lr, je nach Anordnung (im Median, bezogen auf Lr); Erwartungen, die in der Messung nicht eintrafen, stehen im Abschnitt „Nicht bestätigt“.

## Aufbau der App

* **Kopf:** Hinweis „ausgedachtes Modell, keine Branchendaten, Parameter selbst gesetzt, nicht an eine reale Anlage angebunden“, Annahmen (aufgeklappt), die Kernfragen mit gemessenen Verdikten.
* **🗺️ Draufsicht:** zwei Ringe nebeneinander mit zwei Zuordnungsregeln, als Animation, die das Protokoll der beiden Läufe abspielt (Abschnitt „Draufsicht“ unten).
* **Reiter E1 bis E5**, je mit gespeicherter Messung; E1 bis E4 mit einer Live-Rechnung auf Knopfdruck (Spinner, gecacht, kleinere Fassung der Vorrechnung), E5 rechnet Kette und Tick-Tabelle sofort:
  E1 Last statt Lage (Durchsatz und Ringfahrzeit über neun Lagen), E2 Zählgrenze (3, 4, 6, ∞), E3 gemischte Räumzeiten (Regeln L, Lr, Kl, Lz in zwei Anordnungen), E4 Lastmaß als Vorhersage (u_max und X_vor gegen den Durchsatz), E5 kleiner Fall (exakte Markow-Kette, Handbeispiel als Tick-Tabelle).
* **Bestätigung auf frischen Zufalls-Seeds:** jede Hypothese auf dem Hauptlauf und auf einer Bestätigung mit anderen Zufalls-Seeds, Urteil gegen vorab festgelegte Schwellen.
* **Nicht bestätigt**, 📐 **Mathematische Formulierung** (Lastmaß, Vorhersage, untere Schranke), Schnellstart-Presets und Permalink in der Seitenleiste.

## Draufsicht

Die Draufsicht spielt das Protokoll zweier Läufe ab, die sich nur in der Zuordnung der Ziele zu den Rutschen unterscheiden: Ring A hat die Zuordnungsregel der Seitenleiste, Ring B die Vergleichsregel (Standard: K gegen L). Beide Läufe nehmen die übrigen Regler der Seitenleiste (Zipf-Schiefe s, Kapazität q, Räumzeit), die Überlast ρ_nom 1,2 und einen Zufalls-Seed (der erste des Hauptlaufs, 12200) und zeigen 300 Ticks ab dem Beginn des Messfensters (Tick 4000). Ankünfte, Ziele und Räumzeitströme sind in beiden Ringen dieselben (gepaarte Zufallsströme, wie in den Reitern); die Regel G gilt dabei mit der Zählgrenze, die zu 36 Zielen auf 12 Rutschen gehört.

Der Ring dreht sich im Uhrzeigersinn um einen Platz je Tick; die 12 Rutschen liegen außen (ein Kästchen je Platz der Rutsche, dazu der Zustand ihres Räumers), die Eingabestellen und die Warteschlange innen. Pakete sind nach ihrer Zielrutsche eingefärbt (Palette nach Okabe und Ito, ergänzt aus Tol, nicht auf Farbenblindheit geprüft; die Nummer der Zielrutsche steht zusätzlich im Paket, sobald es groß genug ist); ein Paket, das an einer vollen Rutsche vorbeifährt (Verpasser), bekommt einen roten Rand mit der Zahl seiner Verpasser, die Rutsche zeigt kurz ein Kreuz, und eine volle Rutsche hat einen dicken roten Rand mit Schraffur. Die **heißeste Rutsche** (der größte Anteil der Pakete nach Zuordnung und Zipf-Schiefe, bei Gleichstand die kleinste Nummer; bei s = 0 gibt es keine) hat einen gestrichelten Rahmen; unter jedem Ring zeigt eine Liste den Anteil der Pakete je Rutsche und die Ziele je Rutsche. Eine Vergleichstabelle zählt für beide Ringe abgenommene und verladene Pakete, Verpasser, Rutschen-Ticks voll und volle Rutschen im gemeinsamen Takt. Bedienung: Abspielen und Pause, Einzelschritt in beide Richtungen, Neustart, Tempo, Tick-Schieber, Hervorheben einer Rutsche und Tastatur; reduzierte Bewegung wird respektiert, Hell und Dunkel folgen dem Streamlit-Design.

* **Die Draufsicht rechnet nichts**, sie spielt das Protokoll der Läufe ab; Zähler gelten nur für diesen Ausschnitt und sind keine Messung des Durchsatzes (die stehen in den Reitern und in der Bestätigung). Die Szene (`dzo_szene.py`) liest nur die Zeitstempel je Paket und die Zuordnung und leitet daraus ab, was aus ihnen folgt: den Platz auf dem Ring (der Ort eines Pakets im Tick t ist (Platz + t) mod L), die Ticks der Verpasser, den Beginn jeder Räumung, den Füllstand jeder Rutsche am Ende jedes Ticks und den Anteil je Rutsche. Der Kern bleibt unverändert.
* **Tests:** `tests/test_szene.py` prüft die Szene gegen den Lauf (jedes Paket genau einmal, Reihenfolge der Ereignisse, Ort jedes Pakets zu jedem Tick, Füllstand höchstens q und gleich der Zählung aus den Zeitstempeln, Zähler gleich den Zählern des Laufs, dem Prüfer und der Kennzahl der App, heißeste Rutsche gegen die Zuordnung und gegen die gezogenen Ziele, gleiche Ankünfte, Ziele und Räumzeitströme in beiden Ringen, Hash der Referenzszenen, Randfälle); `tests/test_draufsicht.py` prüft die Seite (selbstgenügend, einbettbar, das Skript mit Node gegen eine unabhängige Zählung, Last- und Vergleichsanzeige, Bedienung und reduzierte Bewegung; ohne Node überspringt sich die Skriptprüfung) und die Einbindung in die App.
* **Linux:** die Suite lief in einem Docker-Container (Python-Version und Installation wie in der CI) grün, darunter der Hash der Referenzszenen; die Skriptprüfung mit Node wurde dort übersprungen, weil der Container kein Node hat.
* **Nicht geprüft:** die laufende Animation in einem Browser mit eigener Bildschirmausgabe (das Skript läuft in Node gegen ein nachgebautes `document` und `window`, die Seite wurde im Browser nur angesehen) und die Lesbarkeit der Palette für Farbenblinde (die Nummer im Paket und die Beschriftung der Rutschen stehen zusätzlich da).

## Modell und Annahmen

Der vollständige Ablauf je Tick steht in `KERN.md`; eine zweite, nur nach dieser Beschreibung gebaute Umsetzung lieferte in 240 von 240 Konfigurationen dieselben Ergebnisse (`kern_zweit/VERGLEICH.md`).

* **Ring:** 60 Plätze, ein Ringschritt je Tick; 12 Rutschen auf den Plätzen 5c + 2; 4 Eingabestellen auf den Plätzen 0, 15, 30 und 45 mit mindestens 4 Ticks zwischen zwei Eingaben derselben Stelle; die Stellen werden je Tick in der Reihenfolge 0 bis 3 bedient (Konvention des Modells).
* **Ziele:** 36 Ziele mit Zipf-Gewicht 1/(d+1)^s; jedes Ziel gehört zu genau einer Rutsche; Rutschen und Ziele sind unteilbar.
* **Rutschen:** Kapazität q von 1 bis 4, ein Räumer je Rutsche, Räumzeit geometrisch verteilt oder konstant mit Mittel r; ist die Rutsche voll, fährt das Paket eine Runde weiter (Verpasser).
* **Zufluss:** Poisson-Ankünfte je Tick; für den Durchsatz ρ_nom 1,2, also Ankunftsrate 1,2 · 12 / mittlere Räumzeit (beim Paar (12, 36) ist das mit 0,60 Paketen je Tick weniger als die 0,67, die alle Rutschen zusammen räumen könnten; der gemessene Durchsatz liegt auch dort in allen vorgerechneten Läufen unter der Ankunftsrate, unter 0,59; in der Live-Rechnung kann er sie erreichen, etwa mit Lr bei s = 0,6, konstanter Räumzeit und q = 4); Lauflänge 16000 Ticks, davon 4000 Ticks Einschwingzeit.
* **Räumzeiten:** Mittel r = 16, 24 oder 32 Ticks (E1, E2, E4). In E3 räumt die Hälfte der Rutschen schnell, die andere langsam, Paare (schnell, langsam) = (16, 32) oder (12, 36) Ticks, Mittel 24; **Anordnung A:** gerade Rutschen schnell, **Anordnung B:** Rutschen 0 bis 5 langsam.
* **Lastmaß und Vorhersage (E4):** Lastmaß u_max = größter Anteil einer Rutsche mal ihre Räumzeit; Vorhersage X_vor = min(λ, C / r, 1 / (m_max · r)) (Ankünfte λ je Tick, Rutschenkapazität bei C = 12 Rutschen, Auslastungsgrenze der heißesten Rutsche mit dem größten Rutschenanteil m_max); ein Verhältnis X / X_vor von 0,85 bis 1,05 gilt als im Band. Abstände: „A liegt x % unter B“ heißt x = (X_B − X_A) / X_B, bezogen auf die bessere Regel B.
* **Regeln:** G = LPT (schwerste Ziele zuerst, jedes auf die Rutsche mit der kleinsten Last) mit höchstens 3 Zielen je Rutsche; L = LPT ohne Grenze; K = die schwersten Ziele zusammen; P = Last wie K, Rutschen am Ring verteilt; Z = Zufallsbelegung; Lr = LPT mit Räumzeiten; Kl = schwerste Ziele auf die langsamsten Rutschen; Lz = L mit zufälligem Gleichstand.
  LPT (Longest Processing Time) ist die Regel der Maschinenbelegung, nach der eine freie Maschine stets den längsten noch offenen Auftrag beginnt (Graham 1969); hier sind die Ziele die Aufträge und die Rutschen die Maschinen.
* **Gepaarte Vergleiche:** Ankünfte, Ziele und Räumzeitströme sind in allen verglichenen Läufen dieselben (Zufalls-Seed, Zweck und Nummer bestimmen den Strom, nicht die Zuordnung); Zählungen zählen Einstellungen, Zellen oder Paare, nie Läufe.
* **Zufalls-Seeds:** Hauptlauf 12200 bis 12207, Bestätigung 12210 bis 12217, Ringfahrzeit 12200 bis 12223 und 12224 bis 12247, Lage-Nachprobe 12200 bis 12231.

## Gemessene Kernfragen (Hauptlauf)

* **Last oder Lage?** Bei s ≥ 0,6 weichen 9 Lagen derselben Last (Regel K) in 12 Einstellungen im Durchsatz höchstens 0,12 % voneinander ab (32 Zufalls-Seeds, gepaarte Zufallsströme, Räumzeitstrom je Lastrang): Der Durchsatz hängt dann an der Last, nicht an ihrer Lage (für Rutschen, die gleichmäßig am Ring verteilt sind; hängt der Strom an der Rutschennummer, ist die Abweichung größer, siehe „Nicht bestätigt“).
* **Ringfahrzeit und Lage:** Ohne überlastete Rutsche schwankt die mittlere Ringfahrzeit über die 9 Lagen im Median um 41,7 % (Null bei s = 0: höchstens 1,7 %; nachweisbar in 12 von 12 Einstellungen): im Modell vereinbar mit der Fahrstrecke ab Stelle 0 (Rangkorrelation mit dem Fahrstreckenmaß mindestens 0,9 in 10 von 12 Einstellungen); der Mechanismus „Stelle 0 wird zuerst bedient“ ist ungeprüft (N1f verfehlt), eine Konvention des Modells.
* **Zählgrenze bei s = 0,6:** Bei s = 0,6 (Median über 4 Einstellungen, 8 Zufalls-Seeds) kostet die Grenze von 3 Zielen je Rutsche 19,2 % Durchsatz gegen keine Grenze; die Grenze von 4 kostet 0,0 %.
* **Zählgrenze bei s = 0,8:** Bei s = 0,8 (Median über 4 Einstellungen, 8 Zufalls-Seeds) kostet die Grenze von 3 Zielen je Rutsche 10,3 % Durchsatz gegen keine Grenze; die Grenze von 4 kostet 0,0 %.
* **Zählgrenze bei s = 1,0:** Bei s = 1,0 (Median über 4 Einstellungen, 8 Zufalls-Seeds) kostet die Grenze von 3 Zielen je Rutsche 5,4 % Durchsatz gegen keine Grenze; die Grenze von 4 kostet 0,0 %.
* **K gegen G und L:** K liegt im Median 43,0 % unter G (Zählgrenze 3, bezogen auf G) und 48,2 % unter L (ohne Zählgrenze, bezogen auf L); gegen L ist der Abstand größer in 12 von 12 Einstellungen: Die Zählgrenze erklärt den Abstand von K nicht.
* **Gemischte Räumzeiten:** Bei gemischten Räumzeiten liegt die lastblinde Regel L bei Gleichstand nach Rutschennummer im Median 28,0 % (Anordnung A) bzw. 50,9 % (Anordnung B) unter der r-bewussten Lr, bei zufälligem Gleichstand 35,8 % (Anordnungen A und B je 8 Zellen, zufälliger Gleichstand 16 Zellen, 8 Zufalls-Seeds).
* **Lastmaß als Vorhersage:** Bei ρ_nom 1,2 (Überlast, heißeste Rutsche gesättigt) und s ≥ 0,6 liegt der gemessene Durchsatz im Median bei 0,98 × Vorhersage (59 von 60 Paaren im Band 0,85 bis 1,05; die Paare sind keine unabhängigen Fälle).
* **Lastmaß bei geringer Schiefe:** Nicht bestätigt: Bei s ≤ 0,2 liegt der gemessene Durchsatz in 13 von 40 Paaren unter dem 0,85-fachen der Vorhersage (erwartet: mindestens die Hälfte); Median 0,91 × Vorhersage. Bei niedriger Schiefe begrenzt die heißeste Rutsche den Durchsatz nicht allein; das Verhältnis hängt stark von q ab, und die Formel kennt q nicht.

## Zahl und Test: alle Hypothesen mit Hauptlauf und Bestätigung

Die Schwellen standen vor der Messung fest (`BAU_HYPOTHESEN.md`, SHA-256 in `BAUSTAND.md`). Urteil „erfüllt“, „knapp erfüllt“ (Zählung genau auf der Schwelle, ohne Spielraum) oder „verfehlt“.
Jede Zahl der Tabelle steht in `data/*.json` (Rohdateien, ausgewertet mit `tools/dzo_urteile.py` nach `data/urteile.json`); `tests/test_claims.py` prüft jede Zeile gegen diese Daten und gegen die Verdikt-Funktionen der App.

| Nr | Aussage | Hauptlauf | Bestätigung | Urteil Hauptlauf / Bestätigung |
|---|---|---|---|---|
| Z1 | Zählgrenze 3 kostet Durchsatz gegen keine Grenze (Median über 12 Einstellungen, s ≥ 0,6) | Median 10,3 % (je s 0,6 / 0,8 / 1,0: 19,2 / 10,3 / 5,4 %) | Median 9,9 % (je s 0,6 / 0,8 / 1,0: 18,6 / 9,9 / 5,2 %) | erfüllt / erfüllt |
| Z2 | Zählgrenze 4 kostet nichts (12 Einstellungen, s ≥ 0,6) | Median 0,0 %, 12 von 12 höchstens 3 % | Median 0,0 %, 12 von 12 höchstens 3 % | erfüllt / erfüllt |
| Z3 | Durchsatz steigt mit der Grenze (3, 4, 6, ∞; 16 Einstellungen, s ≥ 0,4) | 16 von 16 monoton (Toleranz 1 %) | 16 von 16 monoton (Toleranz 1 %) | erfüllt / erfüllt |
| Z4 | Grenze 4 gibt andere Zuordnung als 3 (24 Einstellungen) | 16 von 24 verschieden; s = 0: 4 von 4 bitgleich | 16 von 24 verschieden; s = 0: 4 von 4 bitgleich | knapp erfüllt / knapp erfüllt |
| S | Stromtrennung: Ankünfte und Zielfolge gleich über alle Grenzen | 0 Abweichungen in 192 Konfigurationen | 0 Abweichungen in 192 Konfigurationen | erfüllt / erfüllt |
| V1 | Lastmaß sagt den Durchsatz voraus (s ≥ 0,6, Paare aus Einstellung und Regel) | 59 von 60 Paaren im Band (Median 0,98) | 59 von 60 Paaren im Band (Median 1,00) | erfüllt / erfüllt |
| V2 | Rangfolge der fünf Regeln folgt der Vorhersage (s ≥ 0,4) | 16 von 16 Einstellungen mit Rangkorrelation ≥ 0,8 | 16 von 16 Einstellungen mit Rangkorrelation ≥ 0,8 | erfüllt / erfüllt |
| V3 | Formel gilt bei s ≤ 0,2 nicht (erwartet: mindestens die Hälfte der Paare unter 0,85) | 13 von 40 Paaren unter 0,85 (Median 0,91) | 13 von 40 Paaren unter 0,85 (Median 0,92) | verfehlt (nicht bestätigt) / verfehlt (nicht bestätigt) |
| N3a | K liegt weit unter G und noch weiter unter L (12 Einstellungen) | K unter G 43,0 %, K unter L 48,2 % | K unter G 43,3 %, K unter L 48,2 % | erfüllt / erfüllt |
| N3b | K unter L größer als K unter G | 12 von 12 Einstellungen | 12 von 12 Einstellungen | erfüllt / erfüllt |
| N3c | Kosten der Zählgrenze (G unter L) | G unter L 10,3 % | G unter L 9,9 % | erfüllt / erfüllt |
| N3d | Z unter G in 10 bis 25 % und Z unter L in 18 bis 32 % | Z unter G 8,4 %, Z unter L 18,1 % | Z unter G 9,8 %, Z unter L 18,8 % | verfehlt (nicht bestätigt) / verfehlt (nicht bestätigt) |
| N4a | Vorhersage von „Z unter G“ aus dem Lastmaß auf höchstens 3 Pp genau | größter Abstand 2,0 Pp | größter Abstand 1,3 Pp | erfüllt / erfüllt |
| R1 | Lastblinde Regel L unter der r-bewussten Lr (16 Zellen, s ≥ 0,4) | L unter Lr 33,9 % (A 28,0 %, B 50,9 %) | L unter Lr 33,9 % (A 29,8 %, B 49,7 %) | erfüllt / erfüllt |
| R2 | G unter Lr (24 Zellen) | G unter Lr 40,5 %; Lr mindestens 99 % von G in 24 von 24 | G unter Lr 40,5 %; Lr mindestens 99 % von G in 24 von 24 | erfüllt / erfüllt |
| R3 | L fällt von Anordnung A zu B (s ≥ 0,6, 6 Grund-Einstellungen) | 6 von 6 (Abfall 26,3 bis 53,5 %) | 6 von 6 (Abfall 20,3 bis 49,8 %) | erfüllt / erfüllt |
| R4 | Lr ändert sich zwischen A und B höchstens 3 % | 6 von 6 | 6 von 6 | erfüllt / erfüllt |
| N2a | Zufälliger Gleichstand liegt zwischen A und B | Lz unter Lr 35,8 % zwischen A 28,0 und B 50,9 % | Lz unter Lr 37,3 % zwischen A 29,8 und B 49,7 % | erfüllt / erfüllt |
| N2b | Mit zufälligem Gleichstand schrumpft der Unterschied zwischen A und B, ohne ganz zu verschwinden (Schwelle: höchstens 10 Pp) | 6 von 6 innerhalb 10 Pp; L(B) höchstens 0,97 L(A) in 6 von 6 | 4 von 6 innerhalb 10 Pp; L(B) höchstens 0,97 L(A) in 6 von 6 | erfüllt / knapp erfüllt |
| N1a (Regime R) | Ringfahrzeit bei s = 0: Lage nicht nachweisbar (Null) | 0 von 4 nachweisbar | 0 von 4 nachweisbar | erfüllt / erfüllt |
| N1a (Regime N) | Ringfahrzeit bei s = 0: Lage nicht nachweisbar (Null) | 0 von 4 nachweisbar | 0 von 4 nachweisbar | erfüllt / erfüllt |
| N1b | Überlast, konstante Räumzeit, s ≥ 0,6: Lage nachweisbar in mindestens 5 Einstellungen | 1 von 6 nachweisbar (Median der Spanne 5,6 %) | 0 von 6 nachweisbar (Median der Spanne 5,0 %) | verfehlt (nicht bestätigt) / verfehlt (nicht bestätigt) |
| N1c | Überlast, geometrische Räumzeit, s ≥ 0,6: Lage nachweisbar in höchstens 2 Einstellungen | 3 von 6 nachweisbar (Median der Spanne 1,0 %) | 3 von 6 nachweisbar (Median der Spanne 0,9 %) | verfehlt (nicht bestätigt) / verfehlt (nicht bestätigt) |
| N1d | Ohne Überlast, s ≥ 0,6: Spanne der Ringfahrzeit mindestens 20 % und nachweisbar | Spanne ≥ 20 % in 10 von 12, nachweisbar in 12 von 12; Median 41,7 % (14,7 bis 80,9 %) | Spanne ≥ 20 % in 10 von 12, nachweisbar in 12 von 12; Median 42,3 % (14,9 bis 84,2 %) | knapp erfüllt / knapp erfüllt |
| N1e | Ohne Überlast, s = 0: Spanne höchstens 5 % | 4 von 4 höchstens 5 % (größte 1,7 %) | 4 von 4 höchstens 5 % (größte 1,6 %) | erfüllt / erfüllt |
| N1f | Anteil der Pakete an Stelle 0: mindestens 0,8 ohne Überlast, unter 0,5 bei Überlast | Median des Anteils an Stelle 0: 0,773 | Median des Anteils an Stelle 0: 0,781 | verfehlt (nicht bestätigt) / verfehlt (nicht bestätigt) |
| N1g | Ohne Überlast: Rangkorrelation Fahrstrecke gegen Ringfahrzeit mindestens 0,9 | 10 von 12 mit Rangkorrelation ≥ 0,9 (kleinster 0,80) | 10 von 12 mit Rangkorrelation ≥ 0,9 (kleinster 0,88) | knapp erfüllt / knapp erfüllt |
| N1f (Regime R) | Anteil der Pakete an Stelle 0 unter 0,5 bei Überlast | Median des Anteils an Stelle 0: 0,217 | Median des Anteils an Stelle 0: 0,216 | erfüllt / erfüllt |
| L1 (lastrang) | Durchsatz über 9 Lagen höchstens 2 % Abweichung in mindestens 10 von 12 Einstellungen; Räumzeitstrom am Lastrang; 8 Zufalls-Seeds | 12 von 12, größte Abweichung 0,2 % | 12 von 12, größte Abweichung 0,5 % | erfüllt / erfüllt |
| L1 (nummer) | Durchsatz über 9 Lagen höchstens 2 % Abweichung in mindestens 10 von 12 Einstellungen; Räumzeitstrom an der Rutschennummer; 8 Zufalls-Seeds | 6 von 12, größte Abweichung 5,9 % | 9 von 12, größte Abweichung 2,4 % | verfehlt (nicht bestätigt) / verfehlt (nicht bestätigt) |
| L3 (lastrang) | s = 0: Spanne des Durchsatzes höchstens 2 % in 4 von 4; Räumzeitstrom am Lastrang; 8 Zufalls-Seeds | 4 von 4, größte Spanne 0,8 % | 4 von 4, größte Spanne 1,4 % | erfüllt / erfüllt |
| L3 (nummer) | s = 0: Spanne des Durchsatzes höchstens 2 % in 4 von 4; Räumzeitstrom an der Rutschennummer; 8 Zufalls-Seeds | 4 von 4, größte Spanne 1,1 % | 4 von 4, größte Spanne 1,4 % | erfüllt / erfüllt |

## Abschaltprüfung

Je Baustein wird ein Verfahren „aus“ geschaltet und muss dann genau den Vorgänger liefern: Zählgrenze 3 gleich unabhängiger LPT mit 3, Zählgrenze ∞ gleich L, Lage id gleich K, Lr mit gleichen Räumzeiten gleich L.
Je Baustein und Prüfart: Zuordnungstabelle 24 Vergleiche, Zeitstempel eines Laufs 48 Vergleiche, Hash der Ströme 48 Vergleiche, jeweils 0 Abweichungen;
zusammen 480 Vergleiche, 0 Abweichungen. Negativkontrollen (gebrochene Zählgrenze, gebrochene Lage, zuordnungsabhängiger Strom) werden in `tests/test_abschaltpruefung.py` gefunden;
die Grenze 4 unterscheidet sich von Grenze 3 in 16 von 24 Einstellungen.

## Nicht bestätigt

Diese Erwartungen aus der Vormessung sind im Bau nicht eingetreten oder liegen ohne Spielraum auf der Schwelle. Sie stehen hier, weil sie die Aussagen oben begrenzen.

* **V3:** Die Vorhersage gilt bei s ≤ 0,2 nicht durchgängig schlechter: nur 13 von 40 Paaren (Hauptlauf) und 13 von 40 (Bestätigung) liegen unter dem 0,85-fachen der Vorhersage, erwartet war mindestens die Hälfte (Median 0,91 und 0,92).
* **N3d:** „Z unter G“ liegt im Median bei 8,4 % (Hauptlauf) und 9,8 % (Bestätigung), erwartet war 10 bis 25 %; „Z unter L“ bei 18,1 % und 18,8 % (erwartet 18 bis 32 %). Z ist eine Zufallsgröße; die Zahl hängt an den 8 Zufalls-Permutationen und am Bezugsverfahren.
* **N1b:** Bei Überlast und konstanter Räumzeit ist der Lage-Effekt auf die Ringfahrzeit nur in 1 von 6 (Hauptlauf) und 0 von 6 (Bestätigung) Einstellungen nachweisbar, erwartet waren mindestens 5.
* **N1c:** Bei Überlast und geometrischer Räumzeit ist der Lage-Effekt in 3 von 6 Einstellungen nachweisbar (beide Mengen), erwartet waren höchstens 2: „im Rauschen“ gilt dafür nicht; der Effekt ist klein (Median der Spanne 1,0 % und 0,9 %).
* **N1f:** Der Mechanismus „Stelle 0 wird zuerst bedient“ ist ungeprüft: Der Median des Anteils der Pakete an Stelle 0 ohne Überlast beträgt 0,773 (Hauptlauf) und 0,781 (Bestätigung), gefordert waren mindestens 0,8.
* **L1 an der Nummer:** Hängt der Räumzeitstrom an der Rutschennummer, ist die Abweichung des Durchsatzes über die Lagen nur in 6 von 12 (Hauptlauf, größte 5,9 %) und 9 von 12 (Bestätigung, größte 2,4 %) Einstellungen höchstens 2 % (8 Zufalls-Seeds); mit 32 Zufalls-Seeds 11 von 12, größte 2,3 %.
* **Knapp:** Genau auf der Schwelle, ohne Spielraum, liegen Z4 (16 von 24 in beiden Mengen, Schwelle 16), N1d (10 von 12, Schwelle 10, in beiden), N1g (10 von 12, Schwelle 10, in beiden; kleinster Wert 0,80 und 0,88) und N2b in der Bestätigung (4 von 6, Schwelle 4).

**Regel Z:** Zufallsbelegung; ein weiteres Stück der Linie nutzt andere Zufallsströme, Tabellen und Zahlen zu Z sind dort nicht Zufalls-Seed für Zufalls-Seed gleich; G, K, L und P sind gleich (getestet, solange dessen Ordner neben diesem liegt).

## Bewusst nicht enthalten

* Wege in der Halle: Das ist die Zuordnung von Relationen zu Toren mit dem Hallenweg als Ziel (QAP) in `dock-door-demo`; hier zählt die Last der Rutsche, nicht der Weg, und die Lage ist im Modell gleichgültig.
* Die **Lage der Rutschen selbst** in der Mehrstellen-Anlage: nur die Lage der Last auf gleichmäßig verteilten Rutschen ist gemessen; ungleiche Abstände oder Rutschen nahe bei einer Eingabestelle sind nicht untersucht.
* Eine andere Stellenreihenfolge als „Stelle 0 zuerst“ (Vermutung, nicht geprüft: sie könnte den Ringfahrzeit-Effekt der Lage bestimmen; die Reihenfolge wurde nicht variiert) und die Ringfahrzeit bei Teilüberlast zwischen den beiden Regimen.
* Teilung schwerer Ziele auf mehrere Rutschen, dynamisches Umordnen, andere Zielverteilungen als Zipf, Räumzeiten, die mit dem Ziel zusammenhängen, ungleiche Zielzahl.
* Überlaufrutsche und Rundenobergrenze, Spitzen und Fristen, Wechselwirkung mit anderen Teilen des Hubs, Lager: Themen weiterer Stücke der Linie, nicht dieser Demo.
* Eine exakte Kette für q = 2 bei drei Rutschen und für mehr als 3 Rutschen oder Ringe länger als 6; eine Vorhersage für gemischte Räumzeiten (u_max mit r-Liste) gegen den gemessenen Durchsatz.
* Reale Anlagen und Branchendaten; ein Beweis (die exakten Fälle sind klein).

## Quellen

* R. L. Graham (1969): *Bounds on multiprocessing timing anomalies.* SIAM Journal on Applied Mathematics 17(2), 416–429 (Regel „längster Auftrag zuerst“, Abschnitt 5).
* Alle Zahlen des Modells: eigene Messung mit diesem Modell, Zählweise je Aussage genannt; kein Wert stammt aus Branchendaten.

## Verifikation

* **Kern gegen Vorgänger:** Ring-Simulator gegen den Vorgänger ohne Rutschenbegrenzung, gegen `hub_sim` und gegen eine zweite Umsetzung auf dem Kern-Takt (`dzo_takt_modell.py`), bitgleich; unabhängiger Prüfer aus Zeitstempeln mit Negativkontrolle je Prüfart.
* **Handbeispiel:** alle 69 Prüfungen des Handbeispiels (`tests/test_handbeispiele.py`), in der App als Tick-Tabelle (E5).
* **Exakte Kette:** gegen die unabhängige Kette, gegen Bruchrechnung und gegen die Simulation (Fall q = 1: Abstand -0,012 %, z = -0,51; Fall q = 2: Abstand 0,024 %, z = 0,74; je 400 paarweise verschiedene Zufalls-Seeds).
* **Schnittstelle zu weiteren Stücken der Linie:** ein Test liest, wenn deren Ordner neben diesem liegt, die dortige Zuordnung (nur lesend) und vergleicht sie mit dieser: G, K, L und P gleich, Z erwartungsgemäß verschieden; ohne den Ordner (etwa in der CI) wird er übersprungen.
* **Aussagen:** `tests/test_claims.py` prüft jede Zahl dieser README gegen `data/*.json` und die Verdikt-Funktionen; `tests/test_verdicts.py` prüft jede Schwelle an ihrer Grenze; `tests/test_sprache.py` verbotene Wörter.
* **Presets und Oberfläche:** Presets vollständig und gültig, AppTest-Rauchtest, aktives Preset hervorgehoben, jede Regleränderung hebt die Markierung auf.
* **Draufsicht:** Szene gegen das Protokoll der Läufe (`tests/test_szene.py`), Seite und Skript (`tests/test_draufsicht.py`, `tests/draufsicht_pruefen.js`), Einbindung in die App.
* **Orakel:** `tests/test_oracle_drehkreuz_zuordnung.py` (unabhängige Kette, LPT gegen Aufzählung, untere Schranke).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: Kernfragen, Draufsicht, Reiter E1 bis E5, Bestätigung, Nicht bestätigt |
| `dzo_algorithm.py` | Schnittstelle des Kerns (`simuliere`) |
| `dzo_modell.py`, `dzo_takt_modell.py`, `dzo_takt.py` | Ring-Simulator, zweite Umsetzung auf dem Kern-Takt, Takt |
| `dzo_zufall.py`, `dzo_rng.py` | Zufallsströme (SplitMix64), Zipf-Gewichte, Tabellen |
| `dzo_zuordnung.py` | Regeln G, K, Z, P, L, Lr, Kl, Lz, Lagen, Lastmaß, untere Schranke |
| `dzo_pruefer.py`, `dzo_kette.py` | Prüfer aus Zeitstempeln, exakte Markow-Kette |
| `dzo_szene.py`, `dzo_draufsicht.html` | Draufsicht: Szene (JSON) aus dem Protokoll eines Laufs mit der Last der Zuordnung; selbstgenügende Seite mit Skript, die zwei Szenen abspielt |
| `dzo_evaluation.py`, `dzo_ring_hinweis.py` | Statistik, Raster, Verdikte als reine Funktionen |
| `dzo_messung.py` | Messfunktionen und Abschaltprüfung |
| `dzo_daten.py`, `dzo_live.py` | gespeicherte Messungen für App und Tests; Live-Rechnungen der App |
| `dzo_constants.py`, `dzo_presets.py`, `dzo_layout.py`, `dzo_visualization.py` | Regler, Presets, Permalink, Kopf, Plotly-Abbildungen |
| `KERN.md`, `kern_abgleich_*.json` | Beschreibung des Kerns und Abgleichszeilen |
| `kern_zweit/` | Lücken und Vergleich der blinden Zweitumsetzung |
| `BAU_HYPOTHESEN.md`, `BAUSTAND.md` | Hypothesen mit Schwellen (vor der Messung festgeschrieben), Stand des Baus |
| `data/` | vorgerechnete Messungen (Rohdateien und `urteile.json`) |
| `tools/` | Messläufe, Auswertung (`dzo_urteile.py`), Protokolle |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit-Bibliotheken (Streamlit ab Version 1.64 wegen `st.iframe`); Laufzeit plus pytest |
| `tests/` | 404 Tests: Kern, Zuordnung, Modell, Abschaltprüfung, Handbeispiel, Orakel, Claims, Presets, Layout, Oberfläche, Szene und Draufsicht |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Die Suite hat 404 Tests.

Gebaut mit Streamlit, Plotly, NumPy, SciPy und SimPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
