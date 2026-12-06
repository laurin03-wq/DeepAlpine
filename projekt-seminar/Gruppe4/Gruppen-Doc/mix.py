"""Mixed layout (text + few tables) for 'Arbeitsplatz Gruppe 4'. step1/step2/step3 <readfile>"""
import json, sys
sys.path.insert(0, '/tmp/claude-0/exp')
from layout import TABS, load, u16
import fill as F
L, B = (lambda t, u: ('link', t, u)), (lambda t: ('b', t))
N, D = 'Laurin', '17.11.2026'
SIG = ' (Laurin, 17.11.)'
NOLINK = 'Link fehlt noch'
dl = F.dl

SAM_HDR = ['Art', 'Titel', 'Link', 'Notiz', 'Von', 'Datum']
SAM_W = [50, 110, 90, 96, 45, 60]
def S(art, titel, link, notiz): return [art, titel, link, notiz, N, D]
def sammel(rows): return ('table', (SAM_HDR, SAM_W, rows or None, 3))

INTRO_SAMMEL = ('p', ['Links, Daten, Literatur und Code dieser Phase kommen in die Tabelle (Art: Daten, Literatur, Tool oder Ergebnis). Offene Fragen und Notizen einfach als Stichpunkt mit Name und Datum ergänzen.'])

def phase_head(name, dates, ap, ms):
    return [('h1', [name]), ('p', [B('Zeitraum: '), dates]), ('p', [B('Arbeitspaket: '), ap]), ('p', [B('Meilenstein: '), ms])]

def bl(items): return [('li', it if isinstance(it, list) else [it]) for it in items]

