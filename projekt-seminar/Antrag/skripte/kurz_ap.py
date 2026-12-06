"""Kürzt die formal angepasste Fassung (v3.docx) auf <= 40 Seiten und behebt offene Punkte.
Aufruf: python3 kurz.py IN.docx OUT.docx [toc.json]"""
import docx, re, copy, sys, json
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC, OUT = sys.argv[1], sys.argv[2]
TOC = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
KEEP_SKIZZE = False
d = docx.Document(SRC)
body = d.element.body

def T(el): return ''.join(x.text or '' for x in el.iter(qn('w:t')))
def E(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items(): e.set(qn(k), str(v))
    return e
def de(x):  # Zahl deutsch
    return f"{x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') + ' €'

def heading(text, style=None):
    for p in d.paragraphs:
        if p.style.name.startswith('Heading') and p.text.strip() == text and (style is None or p.style.name == style):
            return p._p
    raise KeyError(text)
def para_starting(s):
    for p in d.paragraphs:
        if p.text.strip().startswith(s): return p._p
    raise KeyError(s)
def between(a, b):
    out = []; el = a.getnext()
    while el is not None and el is not b:
        out.append(el); el = el.getnext()
    assert el is b, 'end anchor not found'
    return out
def rm(els):
    for el in els: el.getparent().remove(el)

def _runs(p, parts, size=None):
    if isinstance(parts, str): parts = [(parts, False)]
    for txt, b in parts:
        r = p.add_run(txt); r.bold = b or None
        r.font.name = 'Arial'; r.font.size = Pt(size or 12)
def P(parts, style=None, align='both', keep_next=False, space_after=None, size=None):
    p = d.add_paragraph(); body.remove(p._p)
    if style: p.style = d.styles[style]
    _runs(p, parts, size)
    if align == 'both': p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == 'center': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if keep_next: p.paragraph_format.keep_with_next = True
    if space_after is not None: p.paragraph_format.space_after = Pt(space_after)
    return p._p
def H(text, lvl):
    p = d.add_paragraph(); body.remove(p._p); p.style = d.styles[f'Heading {lvl}']; p.add_run(text); return p._p
def B(parts):  # Aufzählung
    return P(parts, style='List Bullet', space_after=3)
def CAP(label, text):
    return P([(label + ': ', True), (text, False)], keep_next=True, space_after=3)

def TB(rows, widths, header=True, bold_first_col=False, align_right_cols=(), sum_row=False):
    nc = len(widths)
    t = d.add_table(rows=len(rows), cols=nc); body.remove(t._tbl)
    t.style = d.styles['Table Grid']; t.autofit = False
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths): gc.set(qn('w:w'), str(int(w * 567)))
    for i, row in enumerate(rows):
        tr = t.rows[i]
        if i == 0 and header:
            trPr = tr._tr.get_or_add_trPr(); trPr.append(E('w:tblHeader'))
        trPr = tr._tr.get_or_add_trPr(); trPr.append(E('w:cantSplit'))
        for j, val in enumerate(row):
            c = tr.cells[j]; c.width = Cm(widths[j])
            parts_list = val if isinstance(val, list) else [val]
            first = True
            for item in parts_list:
                pp = c.paragraphs[0] if first else c.add_paragraph(); first = False
                bold = (i == 0 and header) or (bold_first_col and j == 0) or (sum_row and i == len(rows) - 1)
                if isinstance(item, tuple): _runs(pp, [item])
                else: _runs(pp, [(str(item), bold)])
                pf = pp.paragraph_format; pf.space_after = Pt(0); pf.space_before = Pt(0); pf.line_spacing = 1.0
                if j in align_right_cols and not (i == 0 and header): pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                else: pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
            if i == 0 and header:
                tcPr = c._tc.get_or_add_tcPr(); tcPr.append(E('w:shd', **{'w:val': 'clear', 'w:color': 'auto', 'w:fill': 'D9D9D9'}))
    return t._tbl
def put_after(anchor, els):
    for el in els:
        anchor.addnext(el); anchor = el
    return anchor

# ======================================================== Deckblatt
for p in d.paragraphs:
    if p.text.startswith('Hauptverantwortlicher:'):
        p.runs[0].text = 'Verbundkoordinator: '
        p.runs[1].text = 'Dr. Werner Hintereis (Neuschwanstein Universität Füssen)'
        for r in p.runs[2:]: r._r.getparent().remove(r._r)
        hv = p
    if p.text.startswith('Auftraggeber:'): ag = p
lz = copy.deepcopy(ag._p); ag._p.addnext(lz)
from docx.text.paragraph import Paragraph
lzp = Paragraph(lz, ag._parent)
lzp.runs[0].text = 'Laufzeit: '; lzp.runs[1].text = '01.11.2026 bis 31.01.2027'
for r in lzp.runs[2:]: r._r.getparent().remove(r._r)

# ======================================================== Adressen / Kontakte
h = heading('Auflistung aller am Projekt beteiligten Personen mit ihren Kontaktdaten')
old_tbl = h.getnext(); assert old_tbl.tag == qn('w:tbl')
for r in list(h.iter(qn('w:t'))): pass
hp = [p for p in d.paragraphs if p._p is h][0]
hp.runs[0].text = 'Adressen und Ansprechpartner der Verbundpartner'
for r in hp.runs[1:]: r._r.getparent().remove(r._r)
rm([old_tbl])
NUF = 'NUF'; ZUG = 'ZUG'
pers = [
    ['Name', 'Teilprojekt, Funktion', 'E-Mail', 'Einr.'],
    ['Dr. Werner Hintereis', 'Verbundkoordinator; Leitung TP 1 Gletscher', 'hintereis.werner@nuf.de', NUF],
    ['Timo Gepatsch', 'TP 1 Gletscher', 't.gepatsch@campus.nuf.de', NUF],
    ['Dr. Felicitas Fernagt', 'TP 1 Gletscher (Expertin)', 'f.fernagt@zug.de', ZUG],
    ['Lawinella Maske', 'Leitung TP 2 Schneedynamik', 'l.maske@nuf.de', NUF],
    ['Mats Firnauer', 'TP 2 Schneedynamik', 'm.firnauer@campus.nuf.de', NUF],
    ['Prof. Dr. Detlef Phänollinger', 'Leitung TP 3 Vegetation', 'd.phaenollinger@nuf.de', NUF],
    ['Gloria Luzula', 'TP 3 Vegetation', 'g.luzula@campus.nuf.de', NUF],
    ['Prof. Dr. Lorenz Parzeller', 'Leitung TP 4 Landnutzung', 'l.parzeller@nuf.de', NUF],
    ['Jonas Wiesner', 'TP 4 Landnutzung', 'j.wiesner@campus.nuf.de', NUF],
    ['Elena Rostova', 'Leitung TP 5 Naturgefahren', 'e.rostova@nuf.de', NUF],
    ['Dr. Lukas Brandt', 'TP 5 Naturgefahren (Experte)', 'lu.brandt@zug.de', ZUG],
    ['Maximilian Krüger', 'TP 5 Naturgefahren', 'm.krueger@campus.nuf.de', NUF],
]
put_after(h, [
    P([('Antragsteller und Verbundkoordination: ', True), ('Neuschwanstein Universität Füssen (NUF), Geographisches Institut, 87629 Füssen; Verbundkoordinator Dr. Werner Hintereis. ', False),
       ('Partneruniversität: ', True), ('Zugspitz-Universität Garmisch-Partenkirchen (ZUG), Institut für Alpine Geowissenschaften, 82467 Garmisch-Partenkirchen. Die Praxispartner aus Österreich und Italien nennt Kapitel 5.', False)]),
    TB(pers, [5.2, 5.4, 5.3, 1.1]),
])

# ======================================================== Kurzfassung vor Kap. 1
k1 = heading('1. Ziele')
[p for p in d.paragraphs if p._p is k1][0].paragraph_format.page_break_before = False
kz = H('Kurzfassung des Verbundvorhabens', 1)
k1.addprevious(kz)
[p for p in d.paragraphs if p._p is kz][0].paragraph_format.page_break_before = True
put_after(kz, [P('Das Verbundvorhaben untersucht die klimawandelbedingte Vulnerabilität der Ötztaler Alpen in Tirol und Südtirol mit Methoden des Deep Learning. Fünf Teilprojekte (TP) an der Neuschwanstein Universität Füssen erfassen mit frei verfügbaren Satellitendaten Gletscher (TP 1), Schneedynamik (TP 2), Vegetation (TP 3), Landnutzung und Habitatverlust (TP 4) sowie Hangrutschungen (TP 5). Jedes Teilprojekt bewertet seinen Themenbereich auf einer gemeinsamen Skala von 0 bis 4; die Koordination (AP 6) führt diese Score-Karten zu einer integrierten Vulnerabilitätskarte zusammen. Zwei Fachleute der Zugspitz-Universität Garmisch-Partenkirchen ergänzen das Team. Partner aus der Region (Institut für Interdisziplinäre Gebirgsforschung, Alpenvereine, Lawinenwarndienste, Skigebietsbetreiber) stellen Daten bereit und tragen ihre Kosten selbst. Die Laufzeit reicht vom 01.11.2026 bis 31.01.2027, beantragt werden 122.863,25 € einschließlich Projektpauschale. Karten, Daten und Code werden frei veröffentlicht.')])

