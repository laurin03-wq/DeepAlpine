# Baut die G4-Folien (Meilensteinplanung + Verwertungsplan) auf der DeepAlpine-Vorlage
import sys, copy, datetime as dt
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

TPL, OUT = sys.argv[1], sys.argv[2]
NOTES = {}
exec(open(sys.argv[3], encoding="utf-8").read())  # setzt NOTES[n] = "..."

C = dict(night="0F3324", green="1E6B45", gold="C8963E", sage="6E9C82", light="EEF3EF",
         mint="A9C8B5", text="1A201C", grey="5C6660", line="D5DED8", white="FFFFFF",
         goldlight="F6EEDF")
def rgb(h): return RGBColor.from_string(h)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation(TPL)
L = {l.name: l for l in prs.slide_layouts}

# ---------- Vorlagenfolien: 1 (Titel), 7 (Bild und Text), 8 (Abschluss) behalten ----------
sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
keep = {0: None, 6: None, 7: None}
for i, sid in enumerate(ids):
    if i in keep:
        keep[i] = sid
    else:
        prs.part.drop_rel(sid.get(qn("r:id")))
        sldIdLst.remove(sid)

def slide_of(sid):
    return prs.part.related_part(sid.get(qn("r:id"))).slide

s_title = slide_of(keep[0]); s_pic = slide_of(keep[6]); s_end = slide_of(keep[7])
from pptx.opc.packuri import PackURI
for k, sl in zip((901, 907, 908), (s_title, s_pic, s_end)):
    sl.part.partname = PackURI(f"/ppt/slides/slide{k}.xml")

# ---------- Helfer ----------
def ph(slide, idx):
    for p in slide.placeholders:
        if p.placeholder_format.idx == idx:
            return p
    raise KeyError(idx)

def set_ph(slide, idx, text):
    p = ph(slide, idx); tf = p.text_frame
    lines = text.split("\n")
    tf.text = lines[0]
    for ln in lines[1:]:
        tf.add_paragraph().text = ln
    return p

def tb(slide, x, y, w, h, paras, size=16, color=None, font=BODY, align=PP_ALIGN.LEFT,
       anchor=MSO_ANCHOR.TOP, name=None, space_after=0, line=None, margin=0):
    """paras: Liste von Absätzen; Absatz = str oder Liste von (text, opts)"""
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: s.name = name
    tf = s.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space_after: p.space_after = Pt(space_after)
        if line: p.line_spacing = line
        runs = [(para, {})] if isinstance(para, str) else para
        for text, o in runs:
            r = p.add_run(); r.text = text
            f = r.font; f.size = Pt(o.get("size", size)); f.name = o.get("font", font)
            f.bold = o.get("b", False); f.italic = o.get("i", False)
            f.color.rgb = rgb(o.get("color", color or C["text"]))
    return s

