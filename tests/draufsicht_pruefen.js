/* Prüft das Skript der Draufsicht ohne Browser:  node draufsicht_pruefen.js seite.html
   1. Auswertung je Szene zu vielen Zeiten gegen eine unabhängige Zählung aus den Rohfeldern der Pakete, Zeichnen gegen einen Ersatz-Zeichenkontext (nur endliche Zahlen).
   2. Last der Zuordnung: Anteil je Rutsche aus Zuordnung und Zielgewichten, heißeste Rutsche, Zuordnung der Pakete, Zeichnen des gestrichelten Rahmens.
   3. Bedienung: das Skript der Seite läuft gegen ein nachgebautes document/window (Abspielen, Einzelschritt, Neustart, Tempo, Schieber, Tastatur, reduzierte Bewegung),
      Lastliste je Ring und Vergleichstabelle bei zwei Ringen. */
"use strict";
var fs = require("fs");
var vm = require("vm");

var html = fs.readFileSync(process.argv[2], "utf-8");
function block(id) {
  var m = html.match(new RegExp('<script id="' + id + '"[^>]*>([\\s\\S]*?)</script>'));
  if (!m) { throw new Error("Block " + id + " fehlt"); }
  return m[1];
}
var fehler = [], pruefungen = 0;
function fordere(ok, text) { pruefungen++; if (!ok && fehler.length < 12) { fehler.push(text); } }

var texte = [], gezeichnet = { kreise: 0, striche: 0, gestrichelt: 0 };
function kontext() {
  var z = {};
  ["save", "restore", "beginPath", "closePath", "rect", "clip", "moveTo", "lineTo", "arc", "stroke", "fill", "fillRect", "strokeRect", "setTransform", "translate", "rotate"].forEach(function (n) {
    z[n] = function () {
      for (var i = 0; i < arguments.length; i++) {
        var a = arguments[i];
        if (typeof a === "number") { fordere(isFinite(a), n + " bekommt " + a); }
      }
      if (n === "arc") { gezeichnet.kreise++; }
      if (n === "stroke") { gezeichnet.striche++; }
    };
  });
  z.setLineDash = function (muster) { if (muster && muster.length) { gezeichnet.gestrichelt++; } };
  z.fillText = function (t, x, y) { texte.push(String(t)); fordere(isFinite(x) && isFinite(y), "fillText " + t + " " + x + " " + y); };
  z.measureText = function (t) { return { width: 6 * String(t).length }; };
  return z;
}

var daten = JSON.parse(block("daten"));
var modul = { exports: {} };
vm.runInNewContext(block("kern"), { module: modul, Math: Math, parseInt: parseInt, String: String });
var Kern = modul.exports;

function zaehle(sz, tk) {
  /* unabhängige Zählung aus den Rohfeldern */
  var z = { aufg: 0, abg: 0, vp: 0, ver: 0, schlange: 0, ring: 0, inhalt: [] }, c;
  for (c = 0; c < sz.kopf.C; c++) { z.inhalt.push(0); }
  sz.pakete.forEach(function (p) {
    if (p.ein !== null && p.ein >= sz.von && p.ein <= tk) { z.aufg++; }
    if (p.ab !== null && p.ab >= sz.von && p.ab <= tk) { z.abg++; }
    if (p.ve !== null && p.ve >= sz.von && p.ve <= tk) { z.ver++; }
    p.vp.forEach(function (v) { if (v >= sz.von && v <= tk) { z.vp++; } });
    if (p.an <= tk && (p.ein === null || p.ein > tk)) { z.schlange++; }
    if (p.ein !== null && p.ein <= tk && (p.ab === null || p.ab > tk)) { z.ring++; }
    if (p.ab !== null && p.ab <= tk && (p.ve === null || p.ve > tk)) { z.inhalt[p.ziel]++; }
  });
  return z;
}

