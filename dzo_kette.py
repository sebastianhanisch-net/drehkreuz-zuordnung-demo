"""Exakte Markov-Kette des kleinsten Falls (Gegenprobe der Simulation, Experiment E5): gesättigte Eingabestelle, Ring in Raumlage, geometrische Räumzeit
(jede belegte Rutsche endet je Tick mit Wahrscheinlichkeit 1/r), Tick-Regeln wie in `dzo_modell` (drehen, Räumungen, Entnahme, Eingabe).

Zustand = (Ring: je Ort 0 leer oder Rutsche + 1, Belegung je Rutsche). Die Kette ist unabhängig von der Simulation geschrieben (kein Import aus `dzo_modell`).
Gleitkomma für die Zahlen der App (dicht gelöst bis `DICHT_MAX` Zustände, darüber mit scipy), Brüche (`fractions`) für kleine Fälle."""

import itertools
from fractions import Fraction

import numpy as np

DICHT_MAX = 2500


def zustandsraum(L, cpos, ps, q, r, ant, eins=1.0):
    """Erkundet alle erreichbaren Zustände. `eins` = 1.0 (Gleitkomma) oder Fraction(1) (Brüche); r ganzzahlig, Abschlusswahrscheinlichkeit 1/r.
    Gibt (Zustände, Zeilen {Folgezustand: Wahrscheinlichkeit}, erwartete Räumungen je Zustand, erwartete Verpasser je Zustand) zurück."""
    C = len(cpos)
    pc = eins / r
    start = (tuple([0] * L), tuple([0] * C))
    index = {start: 0}
    zust = [start]
    zeilen, erw_x, erw_v = [], [], []
    i = 0
    while i < len(zust):
        ring, n = zust[i]
        neu = (ring[-1],) + ring[:-1]
        belegt = [c for c in range(C) if n[c] > 0]
        zeile = {}
        ex = eins * 0
        ev = eins * 0
        for aus in itertools.product((0, 1), repeat=len(belegt)):
            pw = eins
            n2 = list(n)
            fertig = 0
            for c, a in zip(belegt, aus):
                if a:
                    pw = pw * pc
                    n2[c] -= 1
                    fertig += 1
                else:
                    pw = pw * (1 - pc)
            r2 = list(neu)
            verp = 0
            for c in range(C):
                if r2[cpos[c]] == c + 1:
                    if n2[c] < q:
                        r2[cpos[c]] = 0
                        n2[c] += 1
                    else:
                        verp += 1
            ex = ex + pw * fertig
            ev = ev + pw * verp
            folgen = [(c + 1, ant[c]) for c in range(C) if ant[c] != 0] if r2[ps] == 0 else [(None, eins)]
            for c1, pe in folgen:
                r3 = list(r2)
                if c1 is not None:
                    r3[ps] = c1
                z = (tuple(r3), tuple(n2))
                if z not in index:
                    index[z] = len(zust)
                    zust.append(z)
                zeile[index[z]] = zeile.get(index[z], eins * 0) + pw * pe
        zeilen.append(zeile)
        erw_x.append(ex)
        erw_v.append(ev)
        i += 1
    return zust, zeilen, erw_x, erw_v


def durchsatz(L, cpos, ps, q, r, ant):
    """Exakter Durchsatz (Räumungen je Tick) und Verpasser je Tick der gesättigten Stelle, in Gleitkomma. `ant[c]` = Wahrscheinlichkeit, dass das eingegebene
    Paket zur Rutsche c gehört. Gibt ein dict: X, verpasser, zustaende, rest (größter Fehler der stationären Gleichung)."""
    zust, zeilen, erw_x, erw_v = zustandsraum(L, cpos, ps, q, r, [float(a) for a in ant], 1.0)
    n = len(zust)
    if n <= DICHT_MAX:
        P = np.zeros((n, n))
        for i, z in enumerate(zeilen):
            for j, p in z.items():
                P[i, j] = p
        A = P.T - np.eye(n)
        A[0, :] = 1.0
        b = np.zeros(n)
        b[0] = 1.0
        pi = np.linalg.solve(A, b)
        rest = float(np.abs(P.T @ pi - pi).max())
    else:
        import scipy.sparse as sp
        import scipy.sparse.linalg as spl

        zeile_i, spalte_j, wert = [], [], []
        for i, z in enumerate(zeilen):
            for j, p in z.items():
                zeile_i.append(i)
                spalte_j.append(j)
                wert.append(p)
        P = sp.csr_matrix((wert, (zeile_i, spalte_j)), shape=(n, n))
        # Gleichung des Zustands 0 weglassen und pi[0] = 1 setzen (dünn besetzt bleibt dünn), danach auf Summe 1 normieren
        A = (P.T - sp.identity(n, format="csr")).tocsc()
        pi = np.ones(n)
        pi[1:] = spl.spsolve(A[1:, 1:].tocsc(), -A[1:, 0].toarray().ravel())
        pi = pi / pi.sum()
        rest = float(np.abs(P.T @ pi - pi).max())
    return {"X": float(pi @ np.array(erw_x)), "verpasser": float(pi @ np.array(erw_v)), "zustaende": n, "rest": rest}


def durchsatz_bruch(L, cpos, ps, q, r, ant):
    """Wie `durchsatz`, aber mit Brüchen (Gauß-Jordan über `fractions`; nur für kleine Zustandsräume, einige hundert Zustände). Gibt (Durchsatz als Fraction, Zustände, stationäre Verteilung als Liste von Fractions) zurück."""
    zust, zeilen, erw_x, _ = zustandsraum(L, cpos, ps, q, r, [Fraction(a) for a in ant], Fraction(1))
    n = len(zust)
    A = [[Fraction(0)] * (n + 1) for _ in range(n)]
    for i, z in enumerate(zeilen):
        for j, p in z.items():
            A[j][i] += p
    for i in range(n):
        A[i][i] -= 1
    A[0] = [Fraction(1)] * n + [Fraction(1)]
    for s in range(n):
        piv = next(k for k in range(s, n) if A[k][s] != 0)
        A[s], A[piv] = A[piv], A[s]
        inv = 1 / A[s][s]
        A[s] = [x * inv for x in A[s]]
        for k in range(n):
            if k != s and A[k][s] != 0:
                f = A[k][s]
                A[k] = [x - f * y for x, y in zip(A[k], A[s])]
    pi = [A[i][n] for i in range(n)]
    if sum(pi) != 1 or any(p < 0 for p in pi):
        raise ArithmeticError("stationäre Verteilung (Brüche) ist keine Verteilung")
    return sum(p * e for p, e in zip(pi, erw_x)), n, pi
