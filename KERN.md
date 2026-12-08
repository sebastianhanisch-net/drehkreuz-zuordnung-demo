# KERN.md: Modell und Kern von `drehkreuz-zuordnung-demo`

Diese Beschreibung ist vom Code unabhängig. Eine zweite Umsetzung allein nach diesem Text (etwa in `drehkreuz-gesamt-demo`) muss für jede Konfiguration in
`kern_abgleich_konfigs.json` genau die Zeilen aus `kern_abgleich_erwartet.json` liefern. Alle Zahlen im Text sind Festlegungen des Modells, keine Messungen.
Messungen und ihre Voraussetzungen stehen in `BAU_HYPOTHESEN.md`, `BAUSTAND.md` und der README.

## 1. Modell in einem Absatz

Pakete kommen an (Poisson je Tick), jedes hat ein Ziel (36 Ziele, Zipf-verteilt), jedes Ziel gehört zu einer von 12 Rutschen (die **Zuordnung**). Ein Ring von
60 Plätzen (Trays) dreht sich um einen Platz je Tick; k Eingabestellen legen Pakete auf freie Trays; jede Rutsche nimmt ein vorbeikommendes Paket ihres Ziels nur
dann, wenn sie weniger als q Pakete enthält (Kapazität q, ein Paket wird geräumt, die anderen warten). Sonst fährt das Paket eine Runde weiter (**Verpasser**).
Gemessen wird der Durchsatz (Räumungen je Tick) im Messfenster.

## 2. Parameter

| Name | Standard | Bedeutung |
|---|---|---|
| L | 60 | Plätze des Rings, ein Tick = ein Ringschritt |
| C | 12 | Rutschen |
| D | 36 | Ziele |
| s | 0 bis 1 (App) | Zipf-Exponent der Ziele: Gewicht des Ziels d (0-basiert) proportional zu (d+1)^(−s) |
| k | 4 | Eingabestellen |
| g | 4 | Mindestabstand in Ticks zwischen zwei Eingaben derselben Stelle |
| q | 1 bis 4 | Kapazität einer Rutsche (Pakete, die gleichzeitig in ihr sein dürfen, das geräumte eingeschlossen) |
| r | 8 bis 36 | mittlere Räumzeit in Ticks: eine ganze Zahl für alle Rutschen oder eine Liste je Rutsche |
| art | `geo` oder `det` | Räumzeit geometrisch verteilt (Werte 1, 2, 3, ... mit Mittel r) oder konstant r |
| rho | 1,2 (ρ_nom) | nominelle Auslastung; Ankunftsrate λ = rho · C / (Mittel der r) je Tick (in dieser Reihenfolge der Gleitkommaoperationen: `rho * C / (sum(r) / C)`) |
| lam | aus rho | Ankunftsrate je Tick, wenn angegeben, geht sie vor |
| T, warm, tail | 16000, 4000, 2000 | Lauflänge in Ticks, Anlaufzeit, Auslaufzeit der Kennzahlen |
| Zählgrenze | 3 bei G | höchstens so viele Ziele je Rutsche (nur Regel G und Lr/L-Varianten mit Grenze) |

**Orte** (Standardring L = 60, C = 12): Rutsche c steht auf Platz 5c + 2 (c = 0..11). Stelle j (j = 0..k−1) steht auf Platz
`(5 · ((j · C + k // 2) // k)) mod 60` (ganzzahlige Division, also auf halbe Schritte aufgerundet). Für k = 4: 0, 15, 30, 45; für k = 2: 0, 30; für k = 1: 0.
Der Abstand von Stelle zu Rutsche in Richtung der Drehung ist `(Platz der Rutsche − Platz der Stelle) mod 60`; er ist nie 0.

## 3. Der Ring und die Trays

Es gibt 60 Trays 0..59. Das Tray j steht im Tick t auf dem Platz `(j + t) mod 60`. Gleichwertig: Ein Paket, das im Tick t auf dem Platz p auf einem Tray liegt,
liegt im Tick t + 1 auf dem Platz p + 1 (mod 60). Die Rutsche auf Platz p sieht im Tick t das Tray `j = (p − t) mod 60`, ebenso eine Stelle.
Ein Tray enthält höchstens ein Paket. Ein Paket bleibt auf seinem Tray, bis seine Rutsche es entnimmt.

## 4. Ablauf eines Ticks t = 0, 1, 2, ..., T−1 (in genau dieser Reihenfolge)