def box(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: s.name = name
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.text_frame.text = ""
    return s

def label_in(shape, text, size=12, color="FFFFFF", bold=True, align=PP_ALIGN.CENTER, font=BODY):
    tf = shape.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, part in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = part
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = rgb(color); r.font.name = font

def arrow(slide, x1, y1, x2, y2, color=C["sage"], w=1.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return c

def hline(slide, x1, y, x2, color=C["line"], w=1.0, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if dash:
        from pptx.enum.dml import MSO_LINE
        c.line.dash_style = MSO_LINE.DASH
    return c

def vline(slide, x, y1, y2, color=C["line"], w=0.75, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y1), Inches(x), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if dash:
        from pptx.enum.dml import MSO_LINE
        c.line.dash_style = MSO_LINE.DASH
    return c

def new(layout, rubrik, title):
    s = prs.slides.add_slide(L[layout])
    set_ph(s, 20, rubrik); set_ph(s, 0, title)
    return s

def card(slide, x, y, w, h, head, sub, lines, fill=C["light"], headcol=C["night"], size=15, name=None):
    box(slide, x, y, w, h, fill, name=name)
    paras = [[(head, {"font": HEAD, "size": 18, "color": headcol})]]
    if sub: paras.append([(sub, {"size": 12, "b": True, "color": C["green"]})])
    tb(slide, x + 0.25, y + 0.2, w - 0.5, 0.75, paras, space_after=2)
    top = y + (0.95 if sub else 0.72)
    tb(slide, x + 0.25, top, w - 0.5, h - (top - y) - 0.15, lines, size=size, space_after=6)

order = [keep[0], keep[6]]   # Reihenfolge der sldIds

# ===================== Folie 1: Titel =====================
set_ph(s_title, 20, "DeepAlpine · Verteidigung des Projektantrags")
t = set_ph(s_title, 0, "Habitatverlust durch Landnutzungswandel seit 1990")
for r in t.text_frame.paragraphs[0].runs: r.font.size = Pt(36)
set_ph(s_title, 1, "Teilprojekt 4 Landnutzung: Meilensteinplanung und Verwertungsplan\nGruppe 4 · Laurin, Hanyu und Ben")

# ===================== Folie 2: Überblick (Bild und Text) =====================
set_ph(s_pic, 20, "01 Meilensteinplanung · Überblick")
set_ph(s_pic, 0, "Wir messen den Verlust an Lebensraum seit 1990")
body = ph(s_pic, 13); tf = body.text_frame
items = [("Frage", "Wie viel naturnahe Fläche haben Pisten, Siedlungen und Straßen verdrängt, und wo wachsen Almen zu?"),
         ("Daten", "Landsat 1990, 2000, 2010 und Sentinel-2 2020, 2025, alle kostenlos"),
         ("Methode", "U-Net mit fünf Landnutzungsklassen, Vergleich der Stichjahre"),
         ("Ergebnis", "Score-Karte 0 bis 4 je 100-m-Zelle für die gemeinsame Vulnerabilitätskarte")]
for i, (k, v) in enumerate(items):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r = p.add_run(); r.text = k + ": "; r.font.bold = True; r.font.color.rgb = rgb(C["green"])
    r = p.add_run(); r.text = v
    p.space_before = Pt(14)

# ===================== Folie 3: Gantt =====================
s = new("Nur Titel", "01 Meilensteinplanung · Zeitplan AP 4",
        "Sechs Phasen und fünf Meilensteine führen bis Januar zur Score-Karte")
d0 = dt.date(2026, 11, 1); X0, SC = 3.35, 0.085   # Zoll pro Tag
def X(d): return X0 + (d - d0).days * SC
D = lambda s_: dt.date(int("20" + s_[6:8]) if len(s_) == 8 else int(s_[6:10]), int(s_[3:5]), int(s_[0:2]))
top, rowh = 2.45, 0.56
phases = [("1  Konzept, Antrag", "01.11.26", "22.11.26", None),
          ("2  Daten", "23.11.26", "06.12.26", ("M4.1", "Datensatz bereit", "06.12.")),
          ("3  U-Net", "07.12.26", "03.01.27", ("M4.2", "U-Net validiert", "03.01.")),
          ("4  Veränderung", "04.01.27", "10.01.27", ("M4.3", "Veränderung berechnet", "10.01.")),
          ("5  Score", "11.01.27", "13.01.27", ("M4.4", "Score-Karte geliefert", "13.01.")),
          ("6  Poster", "14.01.27", "20.01.27", ("M4.5", "Poster fertig", "19.01."))]
bottom = top + rowh * len(phases)
# Ferien
fx1, fx2 = X(dt.date(2026, 12, 24)), X(dt.date(2027, 1, 7))
f = box(s, fx1, top - 0.05, fx2 - fx1, bottom - top + 0.1, "F3EFE6", shape=MSO_SHAPE.RECTANGLE, name="Ferien")
tb(s, fx1, bottom + 0.08, fx2 - fx1, 0.25, ["Ferien"], size=11, color=C["grey"], align=PP_ALIGN.CENTER)
# Monate
months = [("November 2026", dt.date(2026, 11, 1), dt.date(2026, 12, 1)),
          ("Dezember 2026", dt.date(2026, 12, 1), dt.date(2027, 1, 1)),
          ("Januar 2027", dt.date(2027, 1, 1), dt.date(2027, 2, 1))]
for name_, a, b in months:
    tb(s, X(a), 1.95, X(b) - X(a), 0.32, [[(name_, {"b": True, "color": C["night"]})]], size=13, align=PP_ALIGN.CENTER)
    vline(s, X(a), 1.95, bottom + 0.05)
vline(s, X(dt.date(2027, 2, 1)), 1.95, bottom + 0.05)
hline(s, 0.6, 2.33, X(dt.date(2027, 2, 1)), color=C["sage"], w=1)
tb(s, 0.6, 1.95, 2.6, 0.32, [[("Phase", {"b": True, "color": C["night"]})]], size=13)
for i, (nm, a, b, ms) in enumerate(phases):
    y = top + i * rowh
    da, db = D(a), D(b)
    tb(s, 0.6, y + 0.02, 2.65, 0.46, [[(nm, {"b": True, "color": C["night"], "size": 14})],
                                      [(f"{a[:6]} bis {b[:6]}", {"size": 11, "color": C["grey"]})]], line=0.95)
    bar = box(s, X(da), y + 0.13, X(db + dt.timedelta(days=1)) - X(da), 0.24, C["green"], radius=0.5, name=f"Phase {i+1}")
    if i < len(phases) - 1:
        hline(s, 0.6, y + rowh, X(dt.date(2027, 2, 1)), color="E6ECE8", w=0.5)
    if ms:
        code, txt, dd = ms
        mdate = D(dd + ("26" if dd.endswith(".12.") else "27"))
        mx = X(mdate + dt.timedelta(days=1))
        dm = box(s, mx - 0.13, y + 0.12, 0.26, 0.26, C["gold"], shape=MSO_SHAPE.DIAMOND, name=code)
        tb(s, mx + 0.2, y + 0.06, 3.3, 0.38, [[(code + " ", {"b": True, "color": C["gold"]}),
                                             (f"{txt} ({dd})", {"color": C["text"]})]], size=13, anchor=MSO_ANCHOR.MIDDLE)
# Termine Gesamtprojekt
ty = bottom + 0.48
tb(s, 0.6, ty - 0.02, 2.6, 0.4, [[("Termine Gesamtprojekt", {"b": True, "color": C["grey"]})]], size=12)
hline(s, X0, ty + 0.12, X(dt.date(2027, 2, 1)), color=C["line"], w=1)
terms = [("T1 Abgabe 22.11.", dt.date(2026, 11, 22), "r"), ("T2 Verteidigung 25.11.", dt.date(2026, 11, 25), "l"),
         ("T3 Poster 19.01.", dt.date(2027, 1, 19), "r"), ("T4 Ende 31.01.", dt.date(2027, 1, 31), "r")]
for t, d, side in terms:
    cx = X(d + dt.timedelta(days=1)) if d != dt.date(2027, 1, 31) else X(dt.date(2027, 2, 1))
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.09), Inches(ty + 0.03), Inches(0.18), Inches(0.18))
    o.fill.solid(); o.fill.fore_color.rgb = rgb(C["white"]); o.line.color.rgb = rgb(C["night"]); o.line.width = Pt(1.5)
    o.shadow.inherit = False
    if side == "r":
        tb(s, cx - 2.2, ty + 0.27, 2.1, 0.3, [t], size=11, color=C["grey"], align=PP_ALIGN.RIGHT)
    else:
        tb(s, cx + 0.05, ty + 0.27, 2.2, 0.3, [t], size=11, color=C["grey"])
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 4: Daten + U-Net =====================
s = new("Nur Titel", "01 Meilensteinplanung · Phasen 2 und 3",
        "Ein U-Net, trainiert auf heutigen Bildern, kartiert auch 1990 bis 2010")
# Zeitstrahl der Stichjahre
years = [("1990", "Landsat"), ("2000", "Landsat"), ("2010", "Landsat"), ("2020", "Sentinel-2 + Landsat 8/9"), ("2025", "Sentinel-2 + Landsat 8/9")]
yx0, yx1, yy = 1.2, 12.1, 2.35
hline(s, yx0, yy + 0.2, yx1, color=C["sage"], w=2)
for i, (yr, sens) in enumerate(years):
    cx = yx0 + i * (yx1 - yx0) / 4
    hist = i < 3
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.2), Inches(yy), Inches(0.4), Inches(0.4))
    o.fill.solid(); o.fill.fore_color.rgb = rgb(C["white"] if hist else C["green"])
    o.line.color.rgb = rgb(C["green"]); o.line.width = Pt(2); o.shadow.inherit = False; o.name = f"Stichjahr {yr}"
    tb(s, cx - 1.2, yy + 0.48, 2.4, 0.62, [[(yr, {"b": True, "size": 18, "font": HEAD, "color": C["night"]})],
                                          [(sens, {"size": 12, "color": C["grey"]})]], align=PP_ALIGN.CENTER, line=0.95)
