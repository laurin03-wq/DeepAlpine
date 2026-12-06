# Folien 8-10 (Verwertungsplan) auf Kapitel 4 des Antrags (Gesamtprojekt) umstellen
import sys, copy
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
SRC, OUT = sys.argv[1], sys.argv[2]
C = dict(night="0F3324", green="1E6B45", text="1A201C", grey="5C6660", line="D5DED8", light="EEF3EF", gold="7A5418")
rgb = RGBColor.from_string
p = Presentation(SRC)

def shp(slide, sid):
    for s in slide.shapes:
        if s.shape_id == sid: return s
    raise KeyError(sid)

def set_paras(shape, items, size=None):
    """items: list of paragraphs; paragraph = str or list of (text, bold). Formatting from first run/paragraph."""
    tf = shape.text_frame
    tmpls = [copy.deepcopy(pp._p) for pp in tf.paragraphs]
    for extra in list(tf._txBody.iterchildren())[:]:
        if extra.tag.endswith('}p'): tf._txBody.remove(extra)
    for i, para in enumerate(items):
        np_ = copy.deepcopy(tmpls[min(i, len(tmpls) - 1)])
        runs = [r for r in np_.iterchildren() if r.tag.endswith('}r')]
        for r in runs[1:]: np_.remove(r)
        r0 = runs[0]
        segs = [(para, False)] if isinstance(para, str) else para
        last = r0
        for k, (t, b) in enumerate(segs):
            r = r0 if k == 0 else copy.deepcopy(r0)
            if k: last.addnext(r)
            r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}t').text = t
            rPr = r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')
            rPr.set('b', '1' if b else '0')
            if size: rPr.set('sz', str(int(size * 100)))
            last = r
        tf._txBody.append(np_)

def tb(slide, x, y, w, h, paras, size, color=C["text"], font="Calibri", space_after=0):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(paras):
        pp = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if space_after: pp.space_after = Pt(space_after)
        for t, o in ([(para, {})] if isinstance(para, str) else para):
            r = pp.add_run(); r.text = t; f = r.font
            f.size = Pt(o.get("size", size)); f.name = o.get("font", font); f.bold = o.get("b", False)
            f.color.rgb = rgb(o.get("color", color))
    return s

def note(slide, text):
    tf = slide.notes_slide.notes_text_frame
    paras = tf.paragraphs
    # erster Absatz = Sprecher/Dauer, Rest = Sprechtext
    body = [pp for pp in paras[1:] if pp.text.strip()]
    first_body = body[-1]
    first_body.runs[0].text = text
    for r in first_body.runs[1:]: r.text = ""
    for pp in body[:-1]:
        for r in pp.runs: r.text = ""
    return tf

def set_duration(slide, new):
    pp = slide.notes_slide.notes_text_frame.paragraphs[0]
    for r in pp.runs:
        if "min" in r.text:
            import re; r.text = re.sub(r"ca\. [0-9:]+ min", f"ca. {new} min", r.text)

# ---------------- Folie 8: 4.1 ----------------
s = p.slides[7]
shp(s, 3).text_frame.paragraphs[0].runs[0].text = "Anwender sparen Kosten, verkauft wird nichts"
for r in shp(s, 3).text_frame.paragraphs[0].runs[1:]: r.text = ""
set_paras(shp(s, 12), [[("Nutzen der Produkte für die Anwender", False)], [("alle fünf Teilprojekte und der gemeinsame Index (Tab. 3)", True)]])
set_paras(shp(s, 13), [
    [("Index: ", True), ("Land und Gemeinden bündeln Schutz, wo die Vulnerabilität am höchsten ist", False)],
    [("Gletscher: ", True), ("Energieversorger schätzen den Abfluss für die Wasserkraft ab", False)],
    [("Schnee: ", True), ("Liftbetreiber planen Lifte und Beschneiung", False)],
    [("Vegetation: ", True), ("Forstdienst pflegt anfällige Schutzwälder gezielt", False)],
    [("Landnutzung: ", True), ("Naturschutz plant Ausgleichsflächen und Almförderung gezielt", False)],
    [("Naturgefahren: ", True), ("Wildbach- und Lawinenverbauung setzt Mittel gezielter ein", False)],
], size=13.5)
for pp in shp(s, 13).text_frame.paragraphs: pp.space_after = Pt(5)
shp(s, 13).top = Inches(2.95); shp(s, 13).height = Inches(2.6)
set_paras(shp(s, 14), [[("Frei zugänglich: ", True), ("Karten, Daten und Code (MIT-Lizenz) · Büros und Versicherungen können darauf aufbauen · keine Patente · Ausgründung möglich", False)]], size=14)

