"""Builds the batchUpdate requests for the Gruppe-4 working doc.
Usage: python3 g4doc.py > requests.json
Paragraph spec: (style, [segments], bullet)
segment: str | ('link', text, url) | ('b', text) | ('ph', text)  (placeholder, highlighted)
"""
import json, sys

PH = lambda t='[Link einfügen]': ('ph', t)
L = lambda t, u: ('link', t, u)
B = lambda t: ('b', t)

GANTT = '<Google-Link entfernt (öffentliches Repo)>'
DOKU = '<Google-Link entfernt (öffentliches Repo)>'
ANTRAG = '<Google-Link entfernt (öffentliches Repo)>'
KOSTEN = '<Google-Link entfernt (öffentliches Repo)>'
LIT = '<Google-Link entfernt (öffentliches Repo)>'
KI = '<Google-Link entfernt (öffentliches Repo)>'
LAYOUT = '<Google-Link entfernt (öffentliches Repo)>'
SIDL = 'https://github.com/satellite-image-deep-learning'

S2 = 'https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED'
L5 = 'https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LT05_C02_T1_L2'
DEM = 'https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30'
OSM = 'https://www.openstreetmap.org/copyright'
OVERPASS = 'https://overpass-turbo.eu'
GHSL = 'https://human-settlement.emergency.copernicus.eu/ghs_buS2023.php'
WSF = 'https://doi.org/10.1553/giscience2021_01_s33'
BZ = 'https://geonetwork1.civis.bz.it/geonetwork/srv/api/records/p_bz:LandUse'

def doi(d):
    return 'https://doi.org/' + d

TABS = {}
ORDER = []
P = []
def tab(name):
    global P
    P = []
    TABS[name] = P
    ORDER.append(name)

tab('Überblick')
def h(level, *segs): P.append(('HEADING_%d' % level, list(segs), False))
def t(*segs): P.append(('NORMAL_TEXT', list(segs), False))
def li(*segs): P.append(('NORMAL_TEXT', list(segs), True))
def title(*segs): P.append(('TITLE', list(segs), False))
def sub(*segs): P.append(('SUBTITLE', list(segs), False))

SECTIONS = ['Datenquellen', 'Literatur', 'Tools und Code', 'Ergebnisse', 'Offene Fragen']

title('Gruppe 4 Landnutzung: Arbeitsdokument')
sub('Habitatverlust durch Landnutzungswandel seit 1990 in den Ötztaler Alpen · Projekt DeepAlpine · Laurin, Hanyu, Ben')

