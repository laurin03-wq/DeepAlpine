"""Layout builder for 'Arbeitsplatz Gruppe 4'.
step1 <readfile>  -> requests: clear tabs, insert skeleton with table markers
step2 <readfile>  -> requests: replace markers by empty tables
step3 <readfile>  -> requests: fill header cells / prefilled cells, styles, widths
"""
import json, sys

TABS = [
    ('t.0', 'Überblick'), ('t.hajtue1cx7tx', '1 Konzept, Antrag'), ('t.5rer994ems0f', '2 Daten'),
    ('t.7crdja9znheu', '3 U-Net'), ('t.f7e3cggivi35', '4 Veränderung'), ('t.od2e8ibziulw', '5 Score'),
    ('t.168jzseqy0xg', '6 Poster'), ('t.k4osvpf1ur4d', 'Abschlussbericht')]

PHASES = [
    ('Phase 1: Konzept, Antrag', '01.11.2026 bis 22.11.2026', 'Abgabe des Projektantrags (22.11.2026, laut AP-Tabelle)'),
    ('Phase 2: Daten', '23.11.2026 bis 06.12.2026', 'M4.1 Datensatz bereit (06.12.2026)'),
    ('Phase 3: U-Net', '07.12.2026 bis 03.01.2027', 'M4.2 U-Net validiert (03.01.2027)'),
    ('Phase 4: Veränderung', '04.01.2027 bis 10.01.2027', 'M4.3 Veränderung berechnet (10.01.2027)'),
    ('Phase 5: Score', '11.01.2027 bis 13.01.2027', 'M4.4 Score-Karte geliefert (13.01.2027)'),
    ('Phase 6: Poster', '14.01.2027 bis 20.01.2027', 'M4.5 Poster fertig (20.01.2027)'),
]

W = 451  # usable width in pt
# table specs: (header list, widths, nrows incl header, prefill rows (list of lists) or None)
SECTION_TABLES = [
    ('Datenquellen', ['Datensatz', 'Link', 'Notiz (Lizenz, Zeitraum, Auflösung)', 'Von', 'Datum'], [110, 110, 110, 60, 60]),
    ('Literatur', ['Quelle (Autor, Jahr, Titel)', 'Link / DOI', 'Notiz (wofür relevant)', 'Von', 'Datum'], [110, 110, 110, 60, 60]),
    ('Tools und Code', ['Tool / Skript', 'Link', 'Notiz', 'Von', 'Datum'], [110, 110, 110, 60, 60]),
    ('Ergebnisse', ['Ergebnis', 'Link', 'Stand / Notiz', 'Von', 'Datum'], [110, 110, 110, 60, 60]),
    ('Offene Fragen', ['Frage', 'Antwort / Entscheidung', 'Erledigt?', 'Von', 'Datum'], [110, 110, 110, 60, 60]),
]
EMPTY_ROWS = 3

# Per tab: list of blocks: ('h1'|'h2'|'p'|'title'|'sub', text) or ('table', spec)
def tab_blocks(i):
    B = []
    if i == 0:
        B += [('title', 'Arbeitsplatz Gruppe 4'),
              ('sub', 'Landnutzung · Projekt DeepAlpine'),
              ('h1', 'So funktioniert dieses Dokument'),
              ('p', 'Jede Phase aus dem Gantt-Diagramm hat einen eigenen Tab (links in der Seitenleiste). In jedem Phasen-Tab gibt es dieselben Tabellen: Datenquellen, Literatur, Tools und Code, Ergebnisse und Offene Fragen.'),
              ('p', 'Neue Einträge bitte als neue Tabellenzeile anlegen (Rechtsklick in die Tabelle > Zeile unten einfügen). In der Spalte „Von“ tragt ihr euer Kürzel ein oder tippt @ und euren Namen, dann erscheint ein Personen-Chip. In die Spalte „Datum“ das Datum des Eintrags.'),
              ('h1', 'Team'),
              ('table', (['Name', 'Kürzel', 'Zuständig für'], [150, 90, 211], [['Laurin', '', ''], ['Hanyu', '', ''], ['Ben', '', '']], 0)),
              ('h1', 'Phasen und Meilensteine'),
              ('table', (['Phase (Tab)', 'Zeitraum', 'Meilenstein', 'Status'], [110, 120, 156, 65], [[p[0], p[1], p[2], ''] for p in PHASES], 0)),
              ('h1', 'Wichtige Links'),
              ('table', (['Dokument / Seite', 'Link', 'Wofür', 'Von', 'Datum'], [110, 110, 110, 60, 60], None, EMPTY_ROWS)),
              ('h1', 'Absprachen und Termine'),
              ('table', (['Datum', 'Absprache / Termin', 'Wer', 'Von'], [60, 230, 100, 60], None, EMPTY_ROWS)),
              ]
    elif i <= 6:
        name, dates, ms = PHASES[i - 1]
        B += [('h1', name), ('p', 'Zeitraum: %s · Meilenstein: %s' % (dates, ms))]
        for sec, hdr, wid in SECTION_TABLES:
            B += [('h2', sec), ('table', (hdr, wid, None, EMPTY_ROWS))]
    else:
        B += [('h1', 'Abschlussbericht'),
              ('table', (['Teil / Kapitel', 'Link', 'Verantwortlich', 'Stand', 'Datum'], [110, 110, 110, 60, 60], None, EMPTY_ROWS))]
    return B

STYLE = {'h1': 'HEADING_1', 'h2': 'HEADING_2', 'p': 'NORMAL_TEXT', 'title': 'TITLE', 'sub': 'SUBTITLE'}

