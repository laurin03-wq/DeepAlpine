"""Fill entries into the layout tables. stepA <read> -> add rows; stepB <read> -> insert texts/links."""
import json, sys
sys.path.insert(0, '/tmp/claude-0/exp')
from layout import TABS, load, u16

L = lambda t, u: ('link', t, u)
V, D = 'Claude', '17.11.2026'
GANTT = '<Google-Link entfernt (öffentliches Repo)>'
DOKU = '<Google-Link entfernt (öffentliches Repo)>'
ANTRAG = '<Google-Link entfernt (öffentliches Repo)>'
KOSTEN = '<Google-Link entfernt (öffentliches Repo)>'
LIT = '<Google-Link entfernt (öffentliches Repo)>'
KI = '<Google-Link entfernt (öffentliches Repo)>'
LAYOUT = '<Google-Link entfernt (öffentliches Repo)>'
SIDL = 'https://github.com/satellite-image-deep-learning'
PLANB = 'https://claude.ai/artifact/BYKLC4tPAHSbDZoVKfFgzZ'
VERW = 'https://claude.ai/artifact/1tm5435MnZFk1Q2ZpcdtcS'
MACHB = 'https://claude.ai/artifact/5W6zP9LLC2pCWKTP4gBKRR'
S2 = 'https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED'
L5 = 'https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LT05_C02_T1_L2'
DEM = 'https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30'
OSM = 'https://www.openstreetmap.org/copyright'
OVERPASS = 'https://overpass-turbo.eu'
GHSL = 'https://human-settlement.emergency.copernicus.eu/ghs_buS2023.php'
WSF = 'https://doi.org/10.1553/giscience2021_01_s33'
BZ = 'https://geonetwork1.civis.bz.it/geonetwork/srv/api/records/p_bz:LandUse'
doi = lambda d: 'https://doi.org/' + d
def dl(d): return [L('doi.org/' + d, doi(d))]
NOLINK = 'Link fehlt noch'

def row(*cells): return list(cells) + [V, D]