# ======================================================== 1.1 kleine Bereinigung
p11 = para_starting('Das Forschungsziel des geplanten Projektes')
pp = [p for p in d.paragraphs if p._p is p11][0]
txt = pp.text.replace('Klimawandel- veränderungen', 'Klimawandelveränderungen').replace('Klimawandelfolgenforschung führen .', 'Klimawandelfolgenforschung führen.').replace('und infolge von Erdrutschen', 'und der Anfälligkeit für Erdrutsche')
rm([p11]); heading('1.1 Gesamtziel des Vorhabens').addnext(P(txt))

# ======================================================== 1.2
a, b = heading('1.2 Bezug des Vorhabens zu den förderpolitischen Zielen'), heading('1.3 Wissenschaftliche und/oder technische Arbeitsziele des Vorhabens')
rm(between(a, b))
HF1 = '„Entwicklung und Einsatz von Methoden und Instrumenten zum Monitoring von Klimawandelauswirkungen im Alpenraum“'
HF2 = '„Innovative Methoden für ein situationsangepasstes Monitoring- und Evaluationssystem basierend auf maschinellem Lernen und Deep Learning“'
put_after(a, [
    P('Das Vorhaben untersucht die klimawandelbedingte Vulnerabilität der Ötztaler Alpen und fällt damit in das dritte förderbare Themenfeld der Bekanntmachung, „Innovative Machine Learning Instrumente zum flächenhaften und quantitativen Monitoring von Klimawandelauswirkungen“. Alle fünf Teilprojekte entwickeln Monitoring-Methoden im Sinne des Handlungsfelds ' + HF1 + ' (Ausnahme: TP 4, siehe unten). Weil jedes Teilprojekt seine Ergebnisse in einem Vulnerabilitätsscore bündelt, bearbeiten alle Teilprojekte zudem das Handlungsfeld ' + HF2 + '. Die Schwerpunkte nach Punkt 3.3 der Bekanntmachung sind:'),
    B([('TP 1 Gletscher: ', True), ('Monitoring von Gletscherfläche und Massenbilanz in Vergangenheit und Zukunft mit Machine-Learning-Methoden.', False)]),
    B([('TP 2 Schneedynamik: ', True), ('künftige Entwicklung von Ausaperungszeitpunkt, maximaler Schneebedeckung und Schneetagen.', False)]),
    B([('TP 3 Vegetation: ', True), ('Veränderung und Verteilung der Vegetationszonen durch den Klimawandel.', False)]),
    B([('TP 4 Landnutzung: ', True), ('Verlust natürlicher Lebensräume durch Skigebiete, Siedlungen, Straßen und aufgegebene Almen. Neben dem Handlungsfeld ' + HF2 + ' passt hier das Handlungsfeld „Auswirkungen von Landnutzungsänderungen auf die Ökosysteme und Vegetationsdynamik“ aus Themenfeld 1.', False)]),
    B([('TP 5 Naturgefahren: ', True), ('Anfälligkeit für Erdrutsche aus geologischen, geomorphologischen, klimatischen, kryosphärischen und vegetationsbezogenen Faktoren; zusätzlich Handlungsfeld „Integrierte Planungsinstrumente und Monitoringkonzepte […] [für] Naturgefahren“.', False)]),
])

# ======================================================== 1.3
a, b = b, heading('2. Stand der Wissenschaft und Technik; bisherige Arbeiten')
rm(between(a, b))
put_after(a, [
    P('Gemeinsames Ergebnis ist eine Karte der Ötztaler Alpen, die die themenspezifischen Vulnerabilitätsbewertungen zusammenführt. Jedes Teilprojekt berechnet dafür einen eigenen Score auf der Skala von 0 bis 4 und stellt ihn als Karte dar. Die Deep-Learning-Methoden sollen sich auf andere Regionen des Alpenraums übertragen lassen.'),
    B([('TP 1 Gletscher: ', True), ('Ein Deep-Learning-Modell berechnet Fläche und Masse der Gletscher. Die Ergebnisse dienen als Basis für eine Zeitreihenanalyse, werden im Hindcast validiert und für die Modellierung der künftigen Entwicklung genutzt. Daraus folgt der Score zur Gletschervulnerabilität.', False)]),
    B([('TP 2 Schneedynamik: ', True), ('Ein Deep-Learning-Modell erfasst Schneetiefe, Schneebedeckung und Schneewasseräquivalent (SWE) räumlich und zeitlich. Auf hochaufgelöste Klimaprojektionen angewandt, quantifiziert es künftige Veränderungen von Schneehöhe, Schneedauer und SWE und zeigt Gebiete mit besonders starken Veränderungen.', False)]),
    B([('TP 3 Vegetation: ', True), ('Ein Deep-Learning-Modell klassifiziert auf Basis von Satellitendaten und Ergebnissen aus TP 2 die Vegetationstypen der subalpinen, alpinen und nivalen Stufe. Der Score folgt der IPCC-Logik aus Exposition, Sensitivität und Anpassungskapazität und zeigt, welche Höhenlagen besonders vulnerabel sind.', False)]),
    B([('TP 4 Landnutzung: ', True), ('Ein Deep-Learning-Klassifikationsmodell (U-Net) erfasst aus Satellitendaten den Landnutzungswandel und den Rückgang natürlicher Habitate. Der Score quantifiziert den Druck der Landnutzung auf natürliche Lebensräume.', False)]),
    B([('TP 5 Naturgefahren: ', True), ('Geologische und geomorphologische Parameter werden mit kryosphärischen, klimatischen und vegetationsbezogenen Faktoren kombiniert; aus InSAR-Daten des European Ground Motion Service werden Hangbewegungen und ihre Beschleunigung berechnet. Nach einer Kollinearitätsprüfung wird ein Modell des maschinellen Lernens trainiert, dessen Score die Anfälligkeit für Hangrutschungen bewertet.', False)]),
    P('Alle Python-Skripte und Abbildungen werden auf dem GitHub-Account „dlalpineshare“ bereitgestellt, damit die Methodik nachvollzogen und weitergenutzt werden kann.'),
])

# ======================================================== 2.1.1
a = heading('2.1.1 Das Untersuchungsgebiet'); b = heading('2.1.2 Methoden und Datensätze')
cap1 = [p for p in d.paragraphs if p.text.startswith('Abbildung 1:')][0]._p
rm(between(cap1, b))
gem = [['Land, Bezirk', 'Gemeinden'],
       ['Österreich, Imst', 'Arzl im Pitztal, Imsterberg, Jerzens, Längenfeld, Oetz, Roppen, Sankt Leonhard im Pitztal, Sautens, Sölden, Umhausen, Wenns'],
       ['Österreich, Landeck', 'Faggen, Fendels, Fliess, Kaunerberg, Kaunertal, Kauns, Prutz, Ried im Oberinntal, Tösens, Pfunds, Nauders'],
       ['Italien, Burggrafenamt', 'Algund (Lagundo), Moos in Passeier (Moso in Passiria), Partschins (Parcines), Riffian (Rifiano), St. Martin in Passeier (San Martino in Passiria), Schnals (Senales), Tirol (Tirolo)'],
       ['Italien, Vinschgau', 'Graun im Vinschgau (Curon Venosta), Mals (Malles Venosta), Schlanders (Silandro), Schluderns (Sluderno)']]