daten.felder.forEach(function (feld) {
  var sz = feld.szene, kopf = sz.kopf, L = sz.ring.L, dauer = sz.bis - sz.von, t0 = sz.von - 1, s, c;
  Kern.vorbereiten(sz);
  fordere(sz.fuell.length === kopf.C && sz.fuell.every(function (l) { return l.length === dauer + 1; }), "Füllstandslänge");
  var vollSumme = 0;
  for (s = 0; s <= dauer; s++) {
    var tk = t0 + s;
    var z = Kern.auswerten(sz, tk), r = zaehle(sz, tk);
    fordere(z.tk === tk && z.f === 0 && z.s === s, "Zeit " + s);
    fordere(z.zaehler.aufgegeben === r.aufg && z.zaehler.abgenommen === r.abg && z.zaehler.verpasser === r.vp && z.zaehler.verladen === r.ver,
      "Zähler bei s=" + s + ": " + JSON.stringify(z.zaehler) + " gegen " + JSON.stringify(r));
    fordere(z.jetzt.schlange === r.schlange && z.jetzt.ring === r.ring, "Schlange/Ring bei s=" + s);
    var voll = 0;
    for (c = 0; c < kopf.C; c++) {
      fordere(z.rutschen[c].inhalt.length === r.inhalt[c] && z.rutschen[c].n === r.inhalt[c], "Füllstand Rutsche " + c + " bei s=" + s);
      if (!Kern.unbegrenzt(sz)) {
        fordere(z.rutschen[c].n <= kopf.q, "Füllstand über q");
        if (z.rutschen[c].n >= kopf.q) { voll++; if (s > 0) { vollSumme++; } }
      }
      fordere(!z.rutschen[c].aktiv || z.rutschen[c].n >= 1, "Räumer arbeitet ohne Paket");
    }
    fordere(z.jetzt.voll === voll, "volle Rutschen bei s=" + s);
    fordere(z.zaehler.vollTicks === vollSumme, "Rutschen-Ticks voll bei s=" + s + ": " + z.zaehler.vollTicks + " statt " + vollSumme);
    z.ring.forEach(function (e) {
      fordere(e.ort === Kern.mod(e.p.platz + tk, L), "Ort des Pakets " + e.p.nr);
      fordere(e.p.ein <= tk && (e.p.ab === null || e.p.ab > tk), "Paket auf dem Ring zu Unrecht");
      fordere(e.nm === e.p.vp.filter(function (v) { return v <= tk; }).length, "Verpasser des Pakets " + e.p.nr);
    });
    // jedes Paket mit Räumer-Segment: Räumer arbeitet genau im Segment
    for (c = 0; c < kopf.C; c++) {
      var im = sz.raeumer[c].some(function (a) { return a[0] <= tk && (a[1] === null || tk < a[1]); });
      fordere(z.rutschen[c].aktiv === im, "Räumer Rutsche " + c + " bei s=" + s);
    }
  }
  var ende = Kern.auswerten(sz, sz.bis - 1);
  fordere(ende.zaehler.aufgegeben === sz.summe.aufgegeben && ende.zaehler.abgenommen === sz.summe.abgenommen && ende.zaehler.verpasser === sz.summe.verpasser &&
    ende.zaehler.verladen === sz.summe.verladen && ende.zaehler.vollTicks === sz.summe.rutschen_ticks_voll, "Zähler am Ende gegen summe: " + JSON.stringify(ende.zaehler) + " " + JSON.stringify(sz.summe));
  fordere(ende.jetzt.schlange === sz.ende.schlange && ende.jetzt.ring === sz.ende.ring, "Stand am Ende gegen ende");
  fordere(ende.rutschen.every(function (rr, i) { return rr.n === sz.ende.rutschen[i]; }), "Rutschen am Ende");
  // Orte: bei jedem Verpasser und bei der Abnahme steht das Paket an der Rutsche, bei der Eingabe an der Stelle
  sz.pakete.forEach(function (p) {
    if (p.ein !== null) {
      fordere(Kern.mod(p.platz + p.ein, L) === sz.ring.spos[p.stelle], "Eingabeort Paket " + p.nr);
      p.vp.forEach(function (v) { fordere(Kern.mod(p.platz + v, L) === sz.ring.cpos[p.ziel], "Verpasserort Paket " + p.nr); });
      if (p.ab !== null) { fordere(Kern.mod(p.platz + p.ab, L) === sz.ring.cpos[p.ziel], "Abnahmeort Paket " + p.nr); }
    }
  });
  // Last der Zuordnung: Anteil je Rutsche unabhängig aus Zuordnung und Zielgewichten, heißeste Rutsche, Ziel jedes Pakets
  var erwartetHeiss = null;
  if (sz.last) {
    var last = sz.last, summe = [], groesster = -1, kleinster = 1e12;
    fordere(last.zuordnung.length === last.gewicht_ppm.length && last.anteil_ppm.length === kopf.C, "Länge der Last");
    for (c = 0; c < kopf.C; c++) { summe.push(0); }
    last.zuordnung.forEach(function (rutsche, d) { fordere(rutsche >= 0 && rutsche < kopf.C, "Rutsche des Ziels " + d); summe[rutsche] += last.gewicht_ppm[d]; });
    for (c = 0; c < kopf.C; c++) {
      fordere(Math.abs(summe[c] - last.anteil_ppm[c]) <= last.zuordnung.length / 2 + 1, "Anteil Rutsche " + c + ": " + summe[c] + " gegen " + last.anteil_ppm[c]);
      groesster = Math.max(groesster, last.anteil_ppm[c]);
      kleinster = Math.min(kleinster, last.anteil_ppm[c]);
    }
    fordere(Math.abs(last.anteil_ppm.reduce(function (a, b) { return a + b; }, 0) - 1000000) <= 20, "Anteile summieren sich auf 1");
    if (last.heiss === null) { fordere(groesster === kleinster, "keine heißeste Rutsche, aber ungleiche Anteile"); }
    else { fordere(last.anteil_ppm[last.heiss] === groesster && groesster > kleinster, "heißeste Rutsche ist nicht die mit dem größten Anteil"); erwartetHeiss = last.heiss; }
    fordere(Kern.heisseRutsche(sz) === last.heiss, "Kern.heisseRutsche");
    sz.pakete.forEach(function (p) { if (p.zd !== null) { fordere(last.zuordnung[p.zd] === p.ziel, "Zielrutsche des Pakets " + p.nr + " gegen die Zuordnung"); } });
    fordere(Kern.prozentText(253503) === "25,4 %" && Kern.prozentText(41391) === "4,1 %" && Kern.prozentText(1000000) === "100,0 %" && Kern.prozentText(0) === "0,0 %", "Prozenttext");
    fordere(Kern.beschreibung(sz, Kern.auswerten(sz, t0 + 5)).indexOf("Heißeste Rutsche") > 0 === (last.heiss !== null), "Heißeste Rutsche im Text für Screenreader");
  } else { fordere(Kern.heisseRutsche(sz) === null, "ohne Last keine heißeste Rutsche"); }
  // Zeichnen: Zwischenstände, drei Breiten, hell und dunkel, mit und ohne Hervorhebung
  for (var i = 0; i <= 24; i++) {
    var t = t0 + dauer * i / 24 + (i % 3) * 0.37 * (i < 24 ? 1 : 0);
    var zz = Kern.auswerten(sz, t);
    fordere(zz.t >= t0 && zz.t <= sz.bis - 1, "Zeit liegt im Ausschnitt");
    fordere(zz.ring.every(function (e) { return isFinite(e.ort) && e.ort >= 0 && e.ort < L; }), "Ort endlich");
    [300, 560, 900].forEach(function (w) {
      [false, true].forEach(function (dunkel) {
        [-1, 0].forEach(function (hervor) {
          texte = [];
          gezeichnet.gestrichelt = 0;
          Kern.zeichneFeld(kontext(), w, Kern.hoehe(w), sz, zz, Kern.palette(dunkel), { hervor: hervor, reduziert: (i % 2) === 0 });
          fordere(gezeichnet.gestrichelt === (erwartetHeiss === null ? 0 : 2), "gestrichelte Rahmen der heißesten Rutsche: " + gezeichnet.gestrichelt);
          fordere(texte.some(function (x) { return /^Warteschlange: \d+$/.test(x); }), "Warteschlange beschriftet");
          fordere(texte.indexOf("E1") >= 0, "Beschriftung der Eingabestellen");
          fordere(texte.filter(function (x) { return /^R\d+$/.test(x); }).length === kopf.C, "Rutschenbeschriftungen");
        });
      });
    });
  }
  // Legende
  ["paket", "verpasser", "kreuz", "rutsche", "voll", "heiss", "raeumer-arbeitet", "raeumer-frei", "stelle", "schlange"].forEach(function (art) { Kern.symbol(kontext(), art, 44, 30, Kern.palette(false)); });
  fordere(gezeichnet.kreise > 0 && gezeichnet.striche > 0, "es wurde gezeichnet");
  fordere(Kern.beschreibung(sz, Kern.auswerten(sz, t0 + 5)).indexOf("Rutsche " + kopf.C + ":") > 0, "Text für Screenreader");
});