h(1, 'Überblick')
t('Hier sammeln wir alles, was wir für unser Teilprojekt brauchen: Links zu Daten, Literatur, Code, Ergebnisse und offene Fragen. Das Dokument folgt chronologisch unseren sechs Phasen aus dem Gantt-Diagramm. Neue Einträge bitte mit Datum und Namenskürzel versehen. Gelb markierte Stellen sind Platzhalter, die noch gefüllt werden müssen.')
h(2, 'Worum es geht')
li('Ziel: Habitatverlust durch Landnutzungswandel seit 1990 erfassen und als Score-Karte (0 bis 4) in die gemeinsame Vulnerabilitätskarte einbringen.')
li('Methode: U-Net-Klassifikation mit fünf Klassen (Skipiste und Planierfläche, Siedlung und Verkehr, Grünland, Wald und Gebüsch, Sonstiges).')
li('Stichjahre: 1990, 2000 und 2010 mit Landsat (Modell auf Landsat 8/9 von heute trainiert), 2020 und 2025 mit Sentinel-2.')
li('Bewertung: Übergangsmatrizen zwischen den Stichjahren, Score je 100-m-Zelle, ein Punkt Zuschlag in der hochalpinen Stufe (höchstens 4).')
li('Grundregel: nur kostenlose Daten.')
h(2, 'Phasen und Meilensteine (laut Gantt)')
li(B('Phase 1 Konzept, Antrag'), ' (01.11.2026 bis 22.11.2026), AP 4.1 Konzeptentwicklung und Antragstellung, Meilenstein laut AP-Tabelle: Abgabe des Projektantrags (22.11.2026)')
li(B('Phase 2 Daten'), ' (23.11.2026 bis 06.12.2026), AP 4.2 Datenerhebung, M4.1 Datensatz bereit (06.12.2026)')
li(B('Phase 3 U-Net'), ' (07.12.2026 bis 03.01.2027), AP 4.3 Landnutzungsklassifikation, M4.2 U-Net validiert (03.01.2027)')
li(B('Phase 4 Veränderung'), ' (04.01.2027 bis 10.01.2027), AP 4.4 Analyse des Landnutzungswandels, M4.3 Veränderung berechnet (10.01.2027)')
li(B('Phase 5 Score'), ' (11.01.2027 bis 13.01.2027), AP 4.5 Vulnerabilitätsbewertung, M4.4 Score-Karte geliefert (13.01.2027)')
li(B('Phase 6 Poster'), ' (14.01.2027 bis 20.01.2027), AP 4.6 Wissenschaftliches Poster, M4.5 Poster fertig (20.01.2027)')
h(2, 'Gemeinsame Dokumente des Gesamtprojekts')
li(L('Gantt-Diagramm (Vorlage_Arbeitspakete_Gantt)', GANTT), ', AP 4 = Gruppe 4')
li(L('Doku_DL_UMFE', DOKU), ', unser Bereich ist der Tab „Dokumente_Gruppe_4“ mit Untertab „3.2 Meilensteinplanung“')
li(L('Projektantrag (Google Doc)', ANTRAG), ', unser Teil: Kapitel 4 Verwertungsplan und AP-Tabellen 4.1 bis 4.6 in Kapitel 3.2')
li(L('Layoutvorlage Vorhabenbeschreibung', LAYOUT), ' (Tabellenlayout der Arbeitspakete)')
li(L('Kostenkalkulation', KOSTEN), ', Blatt „G4“')
li(L('Vorlage_Literatur', LIT), ', alle zitierten Quellen nach APA 7, nur geprüfte Quellen')
li(L('KI-Dokumentation', KI), ', hier tragen wir jede Nutzung von Sprachmodellen ein')
li('Vom Professor empfohlen: ', L('satellite-image-deep-learning auf GitHub', SIDL), ', vor allem das Repo „techniques“ (Segmentation, Land use, Change detection) und „datasets“')

h(1, 'Inhaltsverzeichnis')
t('Jede Phase hat einen eigenen Tab (links in der Seitenleiste). Innerhalb eines Tabs gibt es immer dieselben Abschnitte: Datenquellen, Literatur, Tools und Code, Ergebnisse, Offene Fragen.')
t('{{TOC}}')

PHASES = [
    ('Phase 1: Konzept, Antrag', '01.11.2026 bis 22.11.2026', 'AP 4.1 Konzeptentwicklung und Antragstellung', 'Meilenstein laut AP-Tabelle: Abgabe des Projektantrags (22.11.2026). Im Gantt hat diese Phase keinen eigenen Meilenstein.'),
    ('Phase 2: Daten', '23.11.2026 bis 06.12.2026', 'AP 4.2 Datenerhebung', 'Meilenstein M4.1 Datensatz bereit (06.12.2026)'),
    ('Phase 3: U-Net', '07.12.2026 bis 03.01.2027', 'AP 4.3 Landnutzungsklassifikation', 'Meilenstein M4.2 U-Net validiert (03.01.2027)'),
    ('Phase 4: Veränderung', '04.01.2027 bis 10.01.2027', 'AP 4.4 Analyse des Landnutzungswandels', 'Meilenstein M4.3 Veränderung berechnet (10.01.2027)'),
    ('Phase 5: Score', '11.01.2027 bis 13.01.2027', 'AP 4.5 Vulnerabilitätsbewertung', 'Meilenstein M4.4 Score-Karte geliefert (13.01.2027)'),
    ('Phase 6: Poster', '14.01.2027 bis 20.01.2027', 'AP 4.6 Wissenschaftliches Poster', 'Meilenstein M4.5 Poster fertig (20.01.2027)'),
]