put_after(cap1, [
    P('Da diese naturräumliche Abgrenzung nicht mit administrativen Grenzen übereinstimmt, umfasst das Untersuchungsgebiet die Gemeinden, deren Gebiet überwiegend innerhalb der Ötztaler Alpen nach AVE liegt (Tabelle 1). Gemeindegrenzen sind klar definiert und für statistische und räumliche Analysen gut nutzbar; die AVE-Grenze dient als naturräumliche Referenz.'),
    CAP('Tabelle 1', 'Gemeinden des Untersuchungsgebiets (Quelle: Eurostat, 2025)'),
    TB(gem, [4.2, 12.8], bold_first_col=True),
    P(''),
    P('Die Ötztaler Alpen sind ein Hochgebirge mit zahlreichen Gipfeln über 3.000 m, höchster Gipfel ist die Wildspitze (3.774 m). Tief eingeschnittene Täler, glazial geprägte Formen und ausgedehnte Gletscher machen sie zu einem der am stärksten vergletscherten Gebiete der Ostalpen (Landmann, 2013). Im inneralpinen Trockenbereich fällt vergleichsweise wenig Niederschlag, da sich feuchte Luftmassen bereits an der Alpennordseite abregnen; Höhe, Relief und Exposition führen zu stark unterschiedlichen klimatischen Bedingungen auf engem Raum (Naturpark Ötztal, o. J.). Die Höhenstufen bieten zahlreichen alpinen Lebensräumen und spezialisierten Arten Platz (Landmann, 2013). Zugleich konzentrieren sich Siedlungen, Verkehrswege und touristische Infrastruktur in den Tälern, etwa in Sölden oder Vent (Ötztal Tourismus, o. J.).'),
    P('Die Ostalpen haben sich in den letzten 100 Jahren um knapp 2 °C erwärmt, deutlich stärker als das globale Mittel von 0,8 °C. Bis 2050 wird ein weiterer Anstieg um 1,4 °C, bis zum Ende des Jahrhunderts um 3 bis 5 °C erwartet, verbunden mit veränderten Niederschlägen, einer steigenden Schneefallgrenze, dem Rückgang von Gletschern und Permafrost sowie Veränderungen der hochalpinen Vegetation (DAV, 2015). Diese Veränderungen treffen auf empfindliche Ökosysteme ebenso wie auf besiedelte und wirtschaftlich genutzte Räume und stellen die Anpassungsfähigkeit von Gesellschaft und Umwelt vor erhebliche Herausforderungen (Hartl et al., 2025). Vielfältige Naturräume, deutliche Klimaveränderungen und intensive Nutzung machen die Ötztaler Alpen damit zu einem besonders geeigneten Gebiet, um klimawandelbedingte Vulnerabilität zu erfassen und zu bewerten.'),
])

# ======================================================== 2.1.2
a = b; b = heading('2.2 Bisherige Arbeiten des Antragstellers')
rm(between(a, b))
put_after(a, [
    P('Die Fernerkundung wandelt die Erdoberfläche in flächendeckende, regelmäßig aktualisierte Geodaten um. Mit maschinellem Lernen lassen sich daraus Trends erkennen, Informationen extrahieren und Analysen automatisieren, etwa für das Klimamonitoring, die Objekterkennung und die Klassifizierung der Landbedeckung (Krejcar & Namazi, 2026).'),
    P('Zu den Verfahren des maschinellen Lernens gehören Random Forests (RF), die recheneffizient und robust gegenüber Overfitting, Ausreißern und irrelevanten Merkmalen sind und häufig zur Landklassifizierung, Vegetationskartierung und Überwachung von Umweltveränderungen eingesetzt werden (Khabibullin et al., 2025). Support Vector Machines (SVM) trennen Klassen über eine Hyperebene mit maximalem Abstand und unterscheiden so spektrale Signaturen (Wu et al., 2023). Gradient Boosting Machines (GBM) führen schrittweise Entscheidungsbäume zusammen, die die Fehler vorheriger Modelle korrigieren (Khabibullin et al., 2025).'),
    P('Im Deep Learning erlernen Convolutional Neural Networks (CNN) räumliche Muster in Bilddaten (Zhu et al., 2017) und eignen sich zur Unterscheidung von Landbedeckungsarten, zur Überwachung der Vegetation und zur Kartierung von Infrastruktur (Krejcar & Namazi, 2026). In den Ötztaler Alpen können sie veränderte Schnee-, Naturgefahren- und Vegetationsdynamiken erfassen. Recurrent Neural Networks (RNN), insbesondere Long Short-Term Memory-Netzwerke (LSTM), speichern Informationen früherer Eingaben und eignen sich daher für die Analyse von Zeitreihen und für Prognosen (Khabibullin et al., 2025).'),
    P('Grundlegende Datenquellen sind das Copernicus Data Space Ecosystem (https://dataspace.copernicus.eu) und der USGS Earth Explorer (https://earthexplorer.usgs.gov/) mit multispektralen und Radardaten (SAR); Copernicus bietet zudem jährliche Landbedeckungskarten mit 10 m Auflösung. Regionale Daten zu Naturgefahren, Geophysik und Geologie stellt das Portal GeoSphere Maps für Österreich bereit, Geländemodelle und hochauflösende Orthofotos das Tiroler Geodatenportal (tiris). Klimatische Größen wie Temperatur, Luftdruck und Wind liefert die Reanalyse ERA5 (https://climate.copernicus.eu/climate-reanalysis). Alle genannten Daten sind kostenfrei verfügbar.'),
])

# ======================================================== 2.2.1 Einleitung
pi = para_starting('Nachfolgend sind bereits veröffentlichte')
pi.addprevious(P('Die folgenden Publikationen der Beteiligten haben einen engen Bezug zum Vorhaben (neueste zuerst). Abbildung 2 zeigt die Projektstruktur.')); rm([pi])

# ======================================================== 2.2.2
a = heading('2.2.2 Forschungsprojekte'); b = heading('3. Ausführliche Beschreibung des Arbeitsplans')
rm(between(a, b))
prj = [['Projekt, Träger', 'Fokus', 'Laufzeit, Volumen'],
       ['AI4EO (Artificial Intelligence for Earth Observation); DLR und TU München (Future Lab)', 'Deep Learning für Erdbeobachtungsdaten: Urbanisierung, Landnutzungsänderungen, Klimafolgen (z. B. Hochwasserkartierung, Gletschermonitoring)', '01.2020–10.2026; 1,8 Mio. €'],
       ['ArcticDEM & Permafrost Discovery Gateway; NSF / US-Forschungsverbund', 'Deep Learning auf hochauflösenden Satellitenbildern zur Erfassung tauender Permafrostböden und von Thermokarstseen', '10.2019–09.2025; 2,1 Mio. €'],
       ['SeasFire; ESA', 'Deep Learning mit raumzeitlichen Datenwürfeln zu globalen Waldbrandmustern, Klimavariablen und Emissionen', '09.2022–02.2025; 450.000 €'],
       ['Sen4AgriNet / WorldCereal; ESA', 'Kartierung landwirtschaftlicher Flächen und Ernteausfälle aus Sentinel-1- und Sentinel-2-Zeitreihen', '01.2021–06.2024; 850.000 €'],
       ['DeepCube; EU Horizon 2020 (u. a. MPI für Biogeochemie, Jena)', 'Erklärbare KI auf Copernicus-Daten zu Dürren, Hitzewellen und ihren Folgen für Ökosysteme', '03.2021–08.2024; 1,2 Mio. €'],
       ['ForestCast / TreeMortality; u. a. Universität Würzburg, DLR', 'CNN und Sentinel-Daten zur Kartierung von Waldsterben und Baumarten in Mitteleuropa nach den Dürrejahren ab 2018', '04.2020–03.2023; 380.000 €']]
put_after(a, [P('Die Beteiligten haben an folgenden Forschungsprojekten mitgewirkt oder sie durchgeführt (Tabelle 2, neueste zuerst).'),
              CAP('Tabelle 2', 'Forschungsprojekte der Beteiligten'), TB(prj, [5.6, 8.0, 3.4])])

# ======================================================== 3.1
a = heading('3.1 Vorhabenbezogene Ressourcenplanung'); b = heading('3.2 Meilensteinplanung')
rm(between(a, b))
# Summen aus den Einzeltabellen der bisherigen Fassung (Personalkosten 2026+2027, Summe inkl. 20 % Projektpauschale)
stellen = [  # TP, Stelle, PK, Summe
    ('1', 'Wissenschaftlicher Mitarbeiter (75 %)', 11409.89 + 4629.32, 19247.05),
    ('1', 'Expertin Glaziologie (ZUG), angestellt als wiss. Mitarbeiterin (75 %)', 12797.91 + 5503.77, 21962.02),
    ('1', 'Studentische Hilfskraft (10 h/Woche)', 2079.19 + 1039.60, 3742.54),
    ('2', 'Doktorandin im 3. Promotionsjahr (75 %)', 12866.33 + 5220.24, 21703.88),
    ('2', 'Studentische Hilfskraft mit Bachelor (15 h/Woche)', 2598.99 + 1299.49, 4678.18),
    ('3', 'Professor (Grundausstattung der Universität)', 0, 0),
    ('3', 'Studentische Hilfskraft mit Bachelor (15 h/Woche)', 2598.99 + 1299.49, 4678.18),
    ('4', 'Professor (Grundausstattung der Universität)', 0, 0),
    ('4', 'Studentische Hilfskraft ohne Abschluss (10 h/Woche)', 1577.03 + 788.52, 2838.65),
    ('5', 'Doktorandin (75 %)', 11409.89 + 4629.32, 19247.05),
    ('5', 'Experte SAR/Hangbewegungen (ZUG), angestellt als Doktorand (75 %)', 11409.89 + 4629.32, 19247.05),
    ('5', 'Studentische Hilfskraft (10 h/Woche)', 1577.03 + 788.52, 2838.65),
]
PK = round(sum(s[2] for s in stellen), 2); SUM = round(sum(s[3] for s in stellen), 2); OH = round(SUM - PK, 2)
rows = [['TP', 'Stelle (Umfang)', 'Personal', 'Pauschale', 'Summe']]
for tp, st, pk, su in stellen:
    rows.append([tp, st, de(pk) if pk else '–', de(su - pk) if pk else '–', de(su) if su else 'Universität'])