def tab_blocks(i):
    X = []
    if i == 0:
        X += [('title', ['Arbeitsplatz Gruppe 4']), ('sub', ['Landnutzung · Projekt DeepAlpine · Laurin, Hanyu, Ben']),
              ('h1', ['Worum es geht']),
              ('p', ['Wir untersuchen, wie viel Lebensraum in den Ötztaler Alpen seit 1990 durch Landnutzungswandel verloren gegangen ist. Unser Ergebnis ist eine Score-Karte (0 bis 4), die in die gemeinsame Vulnerabilitätskarte von DeepAlpine einfließt.']),
              ]
        X += bl([[B('Methode: '), 'U-Net-Klassifikation mit fünf Klassen (Skipiste und Planierfläche, Siedlung und Verkehr, Grünland, Wald und Gebüsch, Sonstiges).'],
                 [B('Stichjahre: '), '1990, 2000 und 2010 mit Landsat, 2020 und 2025 mit Sentinel-2.'],
                 [B('Bewertung: '), 'Veränderung zwischen den Stichjahren, daraus ein Score je 100-m-Zelle, mit Zuschlag in der Hochlage.'],
                 [B('Grundregel: '), 'nur kostenlose Daten.']])
        X += [('h1', ['Ablauf in sechs Phasen']),
              ('p', ['Jede Phase aus dem Gantt-Diagramm hat einen eigenen Tab in der Seitenleiste links. Dort stehen kurz Ziel und Ablauf, darunter eine Sammeltabelle und die offenen Fragen.'])]
        X += bl([[B('1 Konzept, Antrag'), ' (01.11. bis 22.11.2026): Thema, Plan und unser Teil des Projektantrags'],
                 [B('2 Daten'), ' (23.11. bis 06.12.2026): Satellitenbilder und Trainingsdaten, M4.1 Datensatz bereit'],
                 [B('3 U-Net'), ' (07.12.2026 bis 03.01.2027): Modell trainieren und prüfen, M4.2 U-Net validiert'],
                 [B('4 Veränderung'), ' (04.01. bis 10.01.2027): Landnutzungswandel seit 1990, M4.3 Veränderung berechnet'],
                 [B('5 Score'), ' (11.01. bis 13.01.2027): Score-Karte an die Koordination, M4.4 Score-Karte geliefert'],
                 [B('6 Poster'), ' (14.01. bis 20.01.2027): Poster für den Abschluss, M4.5 Poster fertig']])
        X += [('h1', ['So arbeiten wir mit dem Dokument']),
              ('p', ['Neue Einträge als neue Tabellenzeile anlegen (Rechtsklick > Zeile unten einfügen). In „Von“ steht euer Name, alternativ tippt ihr @ und den Namen für einen Personen-Chip. Stichpunkte bitte mit (Name, Datum) abschließen. Wer was geändert hat, zeigt außerdem Datei > Versionsverlauf.']),
              ('h1', ['Team']),
              ('table', (['Name', 'Zuständig für'], [150, 301], [['Laurin', 'Koordination Gruppe 4'], ['Hanyu', ''], ['Ben', '']], 0)),
              ('h1', ['Wichtige Links']),
              ('table', (['Dokument', 'Link', 'Wofür', 'Von', 'Datum'], [105, 90, 151, 45, 60], [r[:3] + [N, D] for r in F.FILL['t.0'][2]], 0)),
              ('h1', ['Termine und Absprachen'])]
        X += bl([[B(r[0] + ': '), r[1]] for r in F.FILL['t.0'][3]])
    elif i == 1:
        X += phase_head('Phase 1: Konzept, Antrag', '01.11.2026 bis 22.11.2026', 'AP 4.1 Konzeptentwicklung und Antragstellung', 'Abgabe des Projektantrags am 22.11.2026')
        X += [('h2', ['Ziel und Ablauf']),
              ('p', ['Wir legen fest, was Gruppe 4 untersucht, prüfen die Datenlage und schreiben unseren Teil des Projektantrags.'])]
        X += bl(['Thema festgelegt am 14.11.: Plan B „Habitatverlust durch Landnutzungswandel seit 1990“',
                 'Datenlage geprüft am 15.11.: alle nötigen Daten sind kostenlos verfügbar',
                 'Unser Antragsteil (Kapitel 4 Verwertungsplan, AP-Tabellen 4.1 bis 4.6) ist eingetragen',
                 'Die Koordination stellt den Antrag lokal in Word fertig; Abgabe 22.11., Verteidigung 25.11.'])
        X += [('h2', ['Sammlung']), INTRO_SAMMEL,
              sammel([S('Ergebnis', r[0], r[1], r[2]) for r in F.FILL['t.hajtue1cx7tx'][3]] +
                     [S('Literatur', r[0], r[1], r[2]) for r in F.FILL['t.hajtue1cx7tx'][1]]),
              ('h2', ['Offene Fragen'])]
        X += bl(['Noch keine.'])
    elif i == 2:
        X += phase_head('Phase 2: Daten', '23.11.2026 bis 06.12.2026', 'AP 4.2 Datenerhebung', 'M4.1 Datensatz bereit (06.12.2026)')
        X += [('h2', ['Ziel und Ablauf']),
              ('p', ['Wir beschaffen die Satellitenbilder für alle Stichjahre und erstellen daraus Trainingsdaten für die fünf Klassen.'])]
        X += bl(['Bilder in Google Earth Engine laden: Landsat 5 für 1990, 2000 und 2010, Sentinel-2 für 2020 und 2025, Landsat 8/9 von heute für das Training',
                 'Labels erstellen: Pisten, Gebäude und Straßen aus OpenStreetMap, Grünland aus INVEKOS (Nordtirol) und der Realnutzungskarte (Südtirol)',
                 'Daten räumlich getrennt aufteilen: 70 bis 80 % Training, 20 bis 30 % Validierung'])
        rows = [S('Daten', r[0], r[1], r[2]) for r in F.FILL['t.5rer994ems0f'][0]] + [S('Tool', r[0], r[1], r[2]) for r in F.FILL['t.5rer994ems0f'][2]]
        X += [('h2', ['Sammlung']), INTRO_SAMMEL, sammel(rows), ('h2', ['Offene Fragen'])]
        X += bl([r[0] + SIG for r in F.FILL['t.5rer994ems0f'][4]])
    elif i == 3:
        X += phase_head('Phase 3: U-Net', '07.12.2026 bis 03.01.2027', 'AP 4.3 Landnutzungsklassifikation', 'M4.2 U-Net validiert (03.01.2027)')
        X += [('h2', ['Ziel und Ablauf']),
              ('p', ['Wir trainieren U-Net-Modelle, prüfen ihre Genauigkeit und erzeugen Landnutzungskarten für alle fünf Stichjahre.'])]
        X += bl(['Je ein Modell für Landsat (30 m) und Sentinel-2 (10 m), Training mit PyTorch auf dem LMU-Rechner',
                 'Validierung mit etwa 300 Zufallspunkten je Stichjahr auf Orthofotos, für 1990 und 2000 vor allem in Südtirol',
                 'Vergleich mit GHSL und World Settlement Footprint (Siedlung) sowie CORINE (Grünland und Wald)',
                 'Kennzahlen je Klasse: Genauigkeit, F1-Score und IoU'])
        rows = [S('Literatur', r[0], r[1], r[2]) for r in F.FILL['t.7crdja9znheu'][1]] + [S('Tool', r[0], r[1], r[2]) for r in F.FILL['t.7crdja9znheu'][2]]
        X += [('h2', ['Sammlung']), INTRO_SAMMEL, sammel(rows), ('h2', ['Offene Fragen'])]
        X += bl([r[0] + SIG for r in F.FILL['t.7crdja9znheu'][4]])
    elif i == 4:
        X += phase_head('Phase 4: Veränderung', '04.01.2027 bis 10.01.2027', 'AP 4.4 Analyse des Landnutzungswandels', 'M4.3 Veränderung berechnet (10.01.2027)')
        X += [('h2', ['Ziel und Ablauf']),
              ('p', ['Wir vergleichen die Landnutzungskarten der Stichjahre und erfassen, wo seit 1990 ausgebaut oder die Nutzung aufgegeben wurde.'])]
        X += bl(['Übergangsmatrizen zwischen den Stichjahren berechnen',
                 'Karte Ausbau: Grünland oder naturnahe Fläche wird zu Piste, Siedlung oder Verkehr',
                 'Karte Nutzungsaufgabe: Wiesen und Almen verbuschen',
                 'Plausibilität an bekannten Ausbauten in den Skigebieten prüfen'])
        X += [('h2', ['Sammlung']), INTRO_SAMMEL, sammel(None), ('h2', ['Offene Fragen'])]
        X += bl([r[0] + SIG for r in F.FILL['t.f7e3cggivi35'][4]])
    elif i == 5:
        X += phase_head('Phase 5: Score', '11.01.2027 bis 13.01.2027', 'AP 4.5 Vulnerabilitätsbewertung', 'M4.4 Score-Karte geliefert (13.01.2027)')
        X += [('h2', ['Ziel und Ablauf']),
              ('p', ['Aus den Veränderungskarten wird der Habitatverlust als Score von 0 bis 4 bewertet und an die Koordination übergeben.'])]
        X += bl(['Score je 100-m-Zelle aus Ausbau und Nutzungsaufgabe, mit Störungspuffer um Pisten und Siedlungen',
                 'Ein Punkt Zuschlag in der Hochlage, höchstens 4',
                 'Begründung der Scores mit der Literatur aus Phase 1 (z. B. Wipf et al. 2005, Sato et al. 2013, Newbold et al. 2015)',
                 'Übergabe an die Koordination bis 13.01.2027'])
        X += [('h2', ['Sammlung']), INTRO_SAMMEL, sammel(None), ('h2', ['Offene Fragen'])]
        X += bl([r[0] + SIG for r in F.FILL['t.od2e8ibziulw'][4]])
    elif i == 6:
        X += phase_head('Phase 6: Poster', '14.01.2027 bis 20.01.2027', 'AP 4.6 Wissenschaftliches Poster', 'M4.5 Poster fertig (20.01.2027)')
        X += [('h2', ['Ziel und Ablauf']),
              ('p', ['Wir bereiten unsere Ergebnisse auf einem wissenschaftlichen Poster auf.'])]
        X += bl(['Poster im Format A0 bis 19.01.2027', 'Vorstellung beim Abschluss im Schneefernerhaus am 20. und 21.01.2027'])
        X += [('h2', ['Sammlung']), INTRO_SAMMEL, sammel(None), ('h2', ['Offene Fragen'])]
        X += bl([r[0] + SIG for r in F.FILL['t.168jzseqy0xg'][4]])
    else:
        X += [('h1', ['Abschlussbericht']),
              ('p', ['Abgabe am 14.02.2027: etwa 20.000 Zeichen pro Person plus Code-Notebook.']),
              ('table', (['Teil', 'Link', 'Verantwortlich', 'Stand', 'Datum'], [140, 90, 101, 60, 60], [['Abschlussbericht (je Person)', '', 'jede/r', 'offen', D], ['Code-Notebook', '', 'Gruppe 4', 'offen', D]], 0))]
    return X

