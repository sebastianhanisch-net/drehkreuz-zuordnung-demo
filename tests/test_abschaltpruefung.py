"""Abschaltprüfung: jeder neue Baustein, abgeschaltet, ergibt bitgleich den Vorgänger. Mit Abdeckung je Prüfart und Negativkontrolle (die Prüfung findet absichtlich gebrochene Bausteine).

Bausteine: Zählgrenze 3 (G gleich unabhängiger LPT), Zählgrenze unendlich (gleich L), Lage id (gleich K), Lr bei gleichen Räumzeiten (gleich L).
Prüfarten: Zuordnungstabelle, Zeitstempel des kurzen Laufs, Zufallsströme (Ankünfte und Ziele dürfen von der Zuordnung nicht abhängen)."""

import dzo_evaluation as ev
import dzo_messung as MS
import dzo_modell as M
import dzo_zuordnung as U

BAUSTEINE = ("zaehlgrenze3", "zaehlgrenze_inf", "lage_id", "lr_gleiche_raeumzeit")
ARTEN = ("zuordnung", "lauf", "strom")


def test_alle_bausteine_gleich_dem_vorgaenger_in_allen_pruefarten_mit_abdeckung():
    raster = ev.raster_a()
    z = MS.abschaltpruefung(raster, seeds=(12200, 12201))
    assert set(z) == {(b, a) for b in BAUSTEINE for a in ARTEN}                      # Abdeckung: 4 Bausteine mal 3 Prüfarten
    for (b, art), (n, abw) in z.items():
        erwartet = len(raster) * (2 if art != "zuordnung" else 1)
        assert n == erwartet, (b, art, n)
        assert abw == 0, (b, art, abw)


def test_negativkontrolle_gebrochene_zaehlgrenze_wird_in_zuordnung_und_lauf_gefunden():
    raster = ev.raster_a()
    falsch = {"zaehlgrenze4_statt_3": (lambda w, c: U.zuordnung("G", w, 0, 12, 4), lambda w, c: MS.lpt_referenz(w, 12, 3))}
    z = MS.abschaltpruefung(raster, bausteine=falsch)
    assert z[("zaehlgrenze4_statt_3", "zuordnung")][1] > 0
    assert z[("zaehlgrenze4_statt_3", "lauf")][1] > 0
    assert z[("zaehlgrenze4_statt_3", "strom")][1] == 0                                # die Ströme bleiben gleich: die Zuordnung ändert sie nicht


def test_negativkontrolle_gebrochene_lage_wird_gefunden():
    raster = ev.raster_a()
    falsch = {"lage_verschoben": (lambda w, c: U.lage_zuordnung(U.zuordnung("K", w, 0, 12), [(i + 1) % 12 for i in range(12)]),
                                  lambda w, c: U.zuordnung("K", w, 0, 12))}
    z = MS.abschaltpruefung(raster, bausteine=falsch)
    assert z[("lage_verschoben", "zuordnung")][1] == len(raster)
    assert z[("lage_verschoben", "lauf")][1] > 0


def test_negativkontrolle_zuordnungsabhaengiger_strom_wird_in_der_pruefart_strom_gefunden():
    def kaputt(sd, **kw):
        return M.eingaben(sd + hash(tuple(kw["assign"])) % 1000, **kw)                 # Zufalls-Seed hängt von der Zuordnung ab: genau die Falle, die die Prüfart finden soll

    raster = ev.raster_a()
    z = MS.abschaltpruefung(raster, eingaben_fn=kaputt)
    assert z[("zaehlgrenze3", "strom")][1] > 0 and z[("zaehlgrenze_inf", "strom")][1] > 0
    assert z[("zaehlgrenze3", "zuordnung")][1] == 0                                    # die Tabellen sind davon nicht betroffen