note(s, "Den Verwertungsplan, also Kapitel 4, hat unsere Gruppe für das ganze Projekt geschrieben. Er gilt für alle fünf Teilprojekte. "
 "Ich fange mit dem wirtschaftlichen Teil an. Die antragstellenden Lehrstühle gehören zu einer Universität und verfolgen keine Gewinnabsicht, verkauft wird nichts. "
 "Den wirtschaftlichen Nutzen haben die Anwender in der Region, die damit Kosten sparen und Schäden vermeiden können. "
 "Rechts steht, wer welches Produkt nutzt: Mit der gemeinsamen Vulnerabilitätskarte können Tirol, Südtirol und die Gemeinden Investitionen und Schutzmaßnahmen dort bündeln, wo die Vulnerabilität am höchsten ist. "
 "Die Gletscherkarten helfen Energieversorgern bei der Wasserkraft, die Schneekarten Liftbetreibern, die Vegetationskarten dem Forstdienst, "
 "die Landnutzungskarten Naturschutz und Almverwaltung und die Karten zu Hangrutschungen der Wildbach- und Lawinenverbauung. "
 "Dazu kommt eine Kostenersparnis bei den Daten: Archivbilder des Satelliten Pléiades kosten 12,50 US-Dollar pro Quadratkilometer, für 1.000 Quadratkilometer also rund 12.500 US-Dollar je Zeitpunkt. "
 "Die geplanten Modelle nutzen kostenlose Sentinel- und Landsat-Daten und lassen sich jedes Jahr ohne neue Datenkosten wiederholen. "
 "Karten, Daten und Code werden frei veröffentlicht, darauf können Planungsbüros oder Versicherungen aufbauen. Patente sind nicht geplant, eine Ausgründung für ein jährliches Monitoring wäre bei Nachfrage möglich.")
set_duration(s, "1:45")

# ---------------- Folie 9: 4.2 ----------------
s = p.slides[8]
ref = shp(s, 4)  # TP 1 als Muster
for sid in (24,):
    b = shp(s, sid)
    b.fill.solid(); b.fill.fore_color.rgb = ref.fill.fore_color.rgb
    b.line.color.rgb = ref.line.color.rgb; b.line.width = ref.line.width
    b.name = "TP 4"
    for pp in b.text_frame.paragraphs:
        for r in pp.runs:
            r.font.bold = False; r.font.color.rgb = rgb(C["night"])
set_paras(shp(s, 16), ["U-Net, CNN und LSTM, wo sinnvoll mit Random Forest verglichen", "Modellvergleich im Hochgebirge: Wolken, Schnee, Schatten"])
set_paras(shp(s, 19), ["Mitarbeitende, Promovierende und Hilfskräfte sammeln Erfahrung", "Abschluss- und Doktorarbeiten, Notebooks als Lehrmaterial"])
set_paras(shp(s, 21), ["Risiken"])
set_paras(shp(s, 22), ["Gegenmaßnahmen eingeplant (Tab. 4)", "z. B. Sentinel-1 gegen Wolken, gemeinsames Raster für alle Karten"])
tb(s, 0.6, 4.75, 5.6, 1.3, [[("Ein Bewertungsschema für alle: ", {"b": True, "color": C["green"]}),
    ("Skala 0 bis 4 nach Exposition, Empfindlichkeit und Anpassungsfähigkeit; neue Erkenntnisse in allen fünf Themen", {})]], size=14)
