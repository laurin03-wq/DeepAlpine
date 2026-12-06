import docx, re, copy, sys, json
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC, OUT = sys.argv[1], sys.argv[2]
TOC = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
d = docx.Document(SRC)
body = d.element.body
b = list(body)
sect = b[-1]
def T(el): return ''.join(x.text or '' for x in el.iter(qn('w:t')))
def E(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items(): e.set(qn(k), str(v))
    return e

# ---- segments by tab marker
marks = [(i, T(el)[17:]) for i, el in enumerate(b) if T(el).startswith('Google-Docs-Tab:')]
def seg(name, occ=-1):
    idx = [k for k, (i, n) in enumerate(marks) if n.strip() == name][occ]
    s = marks[idx][0] + 1
    e = marks[idx + 1][0] if idx + 1 < len(marks) else len(b) - 1
    return b[s:e]
deck = seg('Deckblatt'); kontakt = seg('Kontakttabelle'); kap = seg('Kap 1-7.1')
ref = seg('7.1 Referenzen'); komp = seg('7.2 Kompetenzen'); anh = seg('Anhang'); anl = seg('Anlagen')
einzel3 = seg('3. Ausführliche Beschreibung des Arbeitsplans', 0)
g5 = [el for el in einzel3 if 'Gruppe 5 ist die Unterstützung' in T(el)][0]

for el in b[:-1]: body.remove(el)

def para(text='', style=None, bold=False, size=None, page_break_before=False):
    p = d.add_paragraph()  # appended before sectPr
    body.remove(p._p)
    if style: p.style = d.styles[style]
    if text:
        r = p.add_run(text); r.bold = bold or None
        if size: r.font.size = Pt(size)
    if page_break_before: p.paragraph_format.page_break_before = True
    return p._p

def pagebreak():
    p = OxmlElement('w:p'); r = OxmlElement('w:r'); br = E('w:br', **{'w:type': 'page'}); r.append(br); p.append(r); return p

order = []
# Deckblatt: collapse runs of empty paragraphs to one so the cover fits on one page
dk=[]; prev_empty=False
for el in deck:
    empty = el.tag==qn('w:p') and T(el).strip()=='' and not list(el.iter(qn('w:drawing')))
    if empty and prev_empty: continue
    dk.append(el); prev_empty=empty
deck=[el for el in dk if not (el.tag==qn('w:p') and T(el).replace('\xa0','').strip()=='' and T(el)!='' )]
order += deck
order.append(pagebreak())
order += kontakt
# TOC page
toc_h = para('Inhaltsverzeichnis', bold=True, size=14, page_break_before=True); order.append(toc_h)
def toc_field_paras():
    ps = []
    p = OxmlElement('w:p')
    r1 = OxmlElement('w:r'); r1.append(E('w:fldChar', **{'w:fldCharType': 'begin'})); p.append(r1)
    r2 = OxmlElement('w:r'); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' TOC \\o "1-3" \\h \\z \\u '; r2.append(it); p.append(r2)
    r3 = OxmlElement('w:r'); r3.append(E('w:fldChar', **{'w:fldCharType': 'separate'})); p.append(r3)
    entries = TOC or [['(Inhaltsverzeichnis: in Word mit Rechtsklick > Feld aktualisieren)', 0, '']]
    first = True
    for text, lvl, pg in entries:
        if not first:
            p = OxmlElement('w:p')
        pPr = OxmlElement('w:pPr'); tabs = OxmlElement('w:tabs')
        tabs.append(E('w:tab', **{'w:val': 'right', 'w:leader': 'dot', 'w:pos': '9628'})); pPr.append(tabs)
        pPr.append(E('w:ind', **{'w:left': str(360 * lvl)}))
        pPr.append(E('w:spacing', **{'w:after': '40', 'w:line': '240', 'w:lineRule': 'auto'}))
        p.insert(0, pPr)
        r = OxmlElement('w:r'); t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = text; r.append(t)
        if pg != '':
            r.append(OxmlElement('w:tab')); t2 = OxmlElement('w:t'); t2.text = str(pg); r.append(t2)
        if lvl == 0 and TOC: 
            rp = OxmlElement('w:rPr'); rp.append(OxmlElement('w:b')); r.insert(0, rp)
        p.append(r)
        if first: first = False
        ps.append(p)
    rend = OxmlElement('w:r'); rend.append(E('w:fldChar', **{'w:fldCharType': 'end'})); ps[-1].append(rend)
    return ps
order += toc_field_paras()
# chapters
kap_first = kap[0]
order += kap
# insert G5 paragraph after Rostova paragraph
ros = [el for el in kap if T(el).startswith('Die Doktorandin Elena Rostova')][0]
order.insert(order.index(ros) + 1, copy.deepcopy(g5))
order.append(para('7.1 Referenzen', style='Heading 2'))
order += ref
order.append(para('7.2 Kompetenzen', style='Heading 2', page_break_before=True))
order += komp
order += anh
order += anl
for el in order: sect.addprevious(el)

# ---- page break before chapter 1 heading and Anhang / Anlagen
for p in d.paragraphs:
    if p.style.name == 'Heading 1' and p.text.strip() in ('1 Ziele', 'Anhang', 'Anlagen'):
        p.paragraph_format.page_break_before = True

# ---- remove marker-only / editorial content
for p in list(d.paragraphs):
    t = p.text.strip()
    if t in ('[Kostenbegründung einfügen]', '[Tabellen einfügen]'):
        p._p.getparent().remove(p._p)
for p in d.paragraphs:
    if 'Grüße Lina' in p.text:
        runs = p.runs
        for r in runs:
            if 'Grüße Lina' in r.text: r._r.getparent().remove(r._r)
        last = [r for r in p.runs if r.text][-1]
        last.text = re.sub(r'\s*\[\s*$', '', last.text)
for tbl in d.element.body.iter(qn('w:tbl')):
    for pe in list(tbl.iter(qn('w:p'))):
        if T(pe).strip() == 'Ausführung in Stichpunkten':
            pe.getparent().remove(pe)

# ---- headings per Vordruck 0027a
ren = {'1 Ziele': '1. Ziele',
       '2. Stand der Wissenschaft und Technik und bisherige Arbeiten': '2. Stand der Wissenschaft und Technik; bisherige Arbeiten',
       '2.1. Stand der Wissenschaft und Technik': '2.1 Stand der Wissenschaft und Technik',
       '2.2. Bisherige Arbeiten': '2.2 Bisherige Arbeiten des Antragstellers',
       '5 Zusammenarbeit mit Dritten': '5. Arbeitsteilung/Zusammenarbeit mit Dritten'}
def settext(p, text):
    rs = [r for r in p.runs]
    rs[0].text = text
    for r in rs[1:]: r._r.getparent().remove(r._r)
for p in d.paragraphs:
    if p.style.name.startswith('Heading'):
        t = p.text.strip()
        settext(p, ren.get(t, t))
    elif re.match(r'^\d\.\d\.\d [A-ZÄÖÜ]', p.text.strip()) and len(p.text) < 80 and '\t' not in p.text and not list(p._p.iter(qn('w:tab'))):
        p.style = d.styles['Heading 3']; settext(p, p.text.strip())

# ---- captions in Anhang: number figures, caption below image
paras = d.paragraphs
for p in paras:
    t = p.text.strip()
    if t == 'Projektskizze Gruppe 3:' or t.startswith('Tab. X:'):
        # find next paragraph with drawing
        nxt = p._p.getnext()
        while nxt is not None and not list(nxt.iter(qn('w:drawing'))): nxt = nxt.getnext()
        if t.startswith('Tab. X:'):
            newt = 'Abbildung 4: ' + t[len('Tab. X: '):]
        else:
            newt = 'Abbildung 3: Projektskizze Gruppe 3'
        settext(p, newt)
        for r in p.runs: r.bold = None
        nxt.addnext(p._p)
for p in d.paragraphs:  # make figure/table caption label bold like ch.2
    m = re.match(r'^(Abbildung [34]):(.*)$', p.text)
    if m:
        settext(p, m.group(2).strip()); r0 = p.runs[0]
        lab = copy.deepcopy(r0._r); r0._r.addprevious(lab)
        from docx.text.run import Run
        lr = Run(lab, p); lr.text = m.group(1) + ': '; lr.bold = True; r0.text = r0.text

# ---- remove empty paragraphs outside Deckblatt and tables (no drawing / break / field)
deck_set = set(id(x) for x in deck)
for pe in list(body.findall(qn('w:p'))):
    if id(pe) in deck_set: continue
    if T(pe).strip() == '' and not list(pe.iter(qn('w:drawing'))) and not list(pe.iter(qn('w:br'))) \
       and not list(pe.iter(qn('w:fldChar'))) and not list(pe.iter(qn('w:pageBreakBefore'))) and pe.find(qn('w:pPr')) is None or \
       (T(pe).strip() == '' and not list(pe.iter(qn('w:drawing'))) and not list(pe.iter(qn('w:br'))) and not list(pe.iter(qn('w:fldChar'))) and not list(pe.iter(qn('w:pageBreakBefore'))) and id(pe) not in deck_set):
        body.remove(pe)

# ---- fonts: Arial everywhere, 12 pt (headings 14/12/12, Deckblatt keeps its sizes)
def setfont(rPr, size=None):
    rf = rPr.find(qn('w:rFonts'))
    if rf is None: rf = OxmlElement('w:rFonts'); rPr.insert(0, rf)
    for a in list(rf.attrib): del rf.attrib[a]
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): rf.set(qn(a), 'Arial')
    if size:
        for tg in ('w:sz', 'w:szCs'):
            s = rPr.find(qn(tg))
            if s is None: s = OxmlElement(tg); rPr.append(s)
            s.set(qn('w:val'), str(size * 2))