// Bedienung
function element(tag) {
  var e = { tagName: String(tag).toUpperCase(), children: [], attrs: {}, listeners: {}, style: {}, value: "", max: "", open: false, textContent: "", clientWidth: 560 };
  e.appendChild = function (c) { e.children.push(c); return c; };
  e.setAttribute = function (k, v) { e.attrs[k] = String(v); };
  e.getAttribute = function (k) { return e.attrs[k]; };
  e.addEventListener = function (n, f) { (e.listeners[n] = e.listeners[n] || []).push(f); };
  e.classList = { add: function () {} };
  e.getContext = kontext;
  e.querySelectorAll = function (name) {
    var aus = [];
    (function suche(k) { k.children.forEach(function (c) { if (c.tagName === name.toUpperCase()) { aus.push(c); } suche(c); }); })(e);
    return aus;
  };
  return e;
}
function bedienung(reduziert) {
  var ids = {};
  ["b-anfang", "b-zurueck", "b-spiel", "b-vor", "regler", "zeit-text", "felder", "vergleich", "legende", "legendenkasten", "sr-text", "farben", "daten"].forEach(function (id) {
    ids[id] = element(id === "daten" ? "script" : "div");
  });
  ids.tempo = element("select");
  ["2", "5", "10", "20", "40"].forEach(function (v) { var o = element("option"); o.value = v; ids.tempo.appendChild(o); });
  ids.tempo.value = "10";
  ids.hervor = element("select");
  ids.vergleich.hidden = true;
  ids.daten.textContent = block("daten");
  var rahmen = null;
  var dokument = element("document");
  dokument.getElementById = function (id) { return ids[id]; };
  dokument.createElement = element;
  dokument.documentElement = element("html");
  var fenster = { requestAnimationFrame: function (f) { rahmen = f; }, addEventListener: function () {}, devicePixelRatio: 1 };
  if (reduziert !== undefined) { fenster.matchMedia = function () { return { matches: reduziert }; }; }
  vm.runInNewContext(block("ui"), { document: dokument, window: fenster, Kern: Kern, Math: Math, JSON: JSON, Date: Date, Number: Number, String: String, Object: Object });
  var jetzt = 0;
  var t = {
    ids: ids, dokument: dokument,
    klick: function (id) { ids[id].listeners.click.forEach(function (f) { f(); }); },
    bild: function (ms) { jetzt += ms; var f = rahmen; rahmen = null; f(jetzt); },
    taste: function (key, extra) {
      var ev = { key: key, code: key === " " ? "Space" : key, target: { tagName: "BODY" }, shiftKey: false, ctrlKey: false, metaKey: false, altKey: false, verhindert: false, preventDefault: function () { this.verhindert = true; } };
      Object.keys(extra || {}).forEach(function (k) { ev[k] = extra[k]; });
      (dokument.listeners.keydown || []).forEach(function (f) { f(ev); });
      return ev;
    }
  };
  return t;
}
var dauer = Math.min.apply(null, daten.felder.map(function (f) { return f.szene.bis - f.szene.von; }));