tb(s, 1.2, 3.55, 5.0, 0.3, [[("Archiv: Modell wird übertragen", {"i": True, "color": C["grey"]})]], size=12)
tb(s, 7.1, 3.55, 5.0, 0.3, [[("Heute: Trainingsdaten vorhanden", {"i": True, "color": C["green"]})]], size=12, align=PP_ALIGN.RIGHT)
cy, ch = 4.05, 2.45
card(s, 0.6, cy, 3.85, ch, "Phase 2: Daten", "23.11. bis 06.12. · M4.1 Datensatz bereit",
     ["OSM, INVEKOS, Realnutzungskarte Südtirol oder CORINE 2018, Copernicus DEM",
      "Labels für fünf Klassen, räumlich getrennt in Training und Validierung"], size=14)
card(s, 4.74, cy, 3.85, ch, "Phase 3: U-Net", "07.12. bis 03.01. · M4.2 U-Net validiert",
     ["Zwei Modelle in PyTorch: Sentinel-2 und Landsat, GPU-Rechner der Uni",
      "Je Stichjahr ca. 300 Kontrollpunkte auf Orthofotos, F1 und IoU je Klasse"], size=14)
card(s, 8.88, cy, 3.85, ch, "Prüfung bis 03.01. (M4.2)", "Gegenmaßnahme aus dem Antrag (Tab. 4)",
     ["Frühe Stichjahre an historischen Orthofotos prüfen",
      "Bei zu großen Fehlern Klassen zusammenfassen oder weniger Stichjahre auswerten"], fill=C["goldlight"], headcol="7A5418", size=14)
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 5: Veränderung + Score + Poster =====================
s = new("Nur Titel", "01 Meilensteinplanung · Phasen 4 bis 6",
        "Jede 100-m-Zelle erhält aus den Veränderungen einen Score von 0 bis 4")