def u16(s):
    return len(s.encode('utf-16-le')) // 2

def load(fn):
    d = json.load(open(fn))['content']
    return {t['tabProperties']['tabId']: t['documentTab']['body']['content'] for t in d['tabs']}

def step1(fn):
    bodies = load(fn)
    reqs = []
    for i, (tid, _) in enumerate(TABS):
        end = bodies[tid][-1]['endIndex']
        if end > 2:
            reqs.append({'deleteContentRange': {'range': {'startIndex': 1, 'endIndex': end - 1, 'tabId': tid}}})
        text = ''; spans = []; idx = 1; k = 0
        for kind, val in tab_blocks(i):
            if kind == 'table':
                s = '§T%d§' % k; k += 1; st = 'NORMAL_TEXT'
            else:
                s = val; st = STYLE[kind]
            a = idx; text += s + '\n'; idx += u16(s) + 1
            spans.append((a, idx, st))
        reqs.append({'insertText': {'location': {'index': 1, 'tabId': tid}, 'text': text}})
        reqs.append({'deleteParagraphBullets': {'range': {'startIndex': 1, 'endIndex': idx, 'tabId': tid}}})
        reqs.append({'updateTextStyle': {'range': {'startIndex': 1, 'endIndex': idx, 'tabId': tid}, 'textStyle': {}, 'fields': 'bold,italic,link,backgroundColor,underline,foregroundColor'}})
        for a, b, st in spans:
            reqs.append({'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': b, 'tabId': tid}, 'paragraphStyle': {'namedStyleType': st}, 'fields': 'namedStyleType'}})
    return reqs

def para_text(el):
    return ''.join(e.get('textRun', {}).get('content', '') for e in el['paragraph']['elements'])

def step2(fn):
    bodies = load(fn)
    reqs = []
    for i, (tid, _) in enumerate(TABS):
        specs = [v for k, v in tab_blocks(i) if k == 'table']
        marks = []
        for el in bodies[tid]:
            if 'paragraph' in el:
                t = para_text(el)
                if t.startswith('§T'):
                    n = int(t[2:t.index('§', 1)])
                    marks.append((el['startIndex'], el['endIndex'], n))
        for a, b, n in sorted(marks, reverse=True):
            hdr, wid, pre, extra = specs[n]
            rows = 1 + (len(pre) if pre else extra)
            reqs.append({'deleteContentRange': {'range': {'startIndex': a, 'endIndex': b - 1, 'tabId': tid}}})
            reqs.append({'insertTable': {'rows': rows, 'columns': len(hdr), 'location': {'index': a, 'tabId': tid}}})
    return reqs

def step3(fn):
    bodies = load(fn)
    reqs = []
    for i, (tid, _) in enumerate(TABS):
        specs = [v for k, v in tab_blocks(i) if k == 'table']
        tables = [el for el in bodies[tid] if 'table' in el]
        assert len(tables) == len(specs), (tid, len(tables), len(specs))
        ops = []  # (pos, kind, payload)
        for el, (hdr, wid, pre, extra) in zip(tables, specs):
            ts = el['startIndex']
            groups = {}
            for c, w in enumerate(wid):
                groups.setdefault(w, []).append(c)
            for w, cols in groups.items():
                reqs.append({'updateTableColumnProperties': {'tableStartLocation': {'index': ts, 'tabId': tid}, 'columnIndices': cols,
                    'tableColumnProperties': {'widthType': 'FIXED_WIDTH', 'width': {'magnitude': w, 'unit': 'PT'}}, 'fields': 'widthType,width'}})
            reqs.append({'updateTableCellStyle': {'tableRange': {'tableCellLocation': {'tableStartLocation': {'index': ts, 'tabId': tid}, 'rowIndex': 0, 'columnIndex': 0}, 'rowSpan': 1, 'columnSpan': len(hdr)},
                'tableCellStyle': {'backgroundColor': {'color': {'rgbColor': {'red': 0.851, 'green': 0.918, 'blue': 0.827}}}}, 'fields': 'backgroundColor'}})
            rows = el['table']['tableRows']
            for r, row in enumerate(rows):
                vals = hdr if r == 0 else (pre[r - 1] if pre else [''] * len(hdr))
                cells = row['tableCells']
                if r == 0:
                    p0 = cells[0]['content'][0]['startIndex']
                    pl = cells[-1]['content'][0]['startIndex']
                    # bold op sorted just before the header inserts at p0 in reverse order -> must run after all header inserts
                    ops.append((p0, 0, ('bold', p0, pl + sum(u16(v) for v in hdr))))
                for c, cell in enumerate(cells):
                    if vals[c]:
                        ops.append((cell['content'][0]['startIndex'], 1, ('ins', vals[c])))
        # reverse by position; at equal pos, insert (1) before bold (0)
        for pos, k, op in sorted(ops, key=lambda x: (x[0], x[1]), reverse=True):
            if op[0] == 'ins':
                reqs.append({'insertText': {'location': {'index': pos, 'tabId': tid}, 'text': op[1]}})
            else:
                reqs.append({'updateTextStyle': {'range': {'startIndex': op[1], 'endIndex': op[2], 'tabId': tid}, 'textStyle': {'bold': True}, 'fields': 'bold'}})
    return reqs

if __name__ == '__main__':
    step, fn = sys.argv[1], sys.argv[2]
    r = {'step1': step1, 'step2': step2, 'step3': step3}[step](fn)
    sys.stderr.write('%d requests\n' % len(r))
    print(json.dumps(r, ensure_ascii=True, separators=(',', ':')))