FILL = {
 't.0': {
  2: [
   ['Gantt-Diagramm', [L('Vorlage_Arbeitspakete_Gantt', GANTT)], 'AP 4 = Gruppe 4, Phasen und Meilensteine', V, D],
   ['Doku_DL_UMFE', [L('Google Doc', DOKU)], 'Gemeinsame Notizen; unser Tab „Dokumente_Gruppe_4“ mit „3.2 Meilensteinplanung“', V, D],
   ['Projektantrag', [L('Google Doc', ANTRAG)], 'Unser Teil: Kapitel 4 Verwertungsplan, AP-Tabellen 4.1 bis 4.6. Seit 17.11. nichts mehr im Google Doc ändern', V, D],
   ['Layoutvorlage Vorhabenbeschreibung', [L('Google Doc', LAYOUT)], 'Tabellenlayout der Arbeitspakete', V, D],
   ['Kostenkalkulation', [L('Google Sheet', KOSTEN)], 'Personalkosten, unser Blatt „G4“', V, D],
   ['Vorlage_Literatur', [L('Google Sheet', LIT)], 'Alle zitierten Quellen nach APA 7, nur geprüfte Quellen', V, D],
   ['KI-Dokumentation', [L('Google Sheet', KI)], 'Jede Nutzung von Sprachmodellen hier eintragen', V, D],
   ['Projektplan Plan B', [L('Claude-Doc', PLANB)], 'Unser Plan „Habitatverlust durch Landnutzungswandel seit 1990“ (Laurin muss den Link freigeben)', V, D],
   ['satellite-image-deep-learning', [L('GitHub', SIDL)], 'Vom Professor empfohlen, v. a. Repos „techniques“ und „datasets“', V, D],
  ],
  3: [
   ['14.11.2026', 'Thema festgelegt: Plan B „Habitatverlust durch Landnutzungswandel seit 1990“', 'Gruppe 4', V],
   ['laufend', 'Nur kostenlose Daten verwenden', 'Gruppe 4', V],
   ['17.11.2026', 'Antrag: Die Koordination arbeitet lokal in Word weiter, im Google Doc „Projektantrag“ nichts mehr ändern', 'Koordination', V],
   ['22.11.2026', 'Abgabe Projektantrag als Word und PDF per Mail an Dr. Jörges (max. 40 Seiten, Arial 12)', 'Koordination', V],
   ['25.11.2026', 'Verteidigung des Projektantrags', 'alle', V],
   ['01.12.2026', '100 € für das Schneefernerhaus überweisen', 'jede/r', V],
   ['16.12.2026', 'Projekttreffen, 14 bis 15 Uhr', 'alle', V],
   ['13.01.2027', 'Score-Karten aller Gruppen an die Koordination', 'Gruppe 4', V],
   ['19.01.2027', 'Poster A0', 'Gruppe 4', V],
   ['20.–21.01.2027', 'Abschluss im Schneefernerhaus', 'alle', V],
   ['14.02.2027', 'Abschlussbericht (ca. 20.000 Zeichen pro Person plus Code-Notebook)', 'jede/r', V],
  ],
 },
 't.hajtue1cx7tx': {
  1: [
   row('Turner et al. (2003): Remote sensing for biodiversity science and conservation', dl('10.1016/S0169-5347(03)00070-3'), 'Grundlagen Fernerkundung und Biodiversität'),
   row('Rocchini et al. (2016): Satellite remote sensing to monitor species diversity', dl('10.1002/rse2.9'), 'Artenvielfalt per Satellit erfassen'),
   row('Pettorelli et al. (2016): Framing the concept of satellite remote sensing essential biodiversity variables', dl('10.1002/rse2.15'), 'Biodiversitätsvariablen aus Satellitendaten'),
   row('Skidmore et al. (2021): Priority list of biodiversity metrics to observe from space', dl('10.1038/s41559-021-01451-x'), 'Welche Kennzahlen aus dem All messbar sind'),
   row('Newbold et al. (2015): Global effects of land use on local terrestrial biodiversity', dl('10.1038/nature14324'), 'Landnutzung als Treiber von Biodiversitätsverlust'),
   row('Tasser & Tappeiner (2002): Impact of land use changes on mountain vegetation', dl('10.1111/j.1654-109X.2002.tb00547.x'), 'Landnutzungswandel und Almaufgabe im Gebirge'),
   row('Wipf et al. (2005): Effects of ski piste preparation on alpine vegetation', dl('10.1111/j.1365-2664.2005.01011.x'), 'Pisten schädigen alpine Vegetation (Begründung Score)'),
   row('Sato et al. (2013): The effects of winter recreation on alpine and subalpine fauna', dl('10.1371/journal.pone.0064282'), 'Wintersport und Tierwelt (Begründung Score)'),
   row('Pauli et al. (2012): Recent plant diversity changes on Europe’s mountain summits', dl('10.1126/science.1219033'), 'Klimawandel auf Gipfeln'),
   row('Dullinger et al. (2012): Extinction debt of high-mountain plants under twenty-first-century climate change', dl('10.1038/nclimate1514'), 'Klimawandel in der alpinen Stufe'),
   row('Steinbauer et al. (2018): Accelerated increase in plant species richness on mountain summits', dl('10.1038/s41586-018-0005-6'), 'Artenzunahme auf Gipfeln'),
   row('Rumpf et al. (2018): Range dynamics of mountain plants decrease with elevation', dl('10.1073/pnas.1713936115'), 'Verschiebung von Bergpflanzen nach oben'),
   row('Rahbek et al. (2019), Science', dl('10.1126/science.aax0149'), 'Biodiversität in Gebirgen, Überblick'),
  ],
  3: [
   row('Projektantrag: Kapitel 4 Verwertungsplan und AP-Tabellen 4.1 bis 4.6', [L('Google Doc', ANTRAG)], 'Eingetragen am 15.11.; Koordination arbeitet seit 17.11. lokal in Word weiter'),
   row('Meilensteinplanung (Tab „3.2 Meilensteinplanung“)', [L('Doku_DL_UMFE', DOKU)], '6 Arbeitspakete, passend zum Gantt'),
   row('Verwertungsplan Plan B', [L('Claude-Doc', VERW)], 'Entwurf vom 15.11. (Laurin muss den Link freigeben)'),
   row('Machbarkeit und Datenlage', [L('Claude-Doc', MACHB)], 'Alle Daten kostenlos verfügbar, geprüft am 15.11. (Laurin muss den Link freigeben)'),
  ],
 },
 't.5rer994ems0f': {
  0: [
   row('Sentinel-2 Level-2A (harmonisiert)', [L('Earth Engine Katalog', S2)], '2020 und 2025, 10 m, kostenlos'),
   row('Landsat 5 Level 2, Collection 2, Tier 1', [L('Earth Engine Katalog', L5)], '1990, 2000 und 2010, 30 m, kostenlos'),
   row('Landsat 8 und 9', NOLINK, 'Training des Landsat-Modells auf heutigen Bildern'),
   row('Copernicus DEM GLO-30', [L('Earth Engine Katalog', DEM)], 'Hochlage (Annahme ab 2.200 m); im Katalog am 17.11. als „deprecated“ markiert'),
   row('OpenStreetMap', [L('Lizenz', OSM), ', ', L('overpass turbo', OVERPASS)], 'Pisten, Lifte, Gebäude, Straßen; ODbL, Nennung nötig'),
   row('Unser OSM-Export vom 15.11.2026', 'Datei liegt bei Laurin', 'OSM_Pisten_Lifte_Skigebiete_2026-11-15.geojson: 1.592 Pisten-Linien, 326 Flächen, 469 Lifte, alle 5 Skigebiete'),
   row('INVEKOS-Schläge Nordtirol (AMA)', NOLINK, 'Grünland; CC BY 4.0, Nennung „© Agrarmarkt Austria“'),
   row('Realnutzungskarte Südtirol', [L('Geokatalog Provinz Bozen', BZ)], 'CC0; ob ein Download per WFS geht, ist offen'),
   row('CORINE Land Cover 2000 bis 2018', NOLINK, 'Nur Vergleich; 2018 als Ersatz für Südtirol'),
   row('GHSL Built-up Surface R2023A', [L('Copernicus GHSL', GHSL)], 'Vergleich Siedlung'),
   row('World Settlement Footprint', [L('Marconcini et al. 2021', WSF)], 'Vergleich Siedlung; Quelle erst teilweise geprüft'),
   row('Orthofotos Südtirol', NOLINK, 'CC0, 1989/90, 1992/97, 1999 und später; Validierung'),
   row('Orthofoto Tirol (WMS)', NOLINK, 'Validierung; welche Jahre kostenlos sind, ist offen'),
  ],
  2: [
   row('overpass turbo', [L('overpass-turbo.eu', OVERPASS)], 'Pisten-Abfrage: way["piste:type"="downhill"](46.6,10.45,47.25,11.15);'),
   row('Google Earth Engine', NOLINK, 'Zugriff auf Sentinel-2 und Landsat; Konto mit Google-Cloud-Projekt nötig'),
  ],
  4: [
   row('Ist die Realnutzungskarte Südtirol per WFS herunterladbar? Sonst Ersatz durch CORINE 2018 oder den Copernicus-Grünlandlayer', '', 'nein'),
   row('Welche historischen Jahre stecken im kostenlosen WMS „Orthofoto Tirol“?', '', 'nein'),
   row('OSM-Pisten sind meist Linien: Welche Breite nehmen wir an?', '', 'nein'),
   row('Zitierfähige Originalquelle für die INVEKOS-Daten (AMA bzw. data.gv.at) fehlt', '', 'nein'),
   row('Die Gebietsgrenze schneidet ein anderes Team zu: Welche Grenze nehmen wir?', '', 'nein'),
  ],
 },
 't.7crdja9znheu': {
  1: [row('Ronneberger et al. (2015): U-Net: Convolutional networks for biomedical image segmentation', [L('arXiv:1505.04597', 'https://arxiv.org/abs/1505.04597')], 'Grundlage der U-Net-Architektur')],
  2: [
   row('satellite-image-deep-learning', [L('GitHub', SIDL)], 'Beispiele für Segmentation, Land use und Change detection'),
   row('PyTorch auf dem LMU-Rechner', NOLINK, 'Training auf GPU; Zugang wird noch eingerichtet'),
  ],
  4: [
   row('Wie gut erkennt das Landsat-Modell schmale Pisten bei 30 m? Ein Probelauf für Sölden würde das zeigen.', '', 'nein'),
   row('Wann steht die Verbindung zum LMU-Rechner?', '', 'nein'),
  ],
 },
 't.f7e3cggivi35': {
  4: [row('Welche bekannten Ausbauten in den Skigebieten (Sölden, Obergurgl-Hochgurgl, Pitztaler und Kaunertaler Gletscher, Schnalstal) nehmen wir zur Plausibilitätsprüfung?', '', 'nein')],
 },
 't.od2e8ibziulw': {
  4: [
   row('Sind die Annahmen „Störungspuffer 100 m“ und „Hochlage ab 2.200 m“ endgültig?', '', 'nein'),
   row('In welchem Format und Raster übergeben wir die Score-Karte an die Koordination?', '', 'nein'),
  ],
 },
 't.168jzseqy0xg': {
  4: [row('Poster-Termin: Im Gantt steht M4.5 am 20.01.2027, in der AP-Tabelle 4.6 der 19.01.2027. Welches Datum gilt?', '', 'nein')],
 },
 't.k4osvpf1ur4d': {
  0: [
   ['Abschlussbericht (ca. 20.000 Zeichen pro Person)', '', 'jede/r', 'offen', D],
   ['Code-Notebook', '', 'Gruppe 4', 'offen', D],
  ],
 },
}