card(s, 0.6, 1.95, 5.2, 3.55, "Phase 4: Veränderung", "04.01. bis 10.01. · M4.3 Veränderung berechnet",
     [[("Übergangsmatrizen ", {"b": True}), ("zwischen allen Stichjahren", {})],
      [("Ausbau: ", {"b": True}), ("Grünland oder naturnahe Fläche wird Piste, Siedlung oder Verkehr", {})],
      [("Nutzungsaufgabe: ", {"b": True}), ("Wiesen und Almen verbuschen", {})],
      [("Regel: ", {"b": True}), ("einmal bebaut oder planiert bleibt bebaut oder planiert", {})]], size=15)
# Score-Skala
sx, sy = 6.2, 1.95
tb(s, sx, sy, 6.5, 0.7, [[("Phase 5: Score", {"font": HEAD, "size": 18, "color": C["night"]})],
                          [("11.01. bis 13.01. · M4.4 Score-Karte geliefert", {"size": 12, "b": True, "color": C["green"]})]], space_after=2)
scores = [("4", "Siedlung, Verkehr, Planierflächen", C["night"], "FFFFFF"),
          ("3", "Pisten ohne Planierung", C["green"], "FFFFFF"),
          ("2", "seit 1990 aufgegebenes Grünland", C["sage"], "FFFFFF"),
          ("1", "100-m-Puffer um Pisten, Lifte, Gebäude", C["mint"], C["night"]),
          ("0", "ungestört", C["light"], C["night"])]