CONTENT = {
 0: {
  'Ziel': 'Forschungsrichtung festlegen, methodisches Konzept entwickeln, Beitrag von Gruppe 4 zum Projektantrag schreiben.',
  'Datenquellen': [
    ['Übersicht aller geprüften Datenquellen siehe Phase 2. Für den Verwertungsplan genutzt: Preisliste Satellitendaten LAND INFO 2025 (PDF im Seminarordner „Pro Sem/Hilfsmittel“).'],
  ],
  'Literatur': [
    [L('Turner et al. (2003): Remote sensing for biodiversity science and conservation', doi('10.1016/S0169-5347(03)00070-3'))],
    [L('Rocchini et al. (2016): Satellite remote sensing to monitor species diversity', doi('10.1002/rse2.9'))],
    [L('Newbold et al. (2015): Global effects of land use on local terrestrial biodiversity', doi('10.1038/nature14324'))],
    [L('Tasser & Tappeiner (2002): Impact of land use changes on mountain vegetation', doi('10.1111/j.1654-109X.2002.tb00547.x'))],
    [L('Wipf et al. (2005): Effects of ski piste preparation on alpine vegetation', doi('10.1111/j.1365-2664.2005.01011.x'))],
    [L('Sato et al. (2013): The effects of winter recreation on alpine and subalpine fauna', doi('10.1371/journal.pone.0064282'))],
    [L('Steinbauer et al. (2018): Accelerated increase in plant species richness on mountain summits', doi('10.1038/s41586-018-0005-6'))],
    [L('Rumpf et al. (2018): Range dynamics of mountain plants decrease with elevation', doi('10.1073/pnas.1713936115'))],
    ['Weitere Lektüre aus Laurins Literatursammlung vom 12.11. (PDFs liegen bei Laurin im Ordner „02_Biodiversitaet“): ',
     L('Pettorelli et al. 2016', doi('10.1002/rse2.15')), ', ', L('Skidmore et al. 2021', doi('10.1038/s41559-021-01451-x')), ', ',
     L('Pauli et al. 2012', doi('10.1126/science.1219033')), ', ', L('Dullinger et al. 2012', doi('10.1038/nclimate1514')), ', ',
     L('Rahbek et al. 2019', doi('10.1126/science.aax0149'))],
    ['Quellen zum Verwertungsplan: LAND INFO (2025) Preisliste, Interreg B-Alpenraumprogramm 2021–2027 (Zusammenfassung), Bekanntmachung BMFTR (BAnz AT 09.10.2026 B7); alle als PDF im Seminarordner „Pro Sem“'],
  ],
  'Tools und Code': [['Noch nichts nötig. ', PH('[Link einfügen, falls etwas dazukommt]')]],
  'Ergebnisse': [
    ['Kapitel 4 Verwertungsplan und AP-Tabellen 4.1 bis 4.6 im ', L('Projektantrag', ANTRAG)],
    ['Planungstabelle „3.2 Meilensteinplanung“ im ', L('Doku-Doc', DOKU)],
    ['Abgabe des gesamten Antrags am 22.11.2026 (Word und PDF per Mail); Verteidigung am 25.11.2026'],
  ],
  'Offene Fragen': [
    ['Sind die Annahmen „Störungspuffer 100 m“ und „Hochlage ab 2.200 m“ endgültig?'],
    ['Zitierfähige Originalquelle für die INVEKOS-Daten (AMA bzw. data.gv.at) fehlt noch'],
    ['Marconcini et al. (2021) zum World Settlement Footprint ist erst teilweise geprüft'],
  ],
 },
 1: {
  'Ziel': 'Satellitenbilder und ergänzende Geodaten beschaffen, vorverarbeiten und Trainingslabels für die fünf Klassen erstellen.',
  'Datenquellen': [
    [B('Sentinel-2'), ' (2020, 2025, 10 m): ', L('Harmonized Sentinel-2 MSI Level-2A im Earth Engine Katalog', S2)],
    [B('Landsat 5'), ' (1990, 2000, 2010, 30 m): ', L('USGS Landsat 5 Level 2, Collection 2, Tier 1 im Earth Engine Katalog', L5)],
    [B('Landsat 7, 8 und 9'), ' (Training auf heutigen Bildern): ', PH('[Link einfügen, noch nicht geprüft]')],
    [B('Copernicus DEM GLO-30'), ' (Hochlage): ', L('Earth Engine Katalog', DEM), '; dort am 17.11.2026 als „deprecated“ markiert, Nachfolge-Datensatz prüfen'],
    [B('OpenStreetMap'), ' (Pisten, Lifte, Gebäude, Straßen): ', L('Lizenz und Nennung', OSM), ', Abfragen über ', L('overpass turbo', OVERPASS)],
    [B('Unser OSM-Export vom 15.11.2026'), ': OSM_Pisten_Lifte_Skigebiete_2026-11-15.geojson (1.592 Pisten-Linien, 326 Flächen, 469 Lifte, alle fünf Skigebiete enthalten). Datei liegt bei Laurin: ', PH('[Link zum geteilten Ordner einfügen]')],
    [B('INVEKOS-Schläge Nordtirol'), ' (AMA, CC BY 4.0, Nennung „© Agrarmarkt Austria“): ', PH('[Link zur Originalquelle einfügen]')],
    [B('Realnutzungskarte Südtirol'), ' (CC0): ', L('Geokatalog der Provinz Bozen, Datendienst Uso del suolo', BZ), '; ob ein Download per WFS geht, ist noch offen'],
    [B('CORINE Land Cover 2000 bis 2018'), ' (Vergleich, 2018 als Ersatz für Südtirol): ', PH()],
    [B('GHSL Built-up Surface R2023A'), ' (Vergleich Siedlung): ', L('Copernicus Global Human Settlement Layer', GHSL)],
    [B('World Settlement Footprint'), ' (Vergleich Siedlung): ', L('Marconcini et al. 2021', WSF)],
    [B('Orthofotos Südtirol'), ' (CC0, 1989/90, 1992/97, 1999 und später; Validierung): ', PH()],
    [B('Orthofoto Tirol'), ' (WMS, Validierung): ', PH()],
  ],
  'Literatur': [[PH('[Literatur zur Datenaufbereitung einfügen]')]],
  'Tools und Code': [
    ['Google Earth Engine (Konto mit Google-Cloud-Projekt nötig): ', PH('[Link zum Skript einfügen]')],
    ['Overpass-Abfrage für die Pisten im Gebiet: way["piste:type"="downhill"](46.6,10.45,47.25,11.15);'],
    ['Code-Repository der Gruppe: ', PH()],
  ],
  'Ergebnisse': [
    ['Aufbereitete Satellitenbilder je Stichjahr: ', PH()],
    ['Trainingslabels (fünf Klassen): ', PH()],
    ['Aufteilung Training (70 bis 80 %) und Validierung (20 bis 30 %), räumlich getrennt: ', PH()],
  ],
  'Offene Fragen': [
    ['Ist die Realnutzungskarte Südtirol als WFS herunterladbar? Sonst Ersatz durch CORINE 2018 oder den Copernicus-Grünlandlayer'],
    ['Welche historischen Jahre stecken im kostenlosen WMS „Orthofoto Tirol“?'],
    ['OSM-Pisten sind meist Linien: Welche Breite nehmen wir an?'],
    ['Die Gebietsgrenze schneidet ein anderes Team zu: ', PH('[Link zur Gebietsgrenze einfügen]')],
  ],
 },
 2: {
  'Ziel': 'U-Net-Modelle für Landsat und Sentinel-2 trainieren, validieren und auf alle Stichjahre anwenden.',
  'Datenquellen': [
    ['Bilder und Labels aus Phase 2'],
    ['Validierung: etwa 300 zufällige Punkte je Stichjahr auf Orthofotos, für 1990 und 2000 vor allem in Südtirol'],
    ['Vergleich: GHSL und World Settlement Footprint (Siedlung), CORINE 2000 bis 2018 (Grünland und Wald), Links siehe Phase 2'],
  ],
  'Literatur': [
    [L('Ronneberger et al. (2015): U-Net: Convolutional networks for biomedical image segmentation', 'https://arxiv.org/abs/1505.04597')],
    [PH('[weitere Literatur einfügen]')],
  ],
  'Tools und Code': [
    ['PyTorch, Training auf einem GPU-Rechner der LMU (Zugang wird noch eingerichtet)'],
    ['Beispiele für Segmentation und Land use: ', L('satellite-image-deep-learning', SIDL)],
    ['Notebook bzw. Code: ', PH()],
  ],
  'Ergebnisse': [
    ['Genauigkeit, F1-Score und IoU je Klasse: ', PH()],
    ['Landnutzungskarten 1990, 2000, 2010, 2020 und 2025: ', PH()],
  ],
  'Offene Fragen': [
    ['Wie gut erkennt das Landsat-Modell schmale Pisten bei 30 m? Ein Probelauf für Sölden würde das zeigen.'],
    ['Wann steht die Verbindung zum LMU-Rechner?'],
  ],
 },
 3: {
  'Ziel': 'Landnutzungskarten der Stichjahre vergleichen und Ausbau sowie Nutzungsaufgabe seit 1990 erfassen.',
  'Datenquellen': [['Landnutzungskarten aus Phase 3']],
  'Literatur': [[PH('[Literatur einfügen]')]],
  'Tools und Code': [['Übergangsmatrizen: ', PH()]],
  'Ergebnisse': [
    ['Übergangsmatrizen zwischen den Stichjahren: ', PH()],
    ['Karte Ausbau (Grünland oder naturnahe Fläche zu Piste, Siedlung oder Verkehr): ', PH()],
    ['Karte Nutzungsaufgabe (Verbuschung von Wiesen und Almen): ', PH()],
  ],
  'Offene Fragen': [
    ['Welche bekannten Ausbauten in den Skigebieten (Sölden, Obergurgl-Hochgurgl, Pitztaler und Kaunertaler Gletscher, Schnalstal) nehmen wir zur Plausibilitätsprüfung? ', PH('[Quellen einfügen]')],
  ],
 },
 4: {
  'Ziel': 'Habitatverlust mit einem Score von 0 bis 4 bewerten und die Score-Karte an die Koordination übergeben.',
  'Datenquellen': [['Veränderungskarten aus Phase 4, Copernicus DEM für die Hochlage (Link siehe Phase 2)']],
  'Literatur': [['Begründung der Scores, z. B. Wipf et al. (2005), Sato et al. (2013), Newbold et al. (2015), Links siehe Phase 1'], [PH('[weitere Literatur einfügen]')]],
  'Tools und Code': [['Score-Berechnung: ', PH()]],
  'Ergebnisse': [
    ['Score-Karte 0 bis 4 je 100-m-Zelle: ', PH()],
    ['Übergabe an die Koordination (AP 6.1), Score-Karten aller Gruppen bis 13.01.2027'],
  ],
  'Offene Fragen': [['In welchem Format und Raster übergeben wir die Score-Karte an die Koordination?']],
 },
 5: {
  'Ziel': 'Ergebnisse auf einem wissenschaftlichen Poster aufbereiten.',
  'Datenquellen': [['Karten und Kennzahlen aus Phase 3 bis 5']],
  'Literatur': [[PH('[Literatur fürs Poster einfügen]')]],
  'Tools und Code': [['Postervorlage: ', PH()]],
  'Ergebnisse': [['Poster: ', PH()]],
  'Offene Fragen': [['Termine laut Seminar: Poster A0 am 19.01.2027, Abschluss im Schneefernerhaus am 20. und 21.01.2027. Im Gantt steht M4.5 am 20.01.2027, in der AP-Tabelle 4.6 der 19.01.2027.']],
 },
}