rows.append(['', 'Summe Personal', de(PK), de(OH), de(SUM)])
REISE = [('Übernachtung Schneefernerhaus, 12 Personen', '12 × 35 €', 420.0),
         ('Verpflegung Schneefernerhaus, 12 Personen', '12 × 55 €', 660.0),
         ('Bahnfahrt Füssen–Garmisch-Partenkirchen und zurück, 10 Personen (Schätzung)', '10 × 40 €', 400.0),
         ('Seilbahn und Seminarraum', 'stellt die Universität', 0.0)]
RS = sum(r[2] for r in REISE); SACH = 1200.0
GES = round(SUM + RS + SACH, 2)
rrows = [['Position', 'Berechnung', 'Betrag']] + [[a_, b_, de(c_) if c_ else '–'] for a_, b_, c_ in REISE] + [['Summe Reisekosten', '', de(RS)]]
tp_rows = [['Teilprojekt', 'Personal', 'Pauschale', 'Reisen, Sachkosten', 'Förderbedarf']]
names = {'1': 'TP 1 Gletscher', '2': 'TP 2 Schneedynamik', '3': 'TP 3 Vegetation', '4': 'TP 4 Landnutzung', '5': 'TP 5 Naturgefahren'}
for k in '12345':
    pk = sum(s[2] for s in stellen if s[0] == k); su = sum(s[3] for s in stellen if s[0] == k)
    tp_rows.append([names[k], de(pk), de(su - pk), '–', de(su)])
tp_rows.append(['AP 6 Koordination (Abschlussworkshop, Sachausgaben)', '–', '–', de(RS + SACH), de(RS + SACH)])
tp_rows.append(['Praxispartner (Kap. 5)', 'Eigenleistung', '–', '–', '0,00 €'])
tp_rows.append(['Summe NUF (einziger Zuwendungsempfänger)', de(PK), de(OH), de(RS + SACH), de(GES)])
put_after(a, [
    P([('Personal. ', True), ('Die Teilprojekte werden von wissenschaftlichem Personal der Neuschwanstein Universität Füssen (NUF) geleitet und von studentischen Hilfskräften unterstützt. Die Professoren in TP 3 und TP 4 finanziert die Universität. Fachwissen, das an der NUF fehlt, bringen zwei befristet angestellte Fachleute der Partneruniversität Garmisch-Partenkirchen (ZUG) ein.', False)]),
    B([('TP 1 Gletscher: ', True), ('Der wissenschaftliche Mitarbeiter ist seit Jahren am Lehrstuhl angestellt und war an mehreren Projekten der Umweltfernerkundung beteiligt. Die Expertin ist Glaziologin; ihr Fachwissen ist unverzichtbar, weil sich die übrigen Beteiligten bisher nicht speziell mit Gletschern befasst haben. Die Hilfskraft übernimmt Recherche, Rohdaten, einfachere Programmieraufgaben und die Score-Karte; dafür reichen 10 Wochenstunden.', False)]),
    B([('TP 2 Schneedynamik: ', True), ('Die Doktorandin ist auf Schneedynamik spezialisiert und kann dank ihrer fortgeschrittenen Promotion die komplexen Zusammenhänge modellieren und die Gruppe leiten. Die Aufbereitung der Fernerkundungsdaten und die Modellentwicklung erfordern eine Hilfskraft mit Bachelorabschluss und 15 Wochenstunden.', False)]),
    B([('TP 3 Vegetation: ', True), ('Der Professor leitet seit Jahren Projekte zur Kartierung alpiner Vegetation mit Sentinel-2 und Deep Learning und verantwortet Klassifikationsmodell und Score. Die Hilfskraft mit Bachelorabschluss (15 h/Woche) übernimmt Datenbeschaffung, Trainingsdaten, einfachere Programmieraufgaben und Karten.', False)]),
    B([('TP 4 Landnutzung: ', True), ('Der Professor segmentiert seit Jahren Gebäude und Landnutzungsklassen mit Deep Learning und verantwortet U-Net-Modelle, Veränderungsanalyse und Score. Die Hilfskraft beschafft und bereitet die Satellitenbilder auf, erstellt Trainingsdaten, prüft Stichproben auf Orthofotos und erstellt Karten. Da die methodisch anspruchsvollen Schritte beim Professor liegen, reichen 10 h/Woche ohne Studienabschluss.', False)]),
    B([('TP 5 Naturgefahren: ', True), ('Die Doktorandin schließt die algorithmische und datentechnische Lücke in Geodatenaufbereitung und Modellierung und koordiniert die Gruppe. Der Experte bringt geomorphologisches und kryosphärisches Wissen, SAR-Kompetenz und Erfahrung in der Modellbewertung ein. Die Hilfskraft (10 h/Woche) unterstützt bei Daten, Trainings- und Referenzdaten, einfacheren Programmieraufgaben und Karten.', False)]),
    P('Grundlage der Berechnung sind die Monatsentgelte der jeweiligen Stelle, der Arbeitgeberanteil von 29,69 %, die anteilige Jahressonderzahlung 2026 und eine Laufzeit von drei Monaten (zwei Monate 2026, ein Monat 2027). Die Einzelberechnung je Stelle liegt in der gemeinsamen Kostenkalkulation vor.'),
    CAP('Tabelle 3', 'Personalausgaben 11/2026 bis 01/2027 (Pauschale = Projektpauschale 20 %)'),
    TB(rows, [1.0, 7.4, 2.9, 2.9, 2.8], align_right_cols=(2, 3, 4), sum_row=True),
    P(''),
    P([('Reisekosten. ', True), ('Abstimmungen mit den Praxispartnern finden per Videokonferenz statt. Reisemittel werden nur für den Abschlussworkshop mit Präsentation der Ergebnisse am Schneefernerhaus (Zugspitze) am 20. und 21.01.2027 beantragt (Tabelle 4). Seilbahn und Seminarraum stellt die Universität.', False)]),
    CAP('Tabelle 4', 'Reisekosten'),
    TB(rrows, [10.0, 4.4, 2.6], align_right_cols=(2,), sum_row=True),
    P(''),
    P([('Sachausgaben, Daten und Rechenleistung. ', True), ('Für Geschäftsbedarf werden 800 € und für Literatur 400 € angesetzt. Alle Satelliten- und Geodaten (Copernicus, USGS, Land Tirol, Autonome Provinz Bozen-Südtirol, OpenStreetMap) sind kostenfrei, Datenkosten fallen nicht an. Rechner, GPU und Software stellt die Universität aus der Grundausstattung.', False)]),
    P([('Gesamtkosten und Förderbedarf. ', True), ('Einziger Zuwendungsempfänger ist die NUF; die Fachleute der ZUG werden über das Vorhaben angestellt. Tabelle 5 zeigt die Aufteilung auf die Teilprojekte.', False)]),
    CAP('Tabelle 5', 'Abschätzung von Gesamtkosten und Förderbedarf nach Teilprojekten und Partnern (Pauschale = Projektpauschale 20 %)'),
    TB(tp_rows, [5.2, 2.9, 2.8, 2.9, 3.2], align_right_cols=(1, 2, 3, 4), sum_row=True),
])