for st in d.styles:
    if st.type == 1:
        st.font.name = 'Arial'
        rPr = st.element.get_or_add_rPr(); setfont(rPr)
sizes = {'Heading 1': 14, 'Heading 2': 12, 'Heading 3': 12}
for nm in ['Normal', 'List Bullet', 'List Number']:
    try: d.styles[nm].font.size = Pt(12)
    except KeyError: pass
for nm, sz in sizes.items():
    s = d.styles[nm]; s.font.size = Pt(sz); s.font.bold = True; s.font.color.rgb = docx.shared.RGBColor(0, 0, 0)
    s.paragraph_format.space_before = Pt(12 if nm == 'Heading 1' else 10); s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True
# docDefaults
dd = d.styles.element.find(qn('w:docDefaults'))
rpd = dd.find(qn('w:rPrDefault')).find(qn('w:rPr')); setfont(rpd, 12)
ppd = dd.find(qn('w:pPrDefault')).find(qn('w:pPr')); sp = ppd.find(qn('w:spacing')); sp.set(qn('w:after'), '120'); sp.set(qn('w:line'), '240')
d.styles['Normal'].paragraph_format.space_after = Pt(6); d.styles['Normal'].paragraph_format.line_spacing = 1.0

for pe in body.iter(qn('w:p')):
    pPr = pe.find(qn('w:pPr'))
    sty = pPr.find(qn('w:pStyle')).get(qn('w:val')) if pPr is not None and pPr.find(qn('w:pStyle')) is not None else ''
    in_deck = id(pe) in deck_set
    in_tbl = any(a.tag == qn('w:tbl') for a in pe.iterancestors())
    for r in pe.iter(qn('w:r')):
        rPr = r.find(qn('w:rPr'))
        if rPr is None: rPr = OxmlElement('w:rPr'); r.insert(0, rPr)
        if in_deck:
            sz = rPr.find(qn('w:sz')); setfont(rPr, None if sz is not None else 12)
        elif sty.startswith('Heading'):
            setfont(rPr, sizes.get({'Heading1': 'Heading 1', 'Heading2': 'Heading 2', 'Heading3': 'Heading 3'}.get(sty, ''), 12))
        else:
            setfont(rPr, 12)
    # spacing: normalise line spacing to single
    if pPr is not None and not sty.startswith('Heading'):
        sp = pPr.find(qn('w:spacing'))
        if sp is not None:
            for a in ('w:line', 'w:lineRule', 'w:before', 'w:beforeAutospacing', 'w:afterAutospacing'):
                if sp.get(qn(a)) is not None: del sp.attrib[qn(a)]
            if in_tbl: sp.set(qn('w:after'), '0')
    if in_tbl:
        if pPr is None: pPr = OxmlElement('w:pPr'); pe.insert(0, pPr)
        sp = pPr.find(qn('w:spacing'))
        if sp is None: sp = OxmlElement('w:spacing'); pPr.append(sp)
        sp.set(qn('w:after'), '0'); sp.set(qn('w:line'), '240'); sp.set(qn('w:lineRule'), 'auto')