STYLE = {'h1': 'HEADING_1', 'h2': 'HEADING_2', 'p': 'NORMAL_TEXT', 'li': 'NORMAL_TEXT', 'title': 'TITLE', 'sub': 'SUBTITLE'}
def segtext(x): return x if isinstance(x, str) else x[1]

def step1(fn):
    bodies = load(fn); reqs = []
    for i, (tid, _) in enumerate(TABS):
        end = bodies[tid][-1]['endIndex']
        if end > 2:
            reqs.append({'deleteContentRange': {'range': {'startIndex': 1, 'endIndex': end - 1, 'tabId': tid}}})
        text = ''; idx = 1; k = 0; paras = []; spans = []
        for kind, val in tab_blocks(i):
            a = idx
            if kind == 'table':
                s = '§T%d§' % k; k += 1; text += s; idx += u16(s); kind = 'p'
            else:
                for x in val:
                    t = segtext(x)
                    if not isinstance(x, str): spans.append((idx, idx + u16(t), x))
                    text += t; idx += u16(t)
            text += '\n'; idx += 1
            paras.append((a, idx, kind))
        reqs.append({'insertText': {'location': {'index': 1, 'tabId': tid}, 'text': text}})
        reqs.append({'deleteParagraphBullets': {'range': {'startIndex': 1, 'endIndex': idx, 'tabId': tid}}})
        reqs.append({'updateTextStyle': {'range': {'startIndex': 1, 'endIndex': idx, 'tabId': tid}, 'textStyle': {}, 'fields': 'bold,italic,link,backgroundColor,underline,foregroundColor'}})
        # merge consecutive same-style paragraphs
        runs = []
        for a, b, kind in paras:
            st = STYLE[kind]
            if runs and runs[-1][2] == st and runs[-1][1] == a: runs[-1][1] = b
            else: runs.append([a, b, st])
        for a, b, st in runs:
            reqs.append({'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': b, 'tabId': tid}, 'paragraphStyle': {'namedStyleType': st}, 'fields': 'namedStyleType'}})
        lis = []
        for a, b, kind in paras:
            if kind == 'li':
                if lis and lis[-1][1] == a: lis[-1][1] = b
                else: lis.append([a, b])
        for a, b in lis:
            reqs.append({'createParagraphBullets': {'range': {'startIndex': a, 'endIndex': b, 'tabId': tid}, 'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'}})
        for a, b, x in spans:
            if x[0] == 'b':
                reqs.append({'updateTextStyle': {'range': {'startIndex': a, 'endIndex': b, 'tabId': tid}, 'textStyle': {'bold': True}, 'fields': 'bold'}})
            else:
                reqs.append({'updateTextStyle': {'range': {'startIndex': a, 'endIndex': b, 'tabId': tid}, 'textStyle': {'link': {'url': x[2]}}, 'fields': 'link'}})
    return reqs

