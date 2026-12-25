"""Verdikt zur Ringfahrzeit für die Live-Rechnung: im Regime R (ρ_nom 0,5) ist die heißeste Rutsche nicht bei jeder Zuordnung überlastet, das Verdikt sagt dann, was gilt.
Eigenes Modul, damit die laufende App beim Nachladen von app.py nicht an einem alten `dzo_evaluation` scheitert."""

import dzo_evaluation as ev


def verdikt_ring_live(s, e, regime, r, null_pct, rang=None):
    """Wie `dzo_evaluation.verdikt_lage_ring` für eine Einstellung; e ist das Ergebnis von `dzo_live.lage_live`."""
    auslastung = e["lam"] * e["m_max"] * r                     # λ · größter Rutschenanteil · Räumzeit
    if regime == "R" and s != 0 and auslastung <= 1.0:
        return "info", ("Bei ρ_nom 0,5 ist die heißeste Rutsche mit dieser Zuordnung nicht überlastet (Auslastung %s %%). Die mittlere Ringfahrzeit schwankt über die 9 Lagen um %s %% "
                        "(Null bei s = 0: höchstens %s %%); nachweisbar in %s." % (
                            ev.zahl(100 * auslastung, 0), ev.zahl(e["spanne_ring_pct"]), ev.zahl(null_pct),
                            ev.zaehlung(1 if e["ring_nachweisbar"] else 0, 1, "Einstellung")))
    return ev.verdikt_lage_ring(s, e["spanne_ring_pct"], null_pct, regime, 1 if e["ring_nachweisbar"] else 0, 1, rang=rang, einheit="Einstellung")
