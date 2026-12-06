const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, AlignmentType, LevelFormat, BorderStyle, Footer, PageNumber,
        PositionalTab, PositionalTabAlignment, PositionalTabRelativeTo, PositionalTabLeader } = require('docx');
const NIGHT = '0F3324', GREEN = '1E6B45', GREY = '5C6660';
// [Folie, Titel, Sprecher, Dauer, Startzeit, Punkte]; Punkt = "Text" oder ["Text", [Unterpunkte]]
const S = [
 [1, 'Titel', 'Laurin', '0:30', '0:00', [
  'Gruppe 4, Teilprojekt Landnutzung im Projekt DeepAlpine',
  'Thema: Habitatverlust durch Landnutzungswandel seit 1990',
  ['Ablauf', ['Meilensteinplanung', 'Verwertungsplan (Kap. 4, von uns für das Gesamtprojekt)']]]],
 [2, 'Überblick', 'Laurin', '1:30', '0:30', [
  ['Problem', ['Skigebiete, Siedlungen, Straßen beanspruchen Fläche', 'Wiesen und Almen werden aufgegeben und wachsen zu']],
  'Frage: Wie viel naturnahe Fläche ging seit 1990 verloren, und wo?',
  'Daten: Landsat 1990, 2000, 2010 · Sentinel-2 2020, 2025 · alles kostenlos',
  ['Methode: U-Net (Bildsegmentierung), fünf Klassen', ['Piste/Planierung · Siedlung/Verkehr · Grünland · Wald/Gebüsch · Sonstiges']],
  'Ergebnis: Score-Karte 0 bis 4 je 100-m-Zelle → gemeinsame Vulnerabilitätskarte']],
 [3, 'Zeitplan (Gantt)', 'Laurin', '2:00', '2:00', [
  'Sechs Phasen nacheinander, keine Überlappung',
  'Phase 1 Konzept, Antrag: bis Abgabe 22.11.',
  'Phase 2 Daten → M4.1 Datensatz bereit (06.12.)',
  'Phase 3 U-Net, längste Phase, über die Ferien → M4.2 U-Net validiert (03.01.)',
  'Phase 4 → M4.3 Veränderung berechnet (10.01.)',
  'Phase 5 → M4.4 Score-Karte an Koordination (13.01.)',
  'Phase 6 → M4.5 Poster fertig (19.01., Postertermin)',
  'Übergabe an Hanyu']],
 [4, 'Daten und U-Net (Phasen 2 und 3)', 'Hanyu', '2:15', '4:00', [
  ['Zeitstrahl', ['2020, 2025: aktuelle Bilder, Trainingsdaten möglich', '1990 bis 2010: keine Trainingsdaten', 'Modell auf Landsat 8/9 trainieren, auf Archivbilder übertragen']],
  ['Phase 2 Daten', ['OSM: Pisten, Lifte, Gebäude, Straßen', 'INVEKOS, Realnutzungskarte Südtirol, ersatzweise CORINE 2018', 'Copernicus-Höhenmodell', 'Labels für fünf Klassen, räumlich getrennt: Training / Validierung']],
  ['Phase 3 U-Net', ['zwei Modelle in PyTorch: Sentinel-2 und Landsat', 'GPU-Rechner der Uni', 'ca. 300 Kontrollpunkte je Stichjahr auf Orthofotos · F1, IoU je Klasse']],
  ['Prüfung bis 03.01. (M4.2), Gegenmaßnahme aus Antrag Tab. 4', ['Frühe Stichjahre an historischen Orthofotos prüfen', 'Fehler zu groß → Klassen zusammenfassen oder weniger Stichjahre']]]],
 [5, 'Veränderung, Score, Poster (Phasen 4 bis 6)', 'Hanyu', '2:00', '6:15', [
  ['Phase 4 Veränderung', ['Übergangsmatrizen zwischen den Stichjahren', 'Ausbau: Grünland/naturnah → Piste, Siedlung, Verkehr', 'Nutzungsaufgabe: Wiesen und Almen verbuschen', 'Regel: einmal bebaut/planiert bleibt bebaut/planiert']],
  ['Phase 5 Score', ['4 Siedlung, Verkehr, Planierflächen', '3 Pisten ohne Planierung', '2 seit 1990 aufgegebenes Grünland', '1 Puffer 100 m um Pisten, Lifte, Gebäude', '0 ungestört', '+1 ab 2.200 m (max. 4) · Fels, Gletscher, Wasser ohne Wertung', 'Mittel je 100-m-Zelle → Koordination']],
  'Phase 6: Poster aus den Ergebnissen']],
 [6, 'Personal und Kosten', 'Hanyu', '1:15', '8:15', [
  'Prof. Parzeller: Leitung, U-Net-Modelle, Veränderungsanalyse, Score · Kosten trägt die Uni',
  'Hilfskraft ohne Abschluss, 10 h/Woche: Satellitenbilder, Trainingsdaten, Orthofoto-Stichproben, Karten',
  'Anspruchsvolle Schritte beim Professor → 10 h reichen',
  '608 €/Monat (F207, 10 h/Woche, ohne Abschluss = 13,98 €/h) × 3 Monate = 1.824 € + 29,69 % AG-Anteil + 20 % Pauschale = 2.838,65 €',
  'Übergabe an Ben: Verwertungsplan']],
 [7, 'Verwertungsplan 4.1: Wirtschaftlich', 'Ben', '1:45', '9:30', [
  'Kapitel 4 für das ganze Projekt geschrieben',
  'Universität, keine Gewinnabsicht, kein Verkauf · Nutzen bei den Anwendern',
  ['Kostenvergleich', ['Pléiades 12,50 US$/km² → ca. 12.500 US$ je 1.000 km² und Zeitpunkt', 'Landsat, Sentinel: 0 €, jährlich wiederholbar, Archiv bis 1990']],
  ['Nutzen Landnutzungskarten', ['Naturschutz, Naturpark Ötztal, Gemeinden, Almverwaltung, Skigebiete', 'Ausgleichsflächen, Schutzgebiete, Almförderung gezielt einsetzen', 'Gutachten für Skigebietserweiterungen']],
  'Frei: Code (MIT-Lizenz), Karten (GeoTIFF, GeoPackage) · keine Patente · Ausgründung möglich']],
 [8, 'Verwertungsplan 4.2: Wissenschaftlich', 'Ben', '1:15', '11:15', [
  'Neu: gemeinsamer Vulnerabilitätsindex aus fünf Teilprojekten, Skala 0 bis 4',
  'U-Net, CNN, LSTM · wo sinnvoll Vergleich mit Random Forest',
  'TP 4: Übertragung Landsat 8/9 → Landsat 5 ab 1990 · Karten auch ohne Trainingsdaten',
  'Nachwuchs: Abschluss- und Doktorarbeiten, Code-Notebooks für die Lehre',
  'Transparenz: Skripte und Abbildungen frei auf GitHub (dlalpineshare), Methode nachnutzbar',
  'Grenze: Lebensraumverlust ≈ Artenverlust nur näherungsweise, Score = Ersatzmaß']],
 [9, 'Verwertungsplan 4.3: Anschlussfähigkeit', 'Ben', '1:15', '12:30', [
  'Daten frei und laufend neu → aus Bestandsaufnahme wird Monitoring',
  'Jeder Sentinel-2-Jahrgang: neue Pisten, Planierungen, zuwachsende Almen',
  'Übertragbar: Stubaital, Zillertal, Berchtesgadener Alpen',
  'Folgeanträge: Interreg Alpenraum (klimaresilienter und grüner Alpenraum), EU-Mission Anpassung an den Klimawandel',
  'Folgeaufträge: jährliche Aktualisierung für Land Tirol, Südtirol, Gemeinden']],
 [10, 'Abschluss', 'Ben', '0:15', '13:45', [
  'Bis 13.01.2027: Score-Karte des Habitatverlusts',
  'Dank, Fragen']],
];
const bul = (txt, lvl, kn = true) => new Paragraph({ keepNext: kn, numbering: { reference: 'b', level: lvl }, spacing: { after: lvl ? 20 : 50 },
  children: [new TextRun({ text: txt, size: lvl ? 21 : 23 })] });