for i, (n, t, fc, tc) in enumerate(scores):
    y = sy + 0.8 + i * 0.5
    b = box(s, sx, y, 0.55, 0.42, fc, radius=0.15, name=f"Score {n}")
    if fc == C["light"]: b.line.color.rgb = rgb(C["line"]); b.line.width = Pt(0.75)
    label_in(b, n, size=16, color=tc)
    tb(s, sx + 0.75, y, 5.7, 0.42, [t], size=15, anchor=MSO_ANCHOR.MIDDLE)
tb(s, sx, sy + 3.35, 6.5, 0.3, [[("+1 ab 2.200 m (höchstens 4); Fels, Gletscher, Wasser ohne Wertung", {"color": C["grey"]})]], size=13)
# Poster-Leiste
pb = box(s, 0.6, 5.75, 12.13, 0.75, C["light"], name="Phase 6")
tb(s, 0.85, 5.75, 11.7, 0.75, [[("Phase 6: Poster ", {"b": True, "color": C["night"]}),
                                ("14.01. bis 20.01. · M4.5 Poster fertig (19.01.)  ", {"b": True, "color": C["green"], "size": 13}),
                                ("Score-Karte geht an die Koordination (AP 6.1)", {"color": C["text"]})]],
   size=15, anchor=MSO_ANCHOR.MIDDLE)
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 6: Personal und Kosten =====================
s = new("Nur Titel", "01 Meilensteinplanung · Personal und Kosten",
        "Eine Hilfskraft genügt: TP 4 beantragt 2.838,65 € Personalmittel")
box(s, 0.6, 1.95, 4.1, 2.6, C["night"], name="Kennzahl")
tb(s, 0.85, 2.15, 3.6, 1.0, [[("2.838,65 €", {"font": HEAD, "size": 44, "color": C["white"]})]])
tb(s, 0.85, 3.2, 3.6, 1.2, [[("beantragte Personalmittel AP 4, einschließlich 20 % Projektpauschale", {"color": "D8E4DC"})]], size=15)
card(s, 5.0, 1.95, 3.7, 2.6, "Prof. Dr. Lorenz Parzeller", "Leitung TP 4 · Kosten trägt die Universität",
     ["U-Net-Modelle, Veränderungsanalyse und Score"], size=15)
card(s, 9.0, 1.95, 3.73, 2.6, "Jonas Wiesner", "Hilfskraft ohne Abschluss · 10 h/Woche",
     ["Satellitenbilder, Trainingsdaten, Orthofoto-Stichproben, Karten"], size=15)
# Rechenweg
steps = [("608 € × 3 Monate (Nov. bis Jan.)", "1.824,00 €"), ("+ 29,69 % Arbeitgeberanteil", "2.365,55 €"), ("+ 20 % Projektpauschale", "2.838,65 €")]
tb(s, 0.6, 4.85, 12.1, 0.3, [[("Rechenweg wie im Antrag (Tab. 1): 608 €/Monat nach F207 für 10 h/Woche ohne Abschluss, 3 Monate", {"b": True, "color": C["grey"]})]], size=13)
for i, (a, b) in enumerate(steps):
    x = 0.6 + i * 4.15
    bx = box(s, x, 5.25, 3.75, 1.15, C["white"], line=C["line"], name=f"Schritt {i+1}")
    tb(s, x + 0.2, 5.33, 3.4, 0.4, [a], size=14, color=C["grey"])
    tb(s, x + 0.2, 5.7, 3.4, 0.55, [[(b, {"b": True, "size": 20, "color": C["night"] if i < 2 else C["green"]})]])
    if i < 2: arrow(s, x + 3.8, 5.82, x + 4.1, 5.82)
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 7: VP 4.1 =====================
s = new("Nur Titel", "02 Verwertungsplan · 4.1 Wirtschaftliche Erfolgsaussichten",
        "Die Karten sparen Behörden Geld, verkauft wird nichts")