1. **Räumungen enden.** Jede Rutsche, deren laufende Räumung im Tick t endet, gibt das geräumte Paket ab (Zeitstempel *geladen* = t, die Belegung n der Rutsche
   sinkt um 1). Enden mehrere Räumungen im selben Tick, in aufsteigender Rutschennummer. Ist die Rutsche danach noch belegt (n > 0), beginnt **im selben Tick** die Räumung des
   nächsten Pakets der Rutsche (Reihenfolge: in der Reihenfolge der Entnahme), sie endet im Tick t + d (d = nächste Räumzeit, siehe 6).
2. **Ankünfte.** Alle Pakete mit Ankunftszeit t kommen in der Reihenfolge ihrer Nummer hinten in die gemeinsame Warteschlange (FIFO) aller Stellen.
3. **Rutschen nehmen oder verpassen.** Für c = 0, 1, ..., C−1 in dieser Reihenfolge: Liegt auf dem Tray an der Rutsche c ein Paket, dessen Rutsche c ist, dann gilt:
   * n[c] < q: das Paket wird entnommen (Zeitstempel *entnommen* = t), das Tray ist frei, n[c] steigt um 1; war die Rutsche leer (n[c] = 1 danach), beginnt ihre Räumung
     im Tick t und endet im Tick t + d.
   * n[c] ≥ q: der Verpasser dieses Pakets wird um 1 gezählt, das Paket bleibt auf dem Tray (es kommt nach 60 Ticks wieder).
   Pakete anderer Rutschen auf dem Platz werden ignoriert.
4. **Stellen laden.** Für j = 0, 1, ..., k−1 in dieser Reihenfolge: Ist seit der letzten Eingabe dieser Stelle mindestens g Ticks vergangen (`t − letzte[j] ≥ g`; vor der
   ersten Eingabe gilt die Bedingung), das Tray an der Stelle (`(Platz − t) mod 60`) frei und die Warteschlange nicht leer, so wird das vorderste Paket der Schlange auf das
   Tray gelegt (Zeitstempel *eingegeben* = t, Stelle j, `letzte[j] = t`). Eine Stelle gibt je Tick höchstens ein Paket ein.
5. **Zählung.** Die Zahl der Pakete im System (angekommen und noch nicht geladen) wird für die Little-Summe `summe_n` zu dieser addiert (nach Schritt 4).

Räumungen, die im Tick T oder später enden, finden nicht mehr statt. Der Lauf endet nach dem Tick T−1; `t_ende = T`.

**Fenster:** `fenster` = Zahl der Räumungen (Zeitstempel *geladen*) mit `warm ≤ t < T`.

**Gleichstände.** Es gibt keine Zufallsgleichstände im Ablauf: alle Reihenfolgen oben sind fest (Rutschennummer, Stellenindex, Ankunftsnummer).

## 5. Zufall

**Generator SplitMix64** (64 Bit, alle Rechnungen modulo 2^64): `state += 0x9E3779B97F4A7C15`; `z = state`; `z = (z xor (z >> 30)) · 0xBF58476D1CE4E5B9`;
`z = (z xor (z >> 27)) · 0x94D049BB133111EB`; Ausgabe `z xor (z >> 31)`. Der Anfangszustand ist der Zufalls-Seed (modulo 2^64).
`random()` = (Ausgabe >> 11) / 2^53 (in [0, 1)). `below(n)` = Ausgabe mod n. `shuffle(liste)`: für i von len−1 abwärts bis 1: j = below(i + 1), tausche Plätze i und j.

**Strom** je (Zufalls-Seed, Zweck, Nummer): h₁ = erste Ausgabe von SplitMix64(Zufalls-Seed); h₂ = erste Ausgabe von SplitMix64(h₁ + Zweck); h₃ = erste Ausgabe von
SplitMix64(h₂ + Nummer) (Summen modulo 2^64); der Strom ist SplitMix64 mit Anfangszustand h₃.
Zwecke: 1 Ankunft, 2 Ziel, 3 Räumzeit, 4 Zuordnung (Regel Z), 6 Gleichstand (Regel Lz), 7 Raster, 8 Lage.

**Plattformfest:** weder `log` noch `exp` noch Potenzen in Gleitkomma. Gewichte und Tabellen werden mit Dezimalarithmetik von mindestens 50 Stellen
(im Kern: 60 Stellen, Rundung zur nächsten geraden Ziffer) berechnet und dann auf ganze Zahlen beziehungsweise double gerundet.