const body = [new Paragraph({ spacing: { after: 160 }, children: [new TextRun({ text: 'Vortragszettel Gruppe 4 · Landnutzung', font: 'Cambria', size: 34, color: NIGHT })] })];
S.forEach(([n, title, sp, d, st, pts], i) => {
  body.push(new Paragraph({ keepNext: true, spacing: { before: i ? 260 : 0, after: 80 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: 'C9D3CD', space: 2 } },
    children: [new TextRun({ text: `Folie ${n}  ${title}`, font: 'Cambria', size: 26, color: NIGHT }),
      new TextRun({ children: [new PositionalTab({ alignment: PositionalTabAlignment.RIGHT, relativeTo: PositionalTabRelativeTo.MARGIN, leader: PositionalTabLeader.NONE }),
        `${sp} · ${d} min · ab ${st}`], size: 20, bold: true, color: GREEN })] }));
  const flat = []; pts.forEach(p => { if (typeof p === 'string') flat.push([p, 0]); else { flat.push([p[0], 0]); p[1].forEach(q => flat.push([q, 1])); } });
  flat.forEach(([t, l], k) => body.push(bul(t, l, k < flat.length - 1)));
});
const doc = new Document({
  styles: { default: { document: { run: { font: 'Calibri', size: 23 } } } },
  numbering: { config: [{ reference: 'b', levels: [
    { level: 0, format: LevelFormat.BULLET, text: '▪', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } }, run: { color: GREEN } } },
    { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 760, hanging: 240 } }, run: { color: GREY } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1100, right: 1100 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ children: [PageNumber.CURRENT], color: GREY, size: 16 })] })] }) },
    children: body }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('ok'); });
