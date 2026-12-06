import sys, copy, docx
SRC, OUT = sys.argv[1], sys.argv[2]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
d = docx.Document(SRC)
ps = d.paragraphs

def find(prefix):
    return next(p for p in ps if p.text.startswith(prefix))

# 1) Abschluss-Abschnitt entfernen (Überschrift + Stichpunkte)
abschluss = find("Folie 10  Abschluss")
nxt = abschluss._p.getnext()
abschluss._p.getparent().remove(abschluss._p)
while nxt is not None and nxt.tag == W + 'p':
    style = nxt.find(W + 'pPr/' + W + 'pStyle')
    if style is None or style.get(W + 'val') not in ("ListParagraph", "Listenabsatz"):
        break
    after = nxt.getnext(); nxt.getparent().remove(nxt); nxt = after

# 2) Nummern der Verwertungsplan-Folien um eins erhöhen (9 -> 10, 8 -> 9, 7 -> 8)
for old, new in (("9  Verwertungsplan", "10  Verwertungsplan"), ("8  Verwertungsplan", "9  Verwertungsplan"), ("7  Verwertungsplan", "8  Verwertungsplan")):
    for p in d.paragraphs:
        if p.text.startswith("Folie ") and len(p.runs) > 1 and p.runs[1].text == old:
            p.runs[1].text = new

# 3) Folie 7 (leere Übergangsfolie) vor Folie 8 einfügen, ersten Stichpunkt von Folie 8 dorthin verschieben
h8 = next(p for p in d.paragraphs if p.text.startswith("Folie 8  Verwertungsplan"))
h7 = copy.deepcopy(h8._p)
runs = h7.findall(W + 'r')
texts = [r.find(W + 't') for r in runs]
texts[1].text = "7  Übergang"
texts[2].text = " Verwertungsplan (Folie ohne Inhalt)"
h8._p.addprevious(h7)
first_bullet = h8._p.getnext()
moved = copy.deepcopy(first_bullet)
first_bullet.getparent().remove(first_bullet)
h8._p.addprevious(moved)
d.save(OUT)
print("ok")