**Gewichte.** s wird über seine kürzeste Dezimalschreibweise gelesen (0,6 ist 0,6, nicht der nächste Binärwert). `roh[d] = (d+1)^(−s)` (für s = 0: 1), `w[d] = roh[d] / Σ roh`
in Dezimalarithmetik, danach auf das nächste double gerundet.

**Ziele der Pakete.** Strom (Zufalls-Seed, 2, 0). Für Paket i = 0, 1, ..., n−1 in Ankunftsreihenfolge: u = random(); Ziel = kleinster Index d mit u < cum[d], wobei
`cum[d]` die der Reihe nach in double addierte Summe `w[0] + ... + w[d]` ist; gibt es keinen, das letzte Ziel D−1. Die Rutsche des Pakets ist `zuordnung[Ziel]`.

**Ankünfte (offen).** Strom (Zufalls-Seed, 1, 0). Für jeden Tick t = 0..T−1 genau eine Ziehung v = (Ausgabe >> 11), also eine ganze Zahl in 0..2^53−1, und die Zahl
der Ankünfte in diesem Tick ist die Zahl der Schwellen der Tabelle `POIS(λ)`, die ≤ v sind. Die Pakete des Ticks bekommen aufeinanderfolgende Nummern.
`POIS(λ)`: λ als der exakte Wert des double (nicht der Dezimaltext). p₀ = e^(−λ); p_k = p_(k−1) · λ / k (jeder Schritt auf 60 Stellen gerundet); kumulativ K_k = p₀ + ... + p_k;
Schwelle T_k = ganzzahliger Teil von K_k · 2^53. Die Tabelle endet bei der ersten Schwelle mit T_k ≥ 2^53 − 1; diese Schwelle wird durch 2^53 ersetzt (so dass die
Ankunftszahl höchstens ihr Index ist). Für λ ≤ 0 besteht die Tabelle nur aus 2^53 (keine Ankünfte); die Ziehung je Tick findet trotzdem statt.

**Räumzeiten.** Rutsche c hat den Strom (Zufalls-Seed, 3, Nummer n_c); Standard n_c = c; mit der Liste `raeum_nr` ist n_c = `raeum_nr[c]`. Bei `det` ist jede Räumzeit r (keine Ziehung).
Bei `geo` wird je Räumzeit eine Ziehung v = (Ausgabe >> 11) verbraucht; Räumzeit = 1 + Zahl der Schwellen der Tabelle `GEO(r)`, die ≤ v sind. `GEO(r)`: q = 1 − 1/r;
u = 1; für j = 0, 1, 2, ...: u ← u · q (60 Stellen), T_j = ganzzahliger Teil von (1 − u) · 2^53 (also P(Räumzeit ≤ j + 1));
die Tabelle endet bei der ersten Schwelle ≥ 2^53 − 1 (ersetzt durch 2^53). Für r = 1 besteht sie nur aus 2^53: jede Räumzeit ist 1.
Die k-te Räumzeit einer Rutsche (k = 0, 1, ...) ist die k-te Ziehung ihres Stroms. Sie wird verbraucht, wenn die Räumung des k-ten entnommenen Pakets der Rutsche beginnt
(in Reihenfolge der Entnahme). Weil jede Ziehung eine Räumzeit ergibt, hängt das Präfix der Folge nicht von ihrer Länge ab.

**Folge je Rutsche im Abgleich:** Für den Abgleich wird je Rutsche c die Folge der Länge (Zahl der Pakete mit Rutsche c) + 1 vorab gezogen.

## 6. Zuordnungsregeln (Ziel → Rutsche)

Schnittstelle: `zuordnung(regel, w, seed = 0, C = 12, zaehlgrenze = None, speeds = None)` gibt eine Liste der Länge D zurück (die Rutsche je Ziel). `per = ceil(D / C)`.

* **LPT** (Longest Processing Time): Ziele nach (−Gewicht, Zielindex) sortiert. Für jedes Ziel in dieser Reihenfolge: unter den Rutschen, die weniger als die Zählgrenze
  Ziele haben (keine Einschränkung bei `None`), die mit der kleinsten Last, bei Gleichstand der kleinste Rang (Rang = Rutschennummer, außer bei Lz); Last der Rutsche += Gewicht (double, der Reihe nach).
  Mit `speeds` wählt sie stattdessen den kleinsten Wert (Last + Gewicht) · speeds[c], Gleichstand wie oben. Ist Zählgrenze · C < D, ist das ein Fehler.