# ======================================================== 3.2
a = heading('3.2 Meilensteinplanung'); b = heading('4. Verwertungsplan')
cap_ap = para_starting('Tabelle 3: Überblick zu den gruppenspezifischen')
cpp = [p for p in d.paragraphs if p._p is cap_ap][0]
for r in cpp.runs[1:]: r._r.getparent().remove(r._r)
cpp.runs[0].text = ''
cpp.add_run('Tabelle 6: ').bold = True
cpp.add_run('Arbeitspakete AP 1.1 bis AP 6.1, je Arbeitspaket eine Tabelle')
for r in cpp.runs: r.font.name = 'Arial'; r.font.size = Pt(12)
cpp.paragraph_format.keep_with_next = True
AP = {
 '1': ('Tabelle 6', 'Arbeitspakete TP 1 Gletscher', [
   ['AP 1.1 Recherche\n01.11.–15.11.2026', 'Methoden für Gletscherfläche, Massenbilanz und Regression recherchieren, geeignete Methoden und benötigte Rohdaten auswählen. Ergebnis: Vorgehen für AP 1.2 bis 1.4.', 'Literaturbasierte Inhalte im Antrag'],
   ['AP 1.2 Rohdaten\n16.11.–29.11.2026', 'Zeitraum und Auflösung festlegen; Landsat-Daten laden, Kacheln zusammenführen und maskieren; Gradienten für die Oberflächenmassenbilanz bestimmen; Trainings- (70–80 %), Validierungs- (20–30 %) und Anwendungsdatensätze mit Data Augmentation.', 'Datensätze und Gradient bereit (29.11.)'],
   ['AP 1.3 Flächen- und Massenbilanzmodell\n30.11.–27.12.2026', 'Modell zur Flächenerkennung und Klassifikationsmodell der Schneelinie aufsetzen, trainieren, validieren, testen und auf das Gebiet anwenden; Oberflächenmassenbilanz nach Rabatel et al. (2005, 2016).', 'Gletscherfläche und Massenbilanz berechnet (27.12.)'],
   ['AP 1.4 Zukunftsprognose\n28.12.2026–10.01.2027', 'Zeitreihen aufbereiten; Trendanalyse (Mann-Kendall, Theil-Sen, Bruchpunkte); Fortschreibung mit Hindcast (Anpassung 1995–2018, Prüfung 2019–2025) gegen ein naives Referenzmodell; verbleibende Fläche und kumulativer Massenverlust.', 'Zukünftige Gletscherentwicklung berechnet (10.01.)'],
   ['AP 1.5 Score-Layer\n11.01.–13.01.2027', 'Score-Formel finalisieren, Score berechnen, Vulnerabilitätskarte in ArcGIS Pro; Übergabe an AP 6.1.', 'Vulnerabilitätskarte (13.01.)'],
   ['AP 1.6 Plakat\n14.01.–20.01.2027', 'Abbildungen auswählen, Infotexte schreiben, Endkontrolle.', 'Plakat fertig (20.01.)']]),
 '2': ('Tabelle 7', 'Arbeitspakete TP 2 Schneedynamik', [
   ['AP 2.1 Daten\n16.11.–29.11.2026', 'CLMS Fractional Snow Cover, MODIS Snow Cover, ERA5-Land bzw. SPARTACUS, Copernicus DEM GLO-30, S3M-Alps und EURO-CORDEX (CMIP6, SSP2-4.5) beschaffen und prüfen; räumlich und zeitlich harmonisieren, Wolken maskieren, Lücken füllen; Trainings- und Testdatensatz mit täglichen Eingangssequenzen.', 'M1.1–M1.3: Daten bewertet, harmonisiert, Datensatz bereit (29.11.)'],
   ['AP 2.2 Modellentwicklung\n30.11.–16.12.2026', 'Meteorologische, topographische und Schnee-Merkmale kombinieren (Zeitfenster z. B. 14 Tage); LSTM für Schneetiefe, Schneebedeckung und SWE, Random Forest als Vergleich; Training, Hyperparameter, Evaluation mit MAE und MSE.', 'M2.1/M2.2: LSTM trainiert (16.12.)'],
   ['AP 2.3 Validierung\n17.12.2026–01.01.2027', 'Vergleich mit Stationsdaten aus dem Ötztal sowie CLMS und MODIS; RMSE, MAE, Bias; Fehler nach Höhe und Saison analysieren; Modell verbessern und finale Konfiguration wählen.', 'M3.1/M3.2: Finales Modell (01.01.)'],
   ['AP 2.4 Klimaszenarien\n02.01.–08.01.2027', 'Szenariodaten aufbereiten und an Vergangenheitsdaten anpassen; Schneehöhe, SWE, Schneebedeckung und Bedeckungsdauer simulieren; Veränderungen gegenüber der Vergangenheit quantifizieren.', 'M4.1–M4.3: Zukunftssimulation (08.01.)'],
   ['AP 2.5 Auswertung\n09.01.–15.01.2027', 'Karten für 2027–2038 und 2039–2050 mit Skigebieten, Zeitreihen an ausgewählten Orten; anfällige Gebiete und Modellgrenzen; Ergebnispräsentation.', 'M5.1/M5.2: Karten und Evaluierung (15.01.)']]),
 '3': ('Tabelle 8', 'Arbeitspakete TP 3 Vegetation', [
   ['AP 3.1 Referenzdaten und Klassenschlüssel\n16.11.–20.11.2026', 'Datenlage der DEIMS-/eLTER-Daten in Obergurgl und HabitAlp 2.0 (Gesäuse) als alternative Trainingsgrundlage prüfen; lokale Kartierungen und Orthofotos ergänzen; Klassenschlüssel mit etwa acht Klassen und Pilotgebiet festlegen.', 'M1: Klassenschlüssel und Referenzierung (20.11.)'],
   ['AP 3.2 Bild- und Trainingsdaten\n21.11.–11.12.2026', 'Sentinel-2-L2A-Sommeraufnahmen auswählen, Wolken, Schnee und Schatten maskieren, Bänder auf 20 m, NDVI, NDRE, NDMI; Referenzen überlagern, Misch- und Randpixel ausschließen; Standorte räumlich getrennt auf Training, Validierung und Test aufteilen.', 'M2: Trainings-, Validierungs- und Testdaten (11.12.)'],
   ['AP 3.3 Training und Validierung\n12.12.2026–06.01.2027', 'MLP (64/32 Neuronen) für Pixelmerkmale oder U-Net bei flächigen Labels, Random Forest als Vergleich; Konfusionsmatrix, F1 je Klasse, Macro-F1; Transfer Gesäuse–Ötztal gesondert prüfen; Karte unsicherer Zuordnungen.', 'M3: Modellauswahl und unabhängiger Test (06.01.)'],
   ['AP 3.4 Höhenverteilung und Vulnerabilität\n07.01.–13.01.2027', 'Klassenanteile in 200-m-Höhenbändern; Exposition (z. B. Temperaturtrend, Schneedeckendauer aus TP 2) und Sensitivität aus der Fachliteratur auf 0–1 skalieren; V = 0,5 × Exposition + 0,5 × Sensitivität, Gewichtungsvarianten vergleichen.', 'M4: Höhenstufen und Score-Karte (13.01.)'],
   ['AP 3.5 Plakat\n14.01.–19.01.2027', 'Workflow, Karten, Modellgüte und Aussagegrenzen darstellen; Projektdokumentation ablegen.', 'M5: Plakat abgabefertig (19.01.)']]),
 '4': ('Tabelle 9', 'Arbeitspakete TP 4 Landnutzung', [
   ['AP 4.1 Konzept und Antrag\n01.11.–22.11.2026', 'Landnutzungskonflikte analysieren und Schwerpunkte festlegen (Skigebiete, Siedlung und Verkehr, Aufgabe von Wiesen und Almen); Literatur zu Vulnerabilität und Habitatverlust; Datenquellen und Machbarkeit des U-Net-Ansatzes prüfen.', 'Antrag abgegeben (22.11.)'],
   ['AP 4.2 Datenerhebung\n23.11.–06.12.2026', 'Landsat 1990, 2000, 2010 sowie Landsat 8/9 und Sentinel-2 für 2020 und 2025 (wolkenarme Sommerszenen); OpenStreetMap, INVEKOS, Realnutzungskarte Südtirol bzw. CORINE, Copernicus DEM, Orthofotos, GHSL, WSF; Labels für fünf Klassen; räumlich getrennte Aufteilung in Training (70–80 %) und Validierung.', 'Datensatz bereit (06.12.)'],
   ['AP 4.3 Klassifikation\n07.12.2026–03.01.2027', 'U-Net (PyTorch) für Sentinel-2 und Landsat auf einem GPU-Rechner der Universität; Validierung an etwa 300 Zufallspunkten je Stichjahr auf Orthofotos (Gesamtgenauigkeit, F1, IoU); Übertragbarkeit auf ältere Landsat-Bilder testen; Landnutzungskarten 1990–2025, Vergleich mit GHSL, WSF und CORINE.', 'U-Net validiert (03.01.)'],
   ['AP 4.4 Veränderungsanalyse\n04.01.–10.01.2027', 'Übergangsmatrizen; Ausbau (Grünland zu Piste, Siedlung oder Verkehr) und Nutzungsaufgabe (Verbuschung von Wiesen und Almen); einmal bebaute oder planierte Flächen bleiben es; Plausibilitätsprüfung an bekannten Ausbauten.', 'Veränderung berechnet (10.01.)'],
   ['AP 4.5 Vulnerabilitätsbewertung\n11.01.–13.01.2027', 'Score 4 Siedlung, Verkehr, Planierung; 3 Pisten ohne Planierung; 2 seit 1990 aufgegebenes Grünland; 1 Störungspuffer 100 m; 0 ungestört; +1 ab 2.200 m (höchstens 4); flächengewichtetes Mittel je 100-m-Zelle; Übergabe an AP 6.1.', 'Score-Karte geliefert (13.01.)'],
   ['AP 4.6 Poster\n14.01.–20.01.2027', 'Karten und Kennzahlen auswählen; Methode, Validierung und Einschränkungen darstellen.', 'Poster fertig (19.01.)']]),
 '5': ('Tabelle 10', 'Arbeitspakete TP 5 Naturgefahren', [
   ['AP 5.1 Vorbereitung\n01.11.–14.11.2026', 'Git, Python und gemeinsame Ordner einrichten; Forschungsstand zur Anfälligkeit für Hangrutschungen; Datenquellen und kartierte Hangrutschungen recherchieren.', 'Gebiet und Datenquellen festgelegt (14.11.)'],
   ['AP 5.2 Ordnen der Daten\n15.11.–28.11.2026', 'Zeitraum der Datensätze festlegen; Zuschnitt, Transformation und Projektion; Modelltyp und Datenstruktur wählen.', 'Zeitraum, Zuschnitt, Modelltyp (28.11.)'],
   ['AP 5.3 Einflussfaktoren\n29.11.–26.12.2026', 'Hangneigung, Exposition, Relief, TPI, TRI, Lithologie, Distanz zu Verwerfungen; Permafrostwahrscheinlichkeit, Distanz zu Gletscherrückzugsgebieten, NDVI.', 'Parameter berechnet (26.12.)'],
   ['AP 5.4 SAR-Analyse\n27.12.2026–06.01.2027', 'EGMS-Daten auswerten; Geschwindigkeiten, Bewegungstrends und Hangbewegungen nach der InSAR-Fachliteratur berechnen.', 'Hangbewegungen berechnet (06.01.)'],
   ['AP 5.5 Kollinearität und Training\n07.01.–13.01.2027', 'Unabhängigkeit der Variablen prüfen (VIF), gemeinsames Datenraster, Modelltraining.', 'Finales Modell (13.01.)'],
   ['AP 5.6 Finalisierung\n14.01.–20.01.2027', 'Anfälligkeitskarte für Hangrutschungen mit aktuellen Daten, Präsentation.', 'Karte und Präsentation (20.01.)']]),
 '6': ('Tabelle 11', 'Arbeitspaket AP 6 Koordination', [
   ['AP 6.1 Zusammenführung\n14.01.–21.01.2027', 'Darstellungsform festlegen und die Score-Karten der Teilprojekte zur gruppenübergreifenden Vulnerabilitätskarte zusammenführen; Präsentation am Schneefernerhaus (20./21.01.) und Abschlussbericht.', 'Gemeinsame Ergebnisdarstellung (21.01.)']]),
}
a.addnext(P('Das Vorhaben läuft vom 01.11.2026 bis 31.01.2027 und ist in sechs Arbeitspakete gegliedert: AP 1 bis AP 5 entsprechen den Teilprojekten, AP 6 ist die Koordination. Tabelle 6 beschreibt jedes Unterarbeitspaket mit Zeitraum, Zielen, Aufgaben, erwarteten Ergebnissen, Meilensteinen, Berührpunkten und Risiken; der Balkenplan steht im Anhang (Abbildung 4). Zu Projektbeginn legen alle Teilprojekte ein gemeinsames Raster und die Score-Skala von 0 bis 4 fest. Bis Mitte Januar 2027 liefern sie ihre Score-Karten an die Koordination.'))
els = []
abb = [['TP', 'Entscheidungspunkt', 'Kriterium', 'Vorgehen'],
       ['1', 'AP 1.3 (27.12.2026)', 'Flächen- oder Schneelinienmodell erreicht trotz Anpassungen keine ausreichende Validierungsgüte.', 'Gletscherinventare und Messreihen des IGF als Referenz nutzen; Prognose in AP 1.4 nur für belastbare Parameter.'],
       ['2', 'M3.2 (01.01.2027)', 'Große systematische Fehler gegenüber Stations- und Satellitendaten, besonders in Extremjahren.', 'Random Forest weiterverwenden oder Szenarien nur für Höhenstufen mit ausreichender Güte rechnen.'],
       ['3', 'M2 und M3 (11.12.2026, 06.01.2027)', 'Zu wenige unabhängige Referenzflächen oder nicht trennbare Klassen.', 'Klassen zusammenfassen, Gebiet verkleinern; ohne lokale Testdaten nur Sensitivitätskarte als Machbarkeitsstudie.'],
       ['4', 'U-Net validiert (03.01.2027)', 'Das Landsat-Modell erkennt die Landnutzung auf älteren Bildern deutlich schlechter.', 'Klassen zusammenfassen oder weniger Stichjahre auswerten, frühe Jahre an Orthofotos prüfen.'],
       ['5', 'AP 5.4 (06.01.2027)', 'EGMS-Daten lückenhaft oder InSAR-Methodik nicht übertragbar.', 'Anfälligkeitsmodell ohne InSAR-Komponente aus den übrigen Faktoren berechnen.'],
       ['6', 'Score-Karten (13.–15.01.2027)', 'Eine Score-Karte liegt nicht rechtzeitig oder nicht im gemeinsamen Raster vor.', 'Gemeinsame Karte aus den vorliegenden Karten, fehlender Themenbereich wird gekennzeichnet.']]