# ---- tables to page width
for tbl in body.iter(qn('w:tbl')):
    tp = tbl.find(qn('w:tblPr'))
    w = tp.find(qn('w:tblW'))
    if w is None: w = OxmlElement('w:tblW'); tp.append(w)
    w.set(qn('w:w'), '5000'); w.set(qn('w:type'), 'pct')
    lay = tp.find(qn('w:tblLayout'))
    if lay is not None: tp.remove(lay)
    cm = tp.find(qn('w:tblCellMar'))
    if cm is not None: tp.remove(cm)
    cm = OxmlElement('w:tblCellMar')
    for side in ('left','right'): cm.append(E('w:'+side, **{'w:w':'57','w:type':'dxa'}))
    tp.append(cm)
    for tc in tbl.iter(qn('w:tcPr')):
        m = tc.find(qn('w:tcMar'))
        if m is not None: tc.remove(m)

# ---- page setup: A4, 2 cm margins, page numbers, no number on cover
s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = s.top_margin = Cm(2); s.bottom_margin = Cm(2)
s.header_distance = s.footer_distance = Cm(1)
s.different_first_page_header_footer = True
fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for x in list(fp.runs): x._r.getparent().remove(x._r)
def fld(p, instr):
    r = p.add_run(); r._r.append(E('w:fldChar', **{'w:fldCharType': 'begin'}))
    r = p.add_run(); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr; r._r.append(it)
    r = p.add_run(); r._r.append(E('w:fldChar', **{'w:fldCharType': 'separate'}))
    r = p.add_run('1')
    r = p.add_run(); r._r.append(E('w:fldChar', **{'w:fldCharType': 'end'}))
fld(fp, ' PAGE ')
for r in fp.runs: r.font.name = 'Arial'; r.font.size = Pt(10)

# remove Google-Tab style usage leftovers
d.save(OUT)
print('ok')