def tables(bodies, tid):
    return [el for el in bodies[tid] if 'table' in el]

def stepA(fn):
    bodies = load(fn); reqs = []
    for tid, _ in TABS:
        tbs = tables(bodies, tid)
        for ti in sorted(FILL.get(tid, {}), reverse=True):
            el = tbs[ti]; nrows = len(el['table']['tableRows'])
            extra = len(FILL[tid][ti]) - (nrows - 1)
            for _ in range(max(0, extra)):
                reqs.append({'insertTableRow': {'tableCellLocation': {'tableStartLocation': {'index': el['startIndex'], 'tabId': tid}, 'rowIndex': nrows - 1, 'columnIndex': 0}, 'insertBelow': True}})
    return reqs

def segs(cell):
    if isinstance(cell, str): return [cell] if cell else []
    return cell

def stepB(fn):
    bodies = load(fn); reqs = []
    for tid, _ in TABS:
        tbs = tables(bodies, tid); ops = []
        for ti, entries in FILL.get(tid, {}).items():
            rows = tbs[ti]['table']['tableRows']
            assert len(rows) - 1 >= len(entries), (tid, ti)
            for r, ent in enumerate(entries, start=1):
                cells = rows[r]['tableCells']
                assert len(cells) == len(ent), (tid, ti, ent)
                for c, val in enumerate(ent):
                    s = segs(val)
                    if s: ops.append((cells[c]['content'][0]['startIndex'], s))
        for pos, s in sorted(ops, key=lambda x: x[0], reverse=True):
            text = ''.join(x if isinstance(x, str) else x[1] for x in s)
            reqs.append({'insertText': {'location': {'index': pos, 'tabId': tid}, 'text': text}})
            off = pos
            for x in s:
                t = x if isinstance(x, str) else x[1]
                if not isinstance(x, str) and x[0] == 'link':
                    reqs.append({'updateTextStyle': {'range': {'startIndex': off, 'endIndex': off + u16(t), 'tabId': tid}, 'textStyle': {'link': {'url': x[2]}}, 'fields': 'link'}})
                off += u16(t)
    return reqs

if __name__ == '__main__':
    r = {'stepA': stepA, 'stepB': stepB}[sys.argv[1]](sys.argv[2])
    sys.stderr.write('%d requests\n' % len(r))
    print(json.dumps(r, ensure_ascii=True, separators=(',', ':')))