TABNAMES = ['1 Konzept, Antrag', '2 Daten', '3 U-Net', '4 Veränderung', '5 Score', '6 Poster']
for i, (name, dates, ap, ms) in enumerate(PHASES):
    tab(TABNAMES[i])
    h(1, name)
    t(B('Zeitraum: '), dates)
    t(B('Arbeitspaket: '), ap)
    t(B('Meilenstein: '), ms)
    t(B('Ziel: '), CONTENT[i]['Ziel'])
    for sec in SECTIONS:
        h(2, sec)
        for item in CONTENT[i][sec]:
            li(*item)

tab('Abschlussbericht')
h(1, 'Danach: Abschlussbericht')
t('Abgabe am 14.02.2027: etwa 20.000 Zeichen pro Person plus Code-Notebook.')
li('Entwurf: ', PH())
li('Code-Notebook: ', PH())


def u16(s):
    return len(s.encode('utf-16-le')) // 2


def build(P, toc_entries=None, tabId=None):
    """Returns (requests, heading_paragraph_texts). toc_entries: list of (text, headingId) or None."""
    paras = []
    for style, segs, bullet in P:
        if segs == ['{{TOC}}']:
            if toc_entries:
                for txt, tid in toc_entries:
                    paras.append(('NORMAL_TEXT', [('hlink', txt, tid)], True))
            else:
                paras.append(('NORMAL_TEXT', ['(wird ergänzt)'], False))
            continue
        paras.append((style, segs, bullet))
    text = ''
    spans = []  # (start,end,kind,data)
    pstyles = []
    bullets = []
    idx = 1
    for style, segs, bullet in paras:
        pstart = idx
        for s in segs:
            if isinstance(s, str):
                txt = s; kind = None
            else:
                kind = s[0]; txt = s[1]
            a = idx; idx += u16(txt); text += txt
            if kind == 'link': spans.append((a, idx, 'link', s[2]))
            elif kind == 'hlink': spans.append((a, idx, 'hlink', s[2]))
            elif kind == 'b': spans.append((a, idx, 'b', None))
            elif kind == 'ph': spans.append((a, idx, 'ph', None))
        text += '\n'; idx += 1
        pstyles.append((pstart, idx, style))
        if bullet: bullets.append((pstart, idx))
    reqs = [{'insertText': {'location': {'index': 1}, 'text': text}}]
    # reset all to normal first, then styles
    for a, b, style in pstyles:
        if style != 'NORMAL_TEXT':
            reqs.append({'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': b}, 'paragraphStyle': {'namedStyleType': style}, 'fields': 'namedStyleType'}})
    # merge consecutive bullet paragraphs into ranges
    ranges = []
    for a, b in bullets:
        if ranges and ranges[-1][1] == a: ranges[-1][1] = b
        else: ranges.append([a, b])
    for a, b in ranges:
        reqs.append({'createParagraphBullets': {'range': {'startIndex': a, 'endIndex': b}, 'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'}})
    for a, b, kind, data in spans:
        if kind == 'link':
            reqs.append({'updateTextStyle': {'range': {'startIndex': a, 'endIndex': b}, 'textStyle': {'link': {'url': data}}, 'fields': 'link'}})
        elif kind == 'hlink':
            reqs.append({'updateTextStyle': {'range': {'startIndex': a, 'endIndex': b}, 'textStyle': {'link': {'tabId': data}}, 'fields': 'link'}})
        elif kind == 'b':
            reqs.append({'updateTextStyle': {'range': {'startIndex': a, 'endIndex': b}, 'textStyle': {'bold': True}, 'fields': 'bold'}})
        elif kind == 'ph':
            reqs.append({'updateTextStyle': {'range': {'startIndex': a, 'endIndex': b}, 'textStyle': {'backgroundColor': {'color': {'rgbColor': {'red': 1, 'green': 0.95, 'blue': 0.6}}}}, 'fields': 'backgroundColor'}})
    if tabId:
        for r in reqs:
            body = list(r.values())[0]
            if 'location' in body: body['location']['tabId'] = tabId
            if 'range' in body: body['range']['tabId'] = tabId
    return reqs, idx


if __name__ == '__main__':
    # argv[1]: JSON {tabname: tabId}
    ids = json.load(open(sys.argv[1]))
    toc = [(n if n != 'Abschlussbericht' else 'Abschlussbericht (nach dem Projekt)', ids[n]) for n in ORDER if n != 'Überblick']
    out = {}
    for n in ORDER:
        reqs, end = build(TABS[n], toc if n == 'Überblick' else None, ids[n])
        out[n] = reqs
        sys.stderr.write('%s: %d requests, end %d\n' % (n, len(reqs), end))
    json.dump(out, sys.stdout, ensure_ascii=False)