els += [P('Für die kritischen Meilensteine sind Entscheidungs- und Abbruchkriterien festgelegt (Tabelle 7). Ein Teilprojekt, dessen Kriterium greift, wechselt auf die genannte Ausweichlösung, statt die Arbeit abzubrechen. Das Gesamtvorhaben wird abgebrochen, wenn bis zum 06.12.2026 für mehr als zwei Teilprojekte keine nutzbaren Trainingsdaten vorliegen.'),
        CAP('Tabelle 7', 'Entscheidungspunkte und Abbruchkriterien'), TB(abb, [0.9, 3.6, 6.0, 6.5])]
put_after(b.getprevious(), els)

# ======================================================== Kap. 4: Tabellennummern, Publikation
for p in d.paragraphs:
    for r in p.runs:
        if 'zeigt Tabelle 4.' in r.text: r.text = r.text.replace('zeigt Tabelle 4.', 'zeigt Tabelle 8.')
        if '(Tab. 5)' in r.text: r.text = r.text.replace('(Tab. 5)', '(Tab. 9)')
    if p.text.startswith('Tabelle 4: Wirtschaftlicher'):
        for r in p.runs: r.text = r.text.replace('Tabelle 4', 'Tabelle 8')
    if p.text.startswith('Tabelle 5: Technische'):
        for r in p.runs: r.text = r.text.replace('Tabelle 5', 'Tabelle 9')
assert any('Tabelle 8' in p.text for p in d.paragraphs) and any('Tab. 9' in p.text for p in d.paragraphs)
for p in d.paragraphs:
    if p.text.startswith('Tabelle 8:') or p.text.startswith('Tabelle 9:'):
        p.runs[0].bold = True
        p.paragraph_format.keep_with_next = True
risk = para_starting('Für die wichtigsten technischen Risiken')
risk.addprevious(P('Die Ergebnisse sollen nach Projektende gemeinsam in einer begutachteten Open-Access-Fachzeitschrift der Fernerkundung veröffentlicht und auf einer internationalen Fachtagung wie der EGU General Assembly vorgestellt werden.'))

