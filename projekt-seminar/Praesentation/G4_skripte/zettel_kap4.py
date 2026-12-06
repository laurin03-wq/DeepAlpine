import sys, copy, docx
SRC, OUT = sys.argv[1], sys.argv[2]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
d = docx.Document(SRC)
NEW = {
 "Folie 7": [(0, "Kapitel 4 gilt für das ganze Projekt (alle fünf Teilprojekte)"),
             (0, "Universität, keine Gewinnabsicht, kein Verkauf · Anwender sparen Kosten, vermeiden Schäden"),
             (0, "Nutzen je Produkt (Tab. 3)"),
             (1, "Index: Tirol, Südtirol, Gemeinden bündeln Schutz, wo Vulnerabilität am höchsten"),
             (1, "Gletscher → Wasserkraft · Schnee → Lifte, Beschneiung · Vegetation → Schutzwald"),
             (1, "Landnutzung → Ausgleichsflächen, Almförderung · Naturgefahren → Verbauung"),
             (0, "Kostenvergleich"),
             (1, "Pléiades 12,50 US$/km² → ca. 12.500 US$ je 1.000 km² und Zeitpunkt"),
             (1, "Sentinel, Landsat: 0 €, jährlich wiederholbar, Archiv bis 1990"),
             (0, "Frei: Karten, Daten, Code (MIT-Lizenz) · Büros, Versicherungen bauen auf · keine Patente · Ausgründung möglich")],
 "Folie 8": [(0, "Neu: gemeinsamer Vulnerabilitätsindex aus fünf Teilprojekten, Skala 0 bis 4"),
             (0, "Bewertungsschema: Exposition, Empfindlichkeit, Anpassungsfähigkeit"),
             (0, "U-Net, CNN, LSTM · wo sinnvoll Vergleich mit Random Forest · Modellvergleich im Hochgebirge"),
             (0, "Nachwuchs: Mitarbeitende, Promovierende, Hilfskräfte · Abschluss- und Doktorarbeiten · Notebooks für die Lehre"),
             (0, "Risiken: Gegenmaßnahmen in Tab. 4, z. B. Sentinel-1 gegen Wolken, gemeinsames Raster")],
 "Folie 9": [(0, "Daten frei und laufend neu: Sentinel-2 alle 5 Tage, Landsat bis in die 1980er"),
             (0, "Modelle jährlich neu anwenden → Monitoring · Index mit Klimaszenarien fortschreiben"),
             (0, "Übertragbar: Stubaital, Zillertal, Berchtesgadener Alpen"),
             (0, "Folgeanträge: Interreg Alpenraum (klimaresilienter und grüner Alpenraum), EU-Mission Anpassung · Forschungsdatenplattform"),
             (0, "Folgeaufträge: Tirol, Südtirol, Gemeinden übernehmen Karten ins GIS · Partner früh eingebunden · Aktualisierung, Gutachten")],
}

def lvl(p):
    pPr = p._p.pPr
    n = pPr.numPr if pPr is not None else None
    return n.ilvl.val if n is not None and n.ilvl is not None else None

lvl1_tmpl = copy.deepcopy(next(p for p in d.paragraphs if p.style.name == "List Paragraph" and lvl(p) == 1)._p)
for key, items in NEW.items():
    ps = d.paragraphs
    i = next(k for k, p in enumerate(ps) if p.text.startswith(key + " "))
    j = i + 1
    bullets = []
    while j < len(ps) and ps[j].style.name == "List Paragraph":
        bullets.append(ps[j]); j += 1
    tmpl = {}
    for b in bullets:
        tmpl.setdefault(lvl(b), copy.deepcopy(b._p))
    tmpl.setdefault(1, lvl1_tmpl)
    anchor = bullets[-1]._p
    for lv, text in items:
        np_ = copy.deepcopy(tmpl[lv])
        rs = np_.findall(W + 'r')
        for r in rs[1:]:
            np_.remove(r)
        ts = rs[0].findall(W + 't')
        for t in ts[1:]:
            t.getparent().remove(t)
        ts[0].text = text
        rPr = rs[0].find(W + 'rPr')
        if rPr is not None:
            for b in rPr.findall(W + 'b'):
                rPr.remove(b)
        anchor.addnext(np_)
        anchor = np_
    for b in bullets:
        b._p.getparent().remove(b._p)
d.save(OUT)
print("ok")