box(s, 0.6, 1.95, 5.5, 3.65, C["light"], name="Kostenvergleich")
tb(s, 0.85, 2.1, 5.0, 0.4, [[("Datenkosten je Aufnahmezeitpunkt, 1.000 km²", {"b": True, "color": C["night"]})]], size=14)
tb(s, 0.85, 2.6, 5.0, 0.75, [[("ca. 12.500 US$", {"font": HEAD, "size": 36, "color": "7A5418"})]])
tb(s, 0.85, 3.35, 5.0, 0.4, ["Pléiades-Archivbilder, 50 cm (12,50 US$/km²)"], size=14, color=C["grey"])
hline(s, 0.85, 3.9, 5.85, color=C["line"])
tb(s, 0.85, 4.0, 5.0, 0.75, [[("0 €", {"font": HEAD, "size": 36, "color": C["green"]})]])
tb(s, 0.85, 4.75, 5.0, 0.7, ["Landsat und Sentinel-2: jedes Jahr wiederholbar, Archiv zurück bis 1990"], size=14, color=C["grey"])
card(s, 6.45, 1.95, 6.28, 3.65, "Nutzen der Landnutzungskarten", "Naturschutz, Naturpark Ötztal, Gemeinden, Almverwaltung, Skigebiete",
     ["Ausgleichsflächen, Schutzgebiete und Almförderung dort einsetzen, wo Lebensraum verloren geht",
      "Gutachten für geplante Skigebietserweiterungen auf vorhandene Karten stützen"], size=15, fill=C["white"])
s.shapes[-3].line.color.rgb = rgb(C["line"]); s.shapes[-3].line.width = Pt(1)
tb(s, 0.6, 5.85, 12.1, 0.45, [[("Frei zugänglich: ", {"b": True, "color": C["night"]}),
                               ("Code (MIT-Lizenz) und Karten (GeoTIFF, GeoPackage) · keine Patente · Ausgründung möglich", {})]], size=15)
tb(s, 0.6, 6.35, 8, 0.25, ["Preis: LAND INFO, Preisliste Satellitendaten 2025"], size=10, color=C["grey"])
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 8: VP 4.2 =====================
s = new("Nur Titel", "02 Verwertungsplan · 4.2 Wissenschaftliche Erfolgsaussichten",
        "Neu ist ein gemeinsamer Vulnerabilitätsindex aus fünf Themen")
themes = ["Gletscher", "Schnee", "Vegetation", "Landnutzung", "Naturgefahren"]
for i, t in enumerate(themes):
    y = 1.98 + i * 0.5
    hl = t == "Landnutzung"
    b = box(s, 0.6, y, 2.6, 0.4, C["green"] if hl else C["light"], radius=0.3, name=f"TP {i+1}")
    if not hl: b.line.color.rgb = rgb(C["line"]); b.line.width = Pt(0.75)
    label_in(b, f"TP {i+1}  {t}", size=13, color="FFFFFF" if hl else C["night"], bold=hl)
    arrow(s, 3.25, y + 0.2, 4.0, 3.2, color=C["mint"], w=1.25)