# ======================================================== Kap. 5
a = heading('5. Arbeitsteilung/Zusammenarbeit mit Dritten'); b = heading('6. Notwendigkeit der Zuwendung')
rm(between(a, b))
put_after(a, [
    P([('Arbeitsteilung im Verbund. ', True), ('Alle Teilprojekte und die Koordination sind an der NUF angesiedelt, die Verbundkoordination liegt bei Dr. Werner Hintereis (TP 1). Die Teilprojekte arbeiten auf einem gemeinsamen Raster und mit der gemeinsamen Score-Skala von 0 bis 4. Zwischen ihnen fließen Daten: TP 2 liefert die Schneedeckendauer an TP 3, TP 1 und TP 2 unterstützen TP 3 bei der Maskierung von Schnee und Eis, TP 3 und TP 4 stimmen Weide-, Pisten- und Verbuschungsflächen ab, und TP 5 bezieht kryosphärische und vegetationsbezogene Faktoren ein. Die Koordination (AP 6) führt die Score-Karten zur gemeinsamen Vulnerabilitätskarte zusammen. Zwei Fachleute der ZUG verstärken TP 1 (Glaziologie) und TP 5 (Radarfernerkundung und Hangbewegungen).', False)]),
    P([('Zusammenarbeit mit Dritten. ', True), ('Vier Partner aus der Untersuchungsregion leisten eigenständige Beiträge. Sie liefern unabhängige Felddaten zur Validierung der Deep-Learning-Verfahren und stellen sicher, dass die Ergebnisse dem Bedarf der Anwender entsprechen.', False)]),
    B([('Institut für Interdisziplinäre Gebirgsforschung (IGF) der Österreichischen Akademie der Wissenschaften: ', True), ('forscht im gesamten Alpenraum zu Naturgefahren, Gletschern, Permafrost, Vegetation und Landnutzung und deckt damit alle Teilprojekte ab. Es liefert Gletscherbestände, Frontlagen- und Massenbilanzreihen, Vegetationsaufnahmen und Monitoringdaten zu Gipfelfloren (z. B. GLORIA) sowie Kartierungen von Massenbewegungen, Muren und Permafrost und unterstützt die fachliche Validierung. Es erhält im Gegenzug Karten, Datensätze und Prognosen.', False)]),
    B([('Alpenvereine (DAV, ÖAV, AVS): ', True), ('betreiben über 40 Hütten im Gebiet. Sie können Schneehöhen- und Ausaperungsbeobachtungen, Fotodokumentationen zum Gletscherzustand, Beobachtungen zu Vegetation und Weideflächen, Lage und Zustand von Wegen sowie Besucherzahlen beitragen. Sie erhalten Szenarien zu Schneedauer und Schneesicherheit nach Höhenstufen und Vulnerabilitätskarten für Hütten und Zustiege.', False)]),
    B([('Lawinenwarndienste Tirol und Südtirol: ', True), ('liefern Schneehöhen-, Neuschnee- und Stationsdaten, Schneeprofile und Lawinenereignisse und ordnen die Schneemodellierung fachlich ein, besonders in Extremjahren. Als Landeseinrichtungen erfüllen sie die Vorgabe, eine Einrichtung aus der Untersuchungsregion einzubinden. Sie erhalten Karten von Schneebedeckung, Schneetiefe und SWE, Szenarien zur Schneedauer sowie dokumentierte Modelle und Code.', False)]),
    B([('Skigebietsbetreiber im Untersuchungsgebiet: ', True), ('sind Datenhalter und Anwender zugleich. Sie liefern Schneehöhen- und Beschneiungsdaten, Betriebstage, Besucherzahlen, Angaben zu Gletscherskigebieten, zu Liften, Pisten und Parkplätzen sowie zu Ereignissen wie Lawinen, Muren und Steinschlag. Sie erhalten Szenarien zu Schneedauer und Schneesicherheit bis etwa 2035, Einschätzungen zum Gletscherverhalten und Vulnerabilitätskarten für die touristische Infrastruktur. Da viele Betreiber kleine und mittlere Unternehmen sind, bindet das Vorhaben auch KMU ein.', False)]),
    P([('Rahmenbedingungen. ', True), ('Die Partner tragen ihre Aufwendungen selbst; ausländische Partner können laut Bekanntmachung nicht aus der Zuwendung finanziert werden. Die Zusammenarbeit wird in einer Kooperationsvereinbarung (BMFTR-Vordruck 0110) geregelt, die zum Projektbeginn vorbereitet wird. Die Ergebnisse werden dem Vernetzungs- und Transfervorhaben und der geplanten Forschungsdatenplattform zur Verfügung gestellt.', False)]),
])

# ======================================================== Kap. 6
a = heading('6. Notwendigkeit der Zuwendung'); b = heading('7. Referenzen und Kompetenzen')
rm(between(a, b))
put_after(a, [
    H('6.1 Ausgangslage und Grundausstattung', 2),
    P('Das Vorhaben ist am Geographischen Institut der NUF angesiedelt. Die Grundausstattung umfasst Arbeitsplätze, Räume, Rechner einschließlich GPU, Software und die Arbeitszeit des festen wissenschaftlichen Personals, darunter der beiden beteiligten Professoren. Sie ist durch Lehre und laufende Forschung vollständig ausgelastet.'),
    P('Ein Vorhaben mit fünf Teilprojekten und Koordination erfordert zusätzliches Personal: fünf studentische Hilfskräfte, einen wissenschaftlichen Mitarbeiter und zwei Doktorandinnen sowie zwei befristet angestellte Fachleute der Zugspitz-Universität Garmisch-Partenkirchen (Tabelle 3). Hinzu kommen die Aufbereitung großer Datenmengen und rechenintensive Deep-Learning-Verfahren (U-Net, CNN, MLP, LSTM). Der Grundhaushalt der Universität enthält dafür in der Laufzeit vom 01.11.2026 bis 31.01.2027 keine Mittel, und die Praxispartner tragen nur ihre eigenen Aufwendungen (Kapitel 5).'),
    P('Eine Förderung aus EU-Programmen wurde geprüft. Interreg Alpenraum und Horizon Europe setzen internationale Konsortien sowie längere Antrags- und Laufzeiten voraus und kommen für dieses dreimonatige Vorhaben nicht in Betracht. Sie werden für eine Anschlussförderung angestrebt (Kapitel 4.3).'),
    H('6.2 Ausgaben, die nicht aus Eigenmitteln gedeckt werden können', 2),
    P('Beantragt wird eine Zuwendung auf Ausgabenbasis (AZA):'),
    B([('Personalausgaben: ', True), (de(PK) + ' (Tabelle 3)', False)]),
    B([('Projektpauschale von 20 % auf die Personalausgaben: ', True), (de(OH), False)]),
    B([('Reisekosten für den Abschlussworkshop: ', True), (de(RS) + ' (Tabelle 4)', False)]),
    B([('Sächliche Verwaltungsausgaben (Geschäftsbedarf, Literatur): ', True), (de(SACH), False)]),
    P([('Die beantragten Gesamtausgaben betragen ' + de(GES) + '. ', True), ('Die Aufteilung auf die Teilprojekte zeigt Tabelle 5. Die Ausgaben sind auf das notwendige Maß beschränkt: Daten sind kostenfrei, Abstimmungen laufen per Videokonferenz, und Professoren, Räume und Rechner trägt die Universität.', False)]),
    H('6.3 Öffentliches Interesse und Angemessenheit', 2),
    P('Das Vorhaben ist anwendungsorientiert. Es entwickelt ML-basierte Instrumente zum flächenhaften Monitoring von Klimawandelauswirkungen und liefert entscheidungsrelevantes Wissen für die Klimaanpassung im Alpenraum; damit trägt es zu den Themenfeldern der Bekanntmachung bei. Die Verfahren sind auf vergleichbare Regionen in Europa übertragbar. Karten, Datensätze und Code werden der geplanten Forschungsdatenplattform übergeben, stehen der Öffentlichkeit offen und dienen keinem kommerziellen Eigennutzen; das spricht für eine öffentliche Finanzierung. Als Eigenbeitrag stellt die Universität Infrastruktur, Software, Räume und die Arbeitszeit des betreuenden Personals bereit.'),
])

# ======================================================== 7.2 kompakt
a = heading('7.2 Kompetenzen'); b = heading('Anhang')
[p for p in d.paragraphs if p._p is a][0].paragraph_format.page_break_before = False
rm(between(a, b))
cv = [['Person, Einrichtung', 'Rolle im Vorhaben', 'Qualifikation', 'Relevante Erfahrung'],
 ['Dr. Werner Hintereis, NUF', 'Verbundkoordinator, Leitung TP 1; wiss. Mitarbeiter', 'Promotion Physische Geographie (NUF, 2021); seit 2023 Postdoc an der NUF', 'ML- und Zeitreihenmethoden für Multisensor-Satellitendaten im Alpenraum; Projektkoordination, Datenmanagement; Gastforscher Wageningen University'],
 ['Timo Gepatsch, NUF', 'TP 1, studentische Hilfskraft', 'B.Sc. Geographie (NUF, 2024), Masterstudium', 'Hilfskraft seit 2023: Rohdaten, Python, Score-Karten in ArcGIS Pro; Sentinel-2, Landsat, Gletscherkartierung'],
 ['Dr. Felicitas Fernagt, ZUG', 'TP 1, Expertin Glaziologie', 'Promotion Physische Geographie (ZUG, 2026); M.Sc. Klimatologie und Glaziologie (Innsbruck)', 'Gletscherflächen, Höhenänderungen und Massenbilanz; Modellierung unter Klimaszenarien; EGU 2025'],
 ['Lawinella Maske, NUF', 'Leitung TP 2; Doktorandin', 'M.Sc. Geographie (Bern); Promotion seit 2024 (NUF)', 'Schneedeckenmodellierung (SNOWPACK), Kalibrierung und Validierung; Hilfskraft am SLF Davos; Sentinel-1/-2, MODIS'],
 ['Mats Firnauer, NUF', 'TP 2, wiss. Hilfskraft', 'B.Sc. Geographie (NUF, 2025)', 'U-Net (PyTorch) zur Schneebedeckung aus Sentinel-2; Wolkenmaskierung, Trainingsdaten; Praktikum GeoSphere Austria'],
 ['Prof. Dr. Detlef Phänollinger, NUF', 'Leitung TP 3', 'Professor für Vegetationsfernerkundung und Geoinformatik (seit 2018)', 'Kartierung alpiner Vegetation mit Sentinel-2; Klassifikation mit RF, MLP und CNN; Leitung AG Vegetationsfernerkundung'],
 ['Gloria Luzula, NUF', 'TP 3, studentische Hilfskraft', 'B.Sc. Geographie (LMU, 2024), Masterstudium', 'Vegetationskartierung mit Sentinel-2-Zeitreihen und Random Forest; Datenaufbereitung in GEE und Python'],
 ['Prof. Dr. Lorenz Parzeller, NUF', 'Leitung TP 4', 'Professor für Geoinformatik und Landnutzungswandel (seit 2020); Promotion ITC Twente', 'DL-Segmentierung von Gebäuden und Landnutzung (PyTorch, DeepLabv3+, SegFormer); Flächenverbrauch aus Landsat; Interreg-Alpine-Space- und DFG-Projekte'],
 ['Jonas Wiesner, NUF', 'TP 4, studentische Hilfskraft', 'Bachelorstudium Geographie (NUF, seit 2024)', 'Erkennung aufgegebener Almen mit Sentinel-2 und Random Forest (GeoChallenge Allgäu 2026, 2. Platz); Digitalisierung von Landnutzung'],
 ['Elena Rostova, NUF', 'Leitung TP 5; Doktorandin', 'M.Sc. Data Engineering and Analytics (TUM, 2026)', 'Self-Supervised Learning, Vision Transformer; DL-Training auf HPC (DLR); IGARSS 2025'],
 ['Dr. Lukas Brandt, ZUG', 'TP 5, Experte SAR und Hangbewegungen', 'Promotion Geowissenschaften (LMU, 2024); seit 2024 Postdoc an der ZUG', 'InSAR-Zeitreihen, CNN und LSTM für die Frühwarnung vor alpinen Massenbewegungen; Rechencluster LRZ'],
 ['Maximilian Krüger, NUF', 'TP 5, studentische Hilfskraft', 'B.Sc. Umweltingenieurwesen (TUM, 2025), Masterstudium', 'CNN und Random Forest (Projektseminar Deep Learning); Sentinel-1/-2; Hackathon zur Flächenversiegelung']]