function nachKlasse(knoten, klasse) {
  return knoten.children.filter(function (k) { return k.attrs["class"] === klasse; });
}
function pruefeLastliste(ids, name) {
  /* je Feld mit Last: eine Zeile je Rutsche, die heißeste mit Klasse heiss und ★, Anteil als Text */
  daten.felder.forEach(function (feld, i) {
    var sz = feld.szene, wurzel = ids.felder.children[i], bloecke = nachKlasse(wurzel, "lastblock");
    if (!sz.last) { fordere(bloecke.length === 0, name + ": Lastliste ohne Last"); return; }
    fordere(bloecke.length === 1, name + ": Lastblock je Feld");
    var zeilen = nachKlasse(bloecke[0], "lastliste")[0].children, c;
    fordere(zeilen.length === sz.kopf.C, name + ": Zeilen der Lastliste");
    for (c = 0; c < sz.kopf.C; c++) {
      var zeile = zeilen[c], anteil = nachKlasse(zeile, "anteil")[0].textContent, hot = c === sz.last.heiss;
      fordere((zeile.attrs["class"] === "heiss") === hot, name + ": Klasse heiss in Zeile " + c);
      fordere(anteil === Kern.prozentText(sz.last.anteil_ppm[c]) + (hot ? " ★" : ""), name + ": Anteilstext Zeile " + c + ": " + anteil);
    }
  });
}
function pruefeVergleich(ids, name) {
  /* zwei Ringe: Tabelle mit Zählern beider Ringe und der Differenz B − A, gleich den Zählern aus der Auswertung; ein Ring: Tabelle versteckt */
  if (daten.felder.length < 2) { fordere(ids.vergleich.hidden === true, name + ": Vergleich bei einem Ring versteckt"); return; }
  fordere(ids.vergleich.hidden === false, name + ": Vergleich sichtbar");
  var tabelle = ids.vergleich.children.filter(function (k) { return k.tagName === "TABLE"; })[0];
  fordere(!!tabelle && tabelle.children.length === 6, name + ": Zeilen der Vergleichstabelle");
  var z = daten.felder.map(function (f) { return Kern.auswerten(f.szene, f.szene.von - 1 + dauer); });
  var soll = [["abgenommen"], ["verladen"], ["verpasser"], ["vollTicks"], ["voll"]];
  soll.forEach(function (s, k) {
    var wert = function (zz) { return s[0] === "voll" ? zz.jetzt.voll : zz.zaehler[s[0]]; };
    var a = wert(z[0]), b = wert(z[1]), d = b - a, zeile = tabelle.children[k + 1].children;
    fordere(zeile[1].textContent === String(a) && zeile[2].textContent === String(b), name + ": Vergleich " + s[0] + " " + zeile[1].textContent + "/" + zeile[2].textContent + " gegen " + a + "/" + b);
    fordere(zeile[3].textContent === (d > 0 ? "+" + d : d < 0 ? "\u2212" + (-d) : "0"), name + ": Unterschied " + s[0] + ": " + zeile[3].textContent);
  });
}