ib = box(s, 4.05, 2.6, 2.2, 1.2, C["night"], name="Index")
label_in(ib, "Index\n0 bis 4", size=18, font=HEAD)
cols = [("Methode", ["U-Net, CNN und LSTM, wo sinnvoll gegen Random Forest geprüft",
                     "TP 4 testet: Modell aus Landsat 8/9 auf Landsat 5 ab 1990 übertragen"]),
        ("Nachwuchs", ["Abschluss- und Doktorarbeiten an den drei Lehrstühlen",
                       "Code-Notebooks als Lehrmaterial"]),
        ("Transparenz", ["Python-Skripte und Abbildungen frei auf GitHub (dlalpineshare)",
                         "Methode nachvollziehbar und in anderen Regionen nachnutzbar"])]
for i, (h, ls) in enumerate(cols):
    y = 1.95 + i * 1.5
    tb(s, 6.75, y, 1.8, 0.4, [[(h, {"font": HEAD, "size": 18, "color": C["night"]})]])
    tb(s, 8.55, y + 0.03, 4.2, 1.3, ls, size=15, space_after=4)
    if i < 2: hline(s, 6.75, y + 1.38, 12.73)
tb(s, 0.6, 4.75, 5.6, 1.2, [[("Grenze offen benannt: ", {"b": True, "color": "7A5418"}),
                              ("Lebensraumverlust bildet Artenverlust nur näherungsweise ab, der Score wird als Ersatzmaß gekennzeichnet.", {})]], size=14)
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 9: VP 4.3 =====================
s = new("Nur Titel", "02 Verwertungsplan · 4.3 Anschlussfähigkeit",
        "Die Modelle laufen jährlich weiter und passen auf andere Alpentäler")
cols = [("Monitoring", "wissenschaftlich",
         ["Jeder neue Sentinel-2-Jahrgang zeigt neue Pisten, Planierungen und zuwachsende Almen",
          "Übertragbar auf Stubaital, Zillertal, Berchtesgadener Alpen"]),
        ("Folgeanträge", "Förderung",
         ["Interreg Alpenraum 2021 bis 2027, Priorität 1 „Klimaresilienter und grüner Alpenraum“",
          "EU-Mission „Anpassung an den Klimawandel“ in Horizon Europe"]),
        ("Folgeaufträge", "öffentliche Hand",
         ["Tirol, Südtirol und Gemeinden übernehmen die Karten in ihr GIS",
          "Jährliche Erfassung neuer Planierflächen und aufgegebener Almen"])]
for i, (h, sub, ls) in enumerate(cols):
    x = 0.6 + i * 4.13
    card(s, x, 1.95, 3.85, 3.7, h, sub, ls, size=16)
    n = box(s, x + 3.15, 2.1, 0.5, 0.5, C["green"], shape=MSO_SHAPE.OVAL, name=f"Nummer {i+1}")
    label_in(n, str(i + 1), size=14)
tb(s, 0.6, 5.9, 12, 0.3, ["Daten frei und laufend neu: Sentinel-2 alle fünf Tage, Landsat-Archiv bis in die 1980er"], size=12, color=C["grey"])
order.append(prs.slides._sldIdLst[-1])

# ===================== Folie 10: Abschluss =====================
set_ph(s_end, 0, "TP 4 liefert bis 13.01.2027 die Score-Karte des Habitatverlusts")
set_ph(s_end, 1, "Fragen und Diskussion")
set_ph(s_end, 21, "Gruppe 4 Landnutzung · Laurin, Hanyu und Ben")
order.append(keep[7])

# Reihenfolge setzen
for sid in list(sldIdLst): sldIdLst.remove(sid)
for sid in order: sldIdLst.append(sid)

# Teilenamen in Folienreihenfolge
sl_parts = [sl.part for sl in prs.slides]
for i, p in enumerate(sl_parts, 1): p.partname = PackURI(f"/ppt/slides/tmp{i}.xml")
for i, p in enumerate(sl_parts, 1): p.partname = PackURI(f"/ppt/slides/slide{i}.xml")
# Sprechernotizen
for i, sl in enumerate(prs.slides, start=1):
    if i in NOTES:
        sl.notes_slide.notes_text_frame.text = NOTES[i]
prs.save(OUT)
print("ok", len(prs.slides))