def specs(i): return [v for k, v in tab_blocks(i) if k == 'table']

def para_text(el): return ''.join(e.get('textRun', {}).get('content', '') for e in el['paragraph']['elements'])

def step2(fn):
    bodies = load(fn); reqs = []
    for i, (tid, _) in enumerate(TABS):
        sp = specs(i); marks = []
        for el in bodies[tid]:
            if 'paragraph' in el:
                t = para_text(el)
                if t.startswith('§T'):
                    marks.append((el['startIndex'], el['endIndex'], int(t[2:t.index('§', 1)])))
        assert len(marks) == len(sp), (tid, len(marks), len(sp))
        for a, b, n in sorted(marks, reverse=True):
            hdr, wid, pre, extra = sp[n]
            reqs.append({'deleteContentRange': {'range': {'startIndex': a, 'endIndex': b - 1, 'tabId': tid}}})
            reqs.append({'insertTable': {'rows': 1 + (len(pre) if pre else extra), 'columns': len(hdr), 'location': {'index': a, 'tabId': tid}}})
    return reqs

def step3(fn):
    bodies = load(fn); reqs = []
    for i, (tid, _) in enumerate(TABS):
        sp = specs(i); tables = [el for el in bodies[tid] if 'table' in el]
        assert len(tables) == len(sp), (tid, len(tables), len(sp))
        ops = []
        for el, (hdr, wid, pre, extra) in zip(tables, sp):
            ts = el['startIndex']; groups = {}
            for c, w in enumerate(wid): groups.setdefault(w, []).append(c)
            for w, cols in groups.items():
                reqs.append({'updateTableColumnProperties': {'tableStartLocation': {'index': ts, 'tabId': tid}, 'columnIndices': cols, 'tableColumnProperties': {'widthType': 'FIXED_WIDTH', 'width': {'magnitude': w, 'unit': 'PT'}}, 'fields': 'widthType,width'}})
            reqs.append({'updateTableCellStyle': {'tableRange': {'tableCellLocation': {'tableStartLocation': {'index': ts, 'tabId': tid}, 'rowIndex': 0, 'columnIndex': 0}, 'rowSpan': 1, 'columnSpan': len(hdr)}, 'tableCellStyle': {'backgroundColor': {'color': {'rgbColor': {'red': 0.851, 'green': 0.918, 'blue': 0.827}}}}, 'fields': 'backgroundColor'}})
            rows = el['table']['tableRows']
            for r, row in enumerate(rows):
                vals = [[B(h)] for h in hdr] if r == 0 else ([F.segs(v) for v in pre[r - 1]] if pre else [[]] * len(hdr))
                for c, cell in enumerate(row['tableCells']):
                    if vals[c]: ops.append((cell['content'][0]['startIndex'], vals[c]))
        for pos, s in sorted(ops, key=lambda x: x[0], reverse=True):
            reqs.append({'insertText': {'location': {'index': pos, 'tabId': tid}, 'text': ''.join(segtext(x) for x in s)}})
            off = pos
            for x in s:
                t = segtext(x)
                if not isinstance(x, str):
                    if x[0] == 'link':
                        reqs.append({'updateTextStyle': {'range': {'startIndex': off, 'endIndex': off + u16(t), 'tabId': tid}, 'textStyle': {'link': {'url': x[2]}}, 'fields': 'link'}})
                    else:
                        reqs.append({'updateTextStyle': {'range': {'startIndex': off, 'endIndex': off + u16(t), 'tabId': tid}, 'textStyle': {'bold': True}, 'fields': 'bold'}})
                off += u16(t)
    return reqs

if __name__ == '__main__':
    r = {'step1': step1, 'step2': step2, 'step3': step3}[sys.argv[1]](sys.argv[2])
    sys.stderr.write('%d requests\n' % len(r))
    print(json.dumps(r, ensure_ascii=False, separators=(',', ':')))