* **G**: LPT mit Zählgrenze (Standard `per`, bei 36 und 12 also 3). **L**: LPT ohne Zählgrenze. **Lr**: LPT mit `speeds` (Räumzeiten je Rutsche), ohne Zählgrenze.
* **Lz**: wie L, Rang der Rutschen aus dem Strom (Zufalls-Seed, 6, 0): `perm = shuffle(0..C−1)`, `rang[perm[i]] = i`.
* **K**: Ziel d auf Rutsche `d // per` (die schwersten Ziele zusammen). **P**: Ziel d auf Rutsche `(5 · (d // per)) mod C` (nur wenn 5 und C teilerfremd; sonst Fehler).
* **Z**: `perm = [0..D−1]` mit dem Strom (Zufalls-Seed, 4, 0) gemischt; die Rutsche des Ziels `perm[i]` ist `i // per`.
* **Kl**: Rutschen nach (−speeds[c], −c) sortiert (`ordnung`); Ziel mit dem rg-ten Rang (nach (−Gewicht, Zielindex)) auf Rutsche `ordnung[rg // per]`.
* **Lage**: Eine Lage ist eine Permutation `perm` der Rutschen; die Zuordnung wird zu `perm[zuordnung[d]]`. Die neun Lagen zu einer Nummer nr: `[0..C−1]` (id), `[(5i) mod C]`,
  dann sieben zufällige: für k = 0..6 `shuffle([0..C−1])` mit dem Strom (Raster-Zufalls-Seed 12250, 8, 100 · nr + k).
  Das Räumzeitstrom-Argument `raeum_nr` ordnet die Folge einer Last ihrer Rutsche zu: `raeum_nr[perm[i]] = i` (die Folge bleibt an der Last, nicht am Platz).

**Lastmaß** u_max = max über c von (Summe der Gewichte der Ziele der Rutsche c) · r_c (Ticks je Paket). Untere Schranke u* = max(1 / Σ(1 / r_c), w_max · min r_c).
Vorhersage X_vor = min(λ, C / r, 1 / (m_max · r)) (m_max: größter Anteil einer Rutsche).

## 7. Ausgabe eines Laufs

Je Paket i (in Ankunftsreihenfolge, Nummern wie oben): `ind[i]` (Tick der Eingabe, −1 wenn nie), `disc[i]` (Tick der Entnahme, −1), `loaded[i]` (Tick der Räumung, −1),
`miss[i]` (Zahl der Verpasser bis zum Laufende), `stat[i]` (Stelle der Eingabe, −1). Außerdem `fenster`, `t_ende` = T, `summe_n`, `in_ring` (Pakete auf dem Ring am Laufende), `queue` (Pakete in
der Schlange am Laufende).

**Kennzahlen** (Messfenster `warm ≤ t < T`): `X = fenster / (T − warm)`. Auswahl `sel` = Pakete mit `warm ≤ ind ≤ T − tail`. `f` = Anteil der Auswahl mit `miss > 0`;
`verpasser` = Mittel von `miss` über `sel`; `ring` = Mittel von `disc − ind` über die Pakete von `sel` mit `disc ≥ 0`; `n_fenster` = |sel|. Ist `sel` leer, sind f, verpasser, ring nicht definiert (`null`).

## 8. Zeilen des Abgleichs

Eine Konfiguration (Schlüssel wie in `kern_abgleich_konfigs.json`): `seed, s, regel, zaehlgrenze, q, r, art, rho, lam, k, g, T, warm, tail, perm, raeum_nr, D, C, speeds`.
Fehlende Schlüssel haben die Standardwerte aus Abschnitt 2 (`lam` aus `rho`, `perm` und `raeum_nr` keine, `zaehlgrenze` bei G `per`). Die erwartete Zeile (Schlüssel in `kern_abgleich_erwartet.json`):

| Schlüssel | Inhalt |
|---|---|
| `zuordnung` | die Rutsche je Ziel (nach der Lage, wenn `perm` gegeben ist) |
| `lam` | Ankunftsrate (Gleitkomma, Vergleich auf 1e-12 relativ) |
| `n_pakete` | Zahl der Ankünfte in 0..T−1 |
| `ankuenfte_hash`, `ziele_hash`, `raeumzeiten_hash` | Hash der Ankunftszeiten, der Ziele, der Räumzeitfolgen (Liste je Rutsche, Länge Zahl der Pakete der Rutsche + 1) |
| `ind_hash`, `disc_hash`, `loaded_hash`, `miss_hash`, `stat_hash` | Hash der Zeitstempel- und Zählfolgen je Paket |
| `fenster`, `t_ende`, `summe_n`, `summe_miss`, `in_ring`, `queue` | ganze Zahlen |
| `kennzahlen` | `X, f, verpasser, ring, n_fenster` |

