"""Schnittstelle des Kerns (Beschreibung: KERN.md): Zuordnung, Eingaben, Lauf, Kennzahlen, Prüfer, exakte Kette und ein Lauf aus einer Konfiguration.

Alle Teile liegen in eigenen Modulen (Zufall: `dzo_zufall`, Zuordnung: `dzo_zuordnung`, Ring-Simulator: `dzo_modell`, Prüfer: `dzo_pruefer`, Kette: `dzo_kette`,
zweite Umsetzung auf dem Kern-Takt: `dzo_takt_modell`); diese Datei sammelt die Schnittstelle, die auch `drehkreuz-gesamt-demo` (P4) in eigener Kopie bietet."""

import hashlib

from dzo_kette import durchsatz as kette_durchsatz  # noqa: F401
from dzo_kette import durchsatz_bruch as kette_bruch  # noqa: F401
from dzo_modell import eingaben, kennzahlen_offen, lauf, lauf_offen, std_par  # noqa: F401
from dzo_pruefer import pruefe as pruefe_lauf  # noqa: F401
from dzo_zuordnung import REGELN, UNENDLICH, anteile, lage_zuordnung, lagen, lastmass, untere_schranke, vorhersage, zuordnung  # noqa: F401
from dzo_zufall import gewichte

KONFIG_STANDARD = {
    "seed": 12200, "s": 0.6, "regel": "G", "zaehlgrenze": None, "q": 2, "r": 24, "art": "geo", "rho": 1.2, "lam": None, "k": 4, "g": 4,
    "T": 16000, "warm": 4000, "tail": 2000, "perm": None, "raeum_nr": None, "D": 36, "C": 12,
}


def hash_liste(werte) -> str:
    """SHA-256 einer Liste ganzer Zahlen (oder verschachtelter Listen) in der Schreibweise des Abgleichs: Zahlen durch Komma getrennt, Listen in eckigen Klammern."""
    text = ",".join(hash_liste_text(x) for x in werte)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def hash_liste_text(x) -> str:
    if isinstance(x, (list, tuple)):
        return "[" + ",".join(hash_liste_text(y) for y in x) + "]"
    return str(int(x))


def simuliere(konfig: dict) -> dict:
    """Ein offener Lauf aus einer Konfiguration (Schlüssel wie KONFIG_STANDARD; speeds optional) mit allen Zwischengrößen für den Abgleich der Umsetzungen."""
    c = dict(KONFIG_STANDARD)
    c.update(konfig)
    C = c["C"]
    r = c["r"]
    r_vec = [r] * C if isinstance(r, int) else list(r)
    speeds = c.get("speeds")
    w = gewichte(c["s"], c["D"])
    assign = zuordnung(c["regel"], w, c["seed"], C, c["zaehlgrenze"], speeds)
    if c["perm"] is not None:
        assign = lage_zuordnung(assign, c["perm"])
    lam = c["lam"] if c["lam"] is not None else c["rho"] * C / (sum(r_vec) / C)
    kz, res, E = lauf_offen(c["seed"], s=c["s"], regel=c["regel"], q=c["q"], r=r, art=c["art"], rho=c["rho"], k=c["k"], g=c["g"],
                            zaehlgrenze=c["zaehlgrenze"], speeds=speeds, perm=c["perm"], raeum_nr=c["raeum_nr"], T=c["T"], warm=c["warm"],
                            tail=c["tail"], lam=lam, D=c["D"], C=C)
    return {
        "zuordnung": list(assign), "lam": lam, "n_pakete": len(E["arr"]), "ankuenfte_hash": hash_liste(E["arr"]), "ziele_hash": hash_liste(E["zd"]),
        "raeumzeiten_hash": hash_liste(E["svc"]), "fenster": res["fenster"], "t_ende": res["t_ende"],
        "ind_hash": hash_liste(res["ind"]), "disc_hash": hash_liste(res["disc"]), "loaded_hash": hash_liste(res["loaded"]), "miss_hash": hash_liste(res["miss"]),
        "stat_hash": hash_liste(res["stat"]), "summe_miss": sum(res["miss"]), "summe_n": res["summe_n"], "in_ring": res["in_ring"],
        "queue": res["queue"], "kennzahlen": kz,
    }