[undefined, false, true].forEach(function (reduziert) {
  var u = bedienung(reduziert), ids = u.ids, name = "Bedienung (reduziert=" + reduziert + ")";
  u.bild(16);
  fordere(ids.felder.children.length === daten.felder.length, name + ": Felderzahl");
  fordere(ids.regler.max === String(dauer), name + ": Reglerende " + ids.regler.max);
  fordere(ids["zeit-text"].textContent === "Anfang", name + ": Startzeit " + ids["zeit-text"].textContent);
  fordere(ids.hervor.children.length === daten.felder[0].szene.kopf.C, name + ": Hervorheben-Auswahl");
  fordere(ids.farben.children.length === daten.felder[0].szene.kopf.C, name + ": Farbliste");
  fordere(ids.tempo.value === (reduziert ? "2" : "10"), name + ": Starttempo " + ids.tempo.value);
  var vorgabe = daten.felder[0].szene.kopf.hervor;
  if (typeof vorgabe === "number") { fordere(ids.hervor.value === String(vorgabe), name + ": Vorgabe kopf.hervor " + ids.hervor.value); }
  var tempo = reduziert ? 2 : 10;
  pruefeLastliste(ids, name);
  u.klick("b-spiel"); u.bild(16);
  fordere(ids["b-spiel"].textContent === "Pause", name + ": Knopf zeigt Pause");
  for (var i = 0; i < 50; i++) { u.bild(100); }                    // 5 s Echtzeit
  var lauf = Number(ids.regler.value);
  fordere(lauf >= 5 * tempo - 1 && lauf <= 5 * tempo + 1, name + ": nach 5 s Wiedergabe steht der Schieber bei " + lauf);
  fordere(/^Tick \d+ von \d+$/.test(ids["zeit-text"].textContent), name + ": Zeittext " + ids["zeit-text"].textContent);
  u.klick("b-spiel"); u.bild(16);
  fordere(ids["b-spiel"].textContent === "Abspielen", name + ": Knopf zeigt Abspielen");
  var s = Number(ids.regler.value);
  fordere(Math.abs(s - lauf) <= 1, name + ": Pause hält bei einem ganzen Tick (" + lauf + " nach " + s + ")");
  u.klick("b-vor"); u.bild(16);
  fordere(Number(ids.regler.value) === s + 1, name + ": +1 Tick (" + s + " nach " + ids.regler.value + ")");
  u.klick("b-zurueck"); u.klick("b-zurueck"); u.bild(16);
  fordere(Number(ids.regler.value) === s - 1, name + ": -1 Tick");
  u.klick("b-anfang"); u.bild(16);
  fordere(Number(ids.regler.value) === 0 && ids["zeit-text"].textContent === "Anfang", name + ": Neustart");
  u.klick("b-zurueck"); u.bild(16);
  fordere(Number(ids.regler.value) === 0, name + ": nicht vor den Anfang");
  ids.regler.value = String(dauer); ids.regler.listeners.input.forEach(function (f) { f(); }); u.bild(16);
  fordere(ids["zeit-text"].textContent === "Tick " + dauer + " von " + dauer, name + ": Schieber ans Ende");
  pruefeVergleich(ids, name);
  u.klick("b-vor"); u.bild(16);
  fordere(Number(ids.regler.value) === dauer, name + ": nicht über das Ende");
  u.klick("b-spiel"); u.bild(16); u.bild(100);
  fordere(Number(ids.regler.value) < 10, name + ": Abspielen am Ende beginnt von vorn: " + ids.regler.value);
  u.klick("b-spiel"); u.bild(16);
  // Tastatur
  var ev = u.taste(" "); u.bild(16);
  fordere(ev.verhindert && ids["b-spiel"].textContent === "Pause", name + ": Leertaste startet");
  u.taste(" "); u.bild(16);
  fordere(ids["b-spiel"].textContent === "Abspielen", name + ": Leertaste stoppt");
  u.taste("Home"); u.bild(16);
  u.taste("ArrowRight"); u.bild(16);
  fordere(Number(ids.regler.value) === 1, name + ": Pfeil rechts");
  u.taste("ArrowRight", { shiftKey: true }); u.bild(16);
  fordere(Number(ids.regler.value) === 11, name + ": Umschalt + Pfeil rechts");
  u.taste("ArrowLeft"); u.bild(16);
  fordere(Number(ids.regler.value) === 10, name + ": Pfeil links");
  u.taste("End"); u.bild(16);
  fordere(Number(ids.regler.value) === dauer, name + ": Ende");
  u.taste("Home"); u.bild(16);
  fordere(Number(ids.regler.value) === 0, name + ": Pos1");
  var vorher = ids.tempo.value; u.taste("+"); u.bild(16);
  fordere(Number(ids.tempo.value) > Number(vorher) || vorher === "40", name + ": Plus erhöht das Tempo");
  u.taste("-"); u.taste("-"); u.taste("-"); u.taste("-"); u.taste("-"); u.bild(16);
  fordere(ids.tempo.value === "2", name + ": Minus senkt das Tempo bis 2 Ticks/s");
  var knopf = u.taste(" ", { target: { tagName: "BUTTON" } });
  fordere(!knopf.verhindert, name + ": Leertaste auf einem Knopf wird nicht abgefangen");
  var strg = u.taste(" ", { ctrlKey: true });
  fordere(!strg.verhindert, name + ": Strg + Leertaste wird nicht abgefangen");
  ids.hervor.value = "2"; ids.hervor.listeners.change.forEach(function (f) { f(); }); u.bild(16);
  fordere(/Rutsche 1: /.test(ids["sr-text"].textContent), name + ": Text für Screenreader");
  ids.legendenkasten.open = true; ids.legendenkasten.listeners.toggle.forEach(function (f) { f(); });
});

console.log("Prüfungen: " + pruefungen + ", Fehler: " + fehler.length);
fehler.forEach(function (f) { console.log("  " + f); });
process.exit(fehler.length ? 1 : 0);