**Hash:** SHA-256 über den ASCII-Text der Folge: ganze Zahlen dezimal, durch Komma getrennt; eine verschachtelte Liste steht in eckigen Klammern (`[1,2],[3]` für `[[1,2],[3]]`); die Hash-Eingabe der Außenliste hat
keine äußeren Klammern. Die leere Folge hat den SHA-256 der leeren Zeichenkette.

## 9. Prüfer und exakte Kette (Kontrollen, nicht Teil der Zeilen)

* **Prüfer** (aus den Zeitstempeln, ohne den Simulator): Reihenfolge der Zeitstempel, Bilanz der Pakete, Ortsarithmetik der Runden (`entnommen − eingegeben = Abstand + 60 · Verpasser`), Tray-Belegung ohne Überlappung,
  Rutschenbelegung höchstens q, Verpasser nur bei voller Rutsche, Räumzeit aus dem Strom, Reihenfolge und Abstand der Eingaben, Arbeitsvollständigkeit der Stellen, Little-Identität bei Leerung.
* **Exakte Kette** des kleinsten Falls (eine gesättigte Stelle, Ring der Länge 6, zwei Rutschen auf 2 und 5, geometrische Räumzeit mit Abschluss je Tick 1/r): Zustand = (Ring, Belegung je Rutsche);
  Durchsatz = stationärer Erwartungswert der Räumungen je Tick.
* **Zweite Umsetzung** des Ring-Simulators auf dem Kern-Takt (`dzo_takt.py`, SimPy-Takt): bitgleiche Zeitstempel.

## 10. Bekannte Abweichungen zum Plan

* Ankünfte als Poisson je Tick aus Tabelle (eine Ziehung je Tick) statt Exponentialabständen (zu langsam bei plattformfestem Logarithmus).
* Geometrische Räumzeit über Inversionstabelle (eine Ziehung je Räumzeit) statt „Versuche bis Erfolg“.

## 11. Präzisierungen (aus `kern_zweit/LUECKEN.md`)

Eine zweite Umsetzung, nur nach diesem Text gebaut, nannte 33 Stellen, an denen mehrere Lesarten möglich waren. Dieser Abschnitt hält fest, wie der Kern sie liest; an den Festlegungen oben ändert er nichts.
„Im Abgleich belegt“ heißt: Die Zweitumsetzung wählte dieselbe Lesart und stimmte in allen 240 Konfigurationen mit den erwarteten Zeilen überein (`kern_zweit/VERGLEICH.md`), soweit die Konfigurationen die Stelle berühren.

* **Hash-Ausgabe (§8):** der Hexwert (`hexdigest`), 64 Zeichen, Kleinbuchstaben. Die ASCII-Eingabe hat keine Leerzeichen. Im Abgleich belegt. (Lücke 1)
* **Hashes der Folgen je Paket:** `ziele_hash` enthält den Zielindex je Paket (0 bis D−1), nicht die Rutschennummer. `ind_hash`, `disc_hash`, `loaded_hash`, `miss_hash`, `stat_hash` laufen über alle n Pakete in Ankunftsnummer, auch über
  Pakete ohne Eingabe (Wert −1). Die Folge der Räumzeiten je Rutsche in `raeumzeiten_hash` hat die Länge Zahl der Pakete der Rutsche (nach der Lage) + 1, auch bei `det` (dann die Konstante r[c] so oft);
  eine leere Innenliste kommt nicht vor. Im Abgleich belegt. (Lücken 2, 3, 4, 25)
* **Tabellen `POIS` und `GEO` (§5):** zwei Rundungen auf 60 Stellen je Schritt (erst p · λ, dann durch k). T_k ist der ganzzahlige Teil (Abschneiden) des auf 60 Stellen gerundeten Produkts mit 2^53. Die Tabelle endet bei der ersten Schwelle ≥ 2^53 − 1,
  die durch 2^53 ersetzt wird. Bei `GEO` beginnt u bei 1 und wird vor dem Schwellenwert mit q multipliziert (T_0 gehört zu u = q). λ geht als der exakte Wert des double ein. Im Abgleich belegt. (Lücken 5 bis 9)
* **Gewichte:** `(d+1)^(−s)` in 60 Stellen, die Summe der Reihe nach; s wird als kürzeste Dezimalschreibweise gelesen. Die Suche im Ziel ist „kleinster Index d mit u < cum[d]“, höchstens D−1; die Ziele werden mit eigenem Strom gezogen,
  also unabhängig von den Ankünften. Im Abgleich belegt. (Lücken 10 bis 12)
