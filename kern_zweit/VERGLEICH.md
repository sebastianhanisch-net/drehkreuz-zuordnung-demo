# Vergleich Kern gegen blinde Zweitumsetzung (2026-12-08)

Verglichen: `kern_abgleich_erwartet.json` (Kern) gegen `zweit_ergebnis.json` (nur aus `KERN.md` gebaut, ohne Einsicht in `dzo_*.py`, Tests und Erwartungsdatei), alle Felder der Erwartungsdatei (Zuordnung, Last, Paketzahl, Hashes der Ströme und Zeitstempel, Fenster, t_ende, Kennzahlen; Gleitkommawerte mit Toleranz 1e-12 relativ).
Ergebnis: **240 von 240 Konfigurationen identisch**, 0 Abweichungen, kein Feld der Erwartungsdatei fehlte in der Zweitumsetzung.
Die Zweitumsetzung nannte 33 Lücken in `KERN.md` (`LUECKEN.md`), darunter als hohes Risiko die Kombination `perm` mit `r`-Liste (Nr. 17); keine führte zu einer Abweichung. Vergleich durch den Aufrufer, nicht durch den Bau-Helfer.