note(s, "Wissenschaftlich sind die Erfolgsaussichten gut, weil das Projekt mit U-Net, CNN und LSTM etablierte Verfahren auf frei verfügbaren Daten nutzt und sie, wo es sinnvoll ist, mit einem Random Forest vergleicht. "
 "Neu ist, dass Gletscher, Schnee, Vegetation, Landnutzung und Naturgefahren in einem gemeinsamen Vulnerabilitätsindex für die ganze Gebirgsregion zusammengeführt werden. "
 "Dafür wird ein einheitliches Bewertungsschema von 0 bis 4 entwickelt, das sich an Exposition, Empfindlichkeit und Anpassungsfähigkeit orientiert. "
 "Außerdem wird verglichen, wie genau die Modelle im Hochgebirge arbeiten, wo Wolken, Schnee und Schatten die Auswertung erschweren. "
 "Wissenschaftliche Mitarbeitende, Promovierende und Hilfskräfte sammeln Erfahrung mit Deep Learning, Fernerkundung und Projektmanagement. "
 "Die Ergebnisse fließen in Abschluss- und Doktorarbeiten an den drei Lehrstühlen ein, Code-Notebooks und Datensätze werden in der Lehre genutzt. "
 "Für die wichtigsten technischen Risiken sind Gegenmaßnahmen eingeplant, zum Beispiel Radardaten von Sentinel-1 gegen Wolken und ein gemeinsames Raster, damit die Karten vergleichbar sind.")
set_duration(s, "1:15")

# ---------------- Folie 10: 4.3 ----------------
s = p.slides[9]
set_paras(shp(s, 6), ["Modelle jährlich neu anwenden: aus Bestandsaufnahme wird Monitoring", "Index mit Klimaszenarien fortschreiben", "Übertragbar auf Stubaital, Zillertal, Berchtesgadener Alpen"], size=15)
set_paras(shp(s, 10), ["Interreg Alpenraum 2021 bis 2027, Priorität 1 „Klimaresilienter und grüner Alpenraum“", "EU-Mission „Anpassung an den Klimawandel“ in Horizon Europe", "Forschungsdatenplattform der Fördermaßnahme für überregionale Vergleiche"], size=15)
set_paras(shp(s, 14), ["Tirol, Südtirol und Gemeinden übernehmen die Karten in ihr GIS", "Partner aus der Region von Beginn an eingebunden (Kap. 5)", "z. B. jährliche Aktualisierung der Vulnerabilitätskarten, Gutachten für Gemeinden"], size=15)
note(s, "Auf den Ergebnissen kann man direkt aufbauen, weil alle Eingangsdaten frei sind und laufend neu aufgenommen werden: Sentinel-2 erfasst das Gebiet alle fünf Tage, das Landsat-Archiv reicht bis in die 1980er-Jahre. "
 "Die Modelle lassen sich jedes Jahr auf neue Bilder anwenden, so wird aus der Bestandsaufnahme ein Monitoring der Vulnerabilität. Als nächster Schritt kann der Index mit Klimaszenarien fortgeschrieben werden. "
 "Die Methodik wird so dokumentiert, dass sie sich auf andere Alpentäler wie das Stubaital oder das Zillertal übertragen lässt. "
 "Für größere Folgeanträge kommt vor allem das Interreg-Alpenraumprogramm mit der Priorität klimaresilienter und grüner Alpenraum in Frage, außerdem die EU-Mission Anpassung an den Klimawandel. "
 "Über die Forschungsdatenplattform der Fördermaßnahme können auch andere Verbünde die Ergebnisse nutzen. "
 "Wirtschaftlich ist das Ziel, dass Tirol, Südtirol und die Gemeinden die Karten nach Projektende in ihre Geoinformationssysteme übernehmen, deshalb werden die Partner aus der Region von Beginn an eingebunden. "
 "Für die Lehrstühle sind Folgeaufträge möglich, etwa die jährliche Aktualisierung der Vulnerabilitätskarten für das Land Tirol oder Gutachten für Gemeinden.")
set_duration(s, "1:30")
p.save(OUT)
print("ok")