put_after(a, [P('Tabelle 10 fasst die Qualifikation der Beteiligten zusammen. Ausführliche Lebensläufe liegen vor und werden auf Anfrage nachgereicht.'),
              CAP('Tabelle 10', 'Kompetenzen der Projektbeteiligten'), TB(cv, [3.6, 3.4, 4.3, 5.7])])

# ======================================================== Anhang
for p in d.paragraphs:
    if p.text.startswith('Abbildung 4:'):
        p.runs[-1].text = 'Arbeits- und Zeitplan der Arbeitspakete AP 1 bis AP 6 im Projektzeitraum 01.11.2026 bis 31.01.2027 (letzter Meilenstein 21.01.2027). Balken = Phasen, Rauten = Meilensteine (erstellt mit mermaid.live).'
        for r in p.runs[1:-1]: r._r.getparent().remove(r._r)
if not KEEP_SKIZZE:
    cap3 = [p for p in d.paragraphs if p.text.startswith('Abbildung 3:')][0]._p
    pic = cap3.getprevious()
    assert list(pic.iter(qn('w:drawing')))
    rm([pic, cap3])
    for p in d.paragraphs:
        if p.text.startswith('Abbildung 4:'): p.runs[0].text = 'Abbildung 3: '
# Gantt-Bild auf volle Breite
ah = heading('Anhang')
el = ah.getnext()
while el is not None and not list(el.iter(qn('w:drawing'))): el = el.getnext()
ext = list(el.iter(qn('wp:extent')))[0]
cx, cy = int(ext.get('cx')), int(ext.get('cy')); nw = int(Cm(17))
for e_ in el.iter():
    if e_.tag in (qn('wp:extent'), '{http://schemas.openxmlformats.org/drawingml/2006/main}ext'):
        if e_.get('cx'): e_.set('cx', str(nw)); e_.set('cy', str(int(cy * nw / cx)))
# KI-Tabelle: Überschrift + Nummer
for t in body.iter(qn('w:tbl')):
    if T(t).startswith('KI-Dokumentationstabelle'):
        t.addprevious(CAP('Tabelle 11', 'Dokumentation der Nutzung von KI-Sprachmodellen'))
        W = [2.3, 2.0, 2.4, 3.4, 3.6, 3.3]
        gcs = t.find(qn('w:tblGrid')).findall(qn('w:gridCol'))
        print('KI grid', len(gcs))
        for gc, w_ in zip(gcs, W): gc.set(qn('w:w'), str(int(w_ * 567)))
        lay = t.find(qn('w:tblPr')).find(qn('w:tblLayout'))
        if lay is not None: t.find(qn('w:tblPr')).remove(lay)
        t.find(qn('w:tblPr')).append(E('w:tblLayout', **{'w:type': 'fixed'}))
        for tr in t.findall(qn('w:tr')):
            ci = 0
            for tc in tr.findall(qn('w:tc')):
                pr = tc.find(qn('w:tcPr'))
                if pr is None: pr = OxmlElement('w:tcPr'); tc.insert(0, pr)
                sp = pr.find(qn('w:gridSpan')); n = int(sp.get(qn('w:val'))) if sp is not None else 1
                w_ = sum(W[ci:ci + n]); ci += n
                tw = pr.find(qn('w:tcW'))
                if tw is None: tw = OxmlElement('w:tcW'); pr.insert(0, tw)
                tw.set(qn('w:w'), str(int(w_ * 567))); tw.set(qn('w:type'), 'dxa')
        break
# Abbildung-4-Verweis in 3.2 anpassen
if not KEEP_SKIZZE:
    for p in d.paragraphs:
        for r in p.runs:
            if '(Abbildung 4)' in r.text: r.text = r.text.replace('(Abbildung 4)', '(Abbildung 3)')

# ======================================================== Tabellen auf Seitenbreite, Zellabstand
for tbl in body.iter(qn('w:tbl')):
    tp = tbl.find(qn('w:tblPr'))
    w = tp.find(qn('w:tblW'))
    if w is None: w = OxmlElement('w:tblW'); tp.append(w)
    w.set(qn('w:w'), '5000'); w.set(qn('w:type'), 'pct')
    if tp.find(qn('w:tblCellMar')) is None:
        cm = OxmlElement('w:tblCellMar')
        for side in ('left', 'right'): cm.append(E('w:' + side, **{'w:w': '57', 'w:type': 'dxa'}))
        tp.append(cm)

# ======================================================== Inhaltsverzeichnis neu
toc_h = [p for p in d.paragraphs if p.text.strip() == 'Inhaltsverzeichnis'][0]._p
el = toc_h.getnext(); old = []
while True:
    old.append(el)
    if any(f.get(qn('w:fldCharType')) == 'end' for f in el.iter(qn('w:fldChar'))): break
    el = el.getnext()
def toc_field_paras():
    ps = []; entries = TOC or [['(Inhaltsverzeichnis: in Word mit Rechtsklick > Feld aktualisieren)', 0, '']]
    for k, (text, lvl, pg) in enumerate(entries):
        p = OxmlElement('w:p')
        pPr = OxmlElement('w:pPr'); tabs = OxmlElement('w:tabs')
        tabs.append(E('w:tab', **{'w:val': 'right', 'w:leader': 'dot', 'w:pos': '9628'})); pPr.append(tabs)
        pPr.append(E('w:spacing', **{'w:after': '20', 'w:line': '240', 'w:lineRule': 'auto'}))
        pPr.append(E('w:ind', **{'w:left': str(360 * lvl)})); p.append(pPr)
        if k == 0:
            r1 = OxmlElement('w:r'); r1.append(E('w:fldChar', **{'w:fldCharType': 'begin'})); p.append(r1)
            r2 = OxmlElement('w:r'); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' TOC \\o "1-3" \\h \\z \\u '; r2.append(it); p.append(r2)
            r3 = OxmlElement('w:r'); r3.append(E('w:fldChar', **{'w:fldCharType': 'separate'})); p.append(r3)
        r = OxmlElement('w:r'); rp = OxmlElement('w:rPr')
        rf = E('w:rFonts', **{'w:ascii': 'Arial', 'w:hAnsi': 'Arial', 'w:cs': 'Arial'}); rp.append(rf)
        if lvl == 0 and TOC: rp.append(OxmlElement('w:b'))
        r.append(rp)
        t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = text; r.append(t)
        if pg != '':
            r.append(OxmlElement('w:tab')); t2 = OxmlElement('w:t'); t2.text = str(pg); r.append(t2)
        p.append(r); ps.append(p)
    rend = OxmlElement('w:r'); rend.append(E('w:fldChar', **{'w:fldCharType': 'end'})); ps[-1].append(rend)
    return ps
put_after(toc_h, toc_field_paras()); rm(old)

# Leere Absätze direkt vor Überschriften entfernen
for pe in list(body.findall(qn('w:p'))):
    if T(pe).strip() == '' and not list(pe.iter(qn('w:drawing'))) and not list(pe.iter(qn('w:br'))) and not list(pe.iter(qn('w:fldChar'))):
        nx = pe.getnext()
        if nx is not None and nx.tag == qn('w:p'):
            st = nx.find(qn('w:pPr'))
            sty = st.find(qn('w:pStyle')).get(qn('w:val')) if st is not None and st.find(qn('w:pStyle')) is not None else ''
            if sty.startswith('Heading'): body.remove(pe)

d.save(OUT)
print('Personal', de(PK), 'Pauschale', de(OH), 'Summe Personal', de(SUM), 'Reisen', de(RS), 'Gesamt', de(GES))
