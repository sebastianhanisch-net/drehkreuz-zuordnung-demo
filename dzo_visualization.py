"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben; Beschriftungen als Text."""

import plotly.graph_objects as go

import dzo_constants as C

LAGEN_NAMEN = ("id", "P") + tuple("z%d" % i for i in range(1, 8))
REGELN_FOLGE = ("G", "K", "Z", "P", "L")


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_anteile(anteile_je_regel):
    """Anteil der Pakete je Rutsche (12 Rutschen) für die gegebenen Regeln (dict Regel -> Liste der Länge 12)."""
    fig = go.Figure()
    labels = ["R%d" % c for c in range(C.RUTSCHEN)]
    for regel, werte in anteile_je_regel.items():
        fig.add_trace(go.Bar(x=labels, y=[100 * v for v in werte], name=regel, marker_color=C.REGEL_FARBEN.get(regel, C.COLOR_GRAU),
                             hovertemplate="%{x}: %{y:.1f} %<extra>" + regel + "</extra>"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Anteil der Pakete (%)", rangemode="tozero")
    return _base(fig)


def build_lage_balken(werte, ytitel, farbe=None):
    """Ein Wert je Lage (neun Lagen derselben Last); die y-Achse beginnt bei 0, damit gleiche Balken auch gleich aussehen."""
    fig = go.Figure(go.Bar(x=list(LAGEN_NAMEN[: len(werte)]), y=list(werte), marker_color=farbe or C.COLOR_A, hovertemplate="Lage %{x}: %{y:.4g}<extra></extra>"))
    fig.update_xaxes(title_text="Lage der Last")
    fig.update_yaxes(title_text=ytitel, rangemode="tozero")
    return _base(fig, 280)


def build_verlust(je_s):
    """Verlust der Zählgrenze 3 und 4 gegen keine Grenze je s (Median über die Einstellungen, in %); je_s: dict s -> (v3, v4)."""
    xs = list(je_s)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=xs, y=[je_s[s][0] for s in xs], name="Grenze 3", marker_color=C.COLOR_B, hovertemplate="s = %{x}: %{y:.1f} %<extra>Grenze 3</extra>"))
    fig.add_trace(go.Bar(x=xs, y=[je_s[s][1] for s in xs], name="Grenze 4", marker_color=C.COLOR_A, hovertemplate="s = %{x}: %{y:.1f} %<extra>Grenze 4</extra>"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Zipf-Schiefe s", type="category")
    fig.update_yaxes(title_text="Durchsatzverlust gegen keine Grenze (%)", rangemode="tozero")
    return _base(fig)


def build_vorhersage(je_s):
    """Median von X / X_vor je s und Regel (je_s: dict s-Text -> Liste in der Reihenfolge G, K, Z, P, L) mit dem Band 0,85 bis 1,05."""
    xs = list(je_s)
    fig = go.Figure()
    for i, regel in enumerate(REGELN_FOLGE):
        fig.add_trace(go.Scatter(x=xs, y=[je_s[s][i] for s in xs], mode="lines+markers", name=regel, line=dict(color=C.REGEL_FARBEN[regel], width=2),
                                 hovertemplate="s = %{x}: %{y:.2f}<extra>" + regel + "</extra>"))
    for y in (0.85, 1.05):
        fig.add_hline(y=y, line=dict(color="rgba(120,120,120,0.7)", dash="dot"))
    fig.update_xaxes(title_text="Zipf-Schiefe s", type="category")
    fig.update_yaxes(title_text="Durchsatz geteilt durch Vorhersage", range=[0.7, 1.15])
    return _base(fig)


def build_gemischt(x_je_anordnung, regeln=("G", "L", "Lr", "Kl", "Lz")):
    """Durchsatz je Regel, beide Anordnungen nebeneinander (x_je_anordnung: dict 'A'/'B' -> dict Regel -> Durchsatz)."""
    fig = go.Figure()
    for anord, farbe in (("A", C.COLOR_A), ("B", C.COLOR_B)):
        fig.add_trace(go.Bar(x=list(regeln), y=[x_je_anordnung[anord][r] for r in regeln], name="Anordnung " + anord, marker_color=farbe,
                             hovertemplate="%{x}: %{y:.4f}<extra>Anordnung " + anord + "</extra>"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Durchsatz (Räumungen je Tick)", rangemode="tozero")
    return _base(fig)


def build_exakt(werte):
    """Exakter Durchsatz je Anteilspaar (dict Beschriftung -> Durchsatz)."""
    fig = go.Figure(go.Bar(x=list(werte), y=list(werte.values()), marker_color=C.COLOR_A, hovertemplate="%{x}: %{y:.6f}<extra></extra>"))
    fig.update_xaxes(title_text="Anteile der beiden Rutschen")
    fig.update_yaxes(title_text="Durchsatz (Räumungen je Tick)", rangemode="tozero")
    return _base(fig, 280)