* **Regel Z:** `zuordnung[perm[i]] = i // per`. Im Abgleich belegt. (Lücke 13)
* **LPT mit `speeds`:** Verglichen wird das Paar (Wert, Rang) mit Wert = (Last + Gewicht) · speeds[c] als double; nur exakte Gleichheit des Werts entscheidet über den Rang. Die Last der gewählten Rutsche wächst nur um das Gewicht (ohne den Faktor `speeds`).
  Im Abgleich belegt. (Lücken 14, 16)
* **Zählgrenze:** Nur Regel G liest sie (bei `null` gilt `per`, bei einer Zahl diese Zahl, auch eine sehr große); bei allen anderen Regeln wird sie ignoriert. In den Konfigurationen des Abgleichs ist sie bei den anderen Regeln immer `null`;
  die Festlegung „bei den anderen Regeln ignoriert“ ist im Kern so, im Abgleich nicht belegt. (Lücke 15)
* **Lage und Räumzeiten (§6):** Mit `perm` gehören die Räumzeit-Mittel `r[c]` und der Strom `raeum_nr[c]` zur **Rutsche mit der Nummer c nach der Lage**; `speeds` dienen nur der Regel vor der Lage. `raeum_nr` wird wie gegeben benutzt und nicht aus `perm` berechnet.
  Dies ist die Stelle mit dem höchsten Risiko der Zweitumsetzung (Regel Lr mit Lage und ungleichen Räumzeiten); sie ist im Abgleich belegt. (Lücken 17, 18)
* **Ankunftsrate:** `lam` bei einer Liste r ist `rho * C / (sum(r) / C)` mit `sum` über die Liste; bei ganzer Zahl r ist r wie eine Liste mit C gleichen Werten, mit bitgleichem Ergebnis. Im Abgleich belegt. (Lücke 19)
* **Ausgabe:** `kennzahlen` enthält `X, f, verpasser, ring, n_fenster`; `null` bei leerer Auswahl `sel` (die Zeilen führen die fünf Felder zusätzlich flach). `ring`, `f` und `verpasser` sind Mittel als Summe durch Anzahl in Gleitkomma. Im Abgleich belegt. (Lücken 20, 21)
* **Auswahl `sel`:** `warm ≤ ind ≤ T − tail`; Pakete ohne Eingabe (`ind = −1`) fallen heraus, da warm ≥ 0. Im Abgleich belegt. (Lücke 22)
* **Räumungen (§4):** In einer Rutsche läuft höchstens eine Räumung; sie endet bei t + d mit d ≥ 1, eine Räumung beginnt und endet also nie im selben Tick. Die Räumzeit wird zu Beginn der Räumung gezogen (auch in Schritt 1 für das nächste Paket);
  bei `det` gibt es keine Ziehung. Im Abgleich belegt. (Lücken 23, 24)
* **Zählungen am Ende:** `summe_n` ist die Summe über die Ticks von „angekommen − geladen“ nach Schritt 4; geladen heißt Räumung beendet (Zeitstempel *geladen*), nicht Entnahme. `in_ring` und `queue` werden nach dem Tick T−1 gezählt;
  Pakete in Rutschen zählen weder bei `in_ring` noch bei `queue`. `fenster` zählt über *geladen* mit `warm ≤ t < T`. Im Abgleich belegt. (Lücken 26 bis 28)
* **Stelle vor der ersten Eingabe:** `t − letzte ≥ g` gilt dort immer. Im Abgleich belegt. (Lücke 29)
* **Zahl der Ziele D ≠ 36:** `per = ceil(D / C)` (bei D = 24 also 2), die Gewichte werden über die D Ziele neu normiert; Konfigurationen mit D = 24 stehen im Abgleich. Im Abgleich belegt. (Lücke 30)
* **Im Abgleich nicht berührt:** λ ≤ 0 (die Ziehung je Tick findet statt, die Tabelle besteht nur aus 2^53), ein Zufalls-Seed ab 2^64 (Strom-Nummern werden modulo 2^64 addiert) und die Fehlerfälle
  (Zählgrenze · C < D, P mit nicht teilerfremden 5 und C, unbekannte Regel, fehlende `speeds`; im Kern ein `ValueError`). Im Kern so festgelegt, im Abgleich nicht belegt. (Lücken 31 bis 33)
