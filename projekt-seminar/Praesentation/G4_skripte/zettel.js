const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
        AlignmentType, LevelFormat, BorderStyle, Footer, PageNumber, HeadingLevel } = require('docx');
const S = JSON.parse(fs.readFileSync('notes.json', 'utf8'));
const GREEN = '1E6B45', NIGHT = '0F3324', GOLD = 'C8963E', GREY = '5C6660', LIGHT = 'EEF3EF';
const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
let t = 0; const starts = S.map(x => { const a = t; t += x[1]; return a; });
const total = t;
const border = { style: BorderStyle.SINGLE, size: 4, color: 'C9D3CD' };
const borders = { top: border, bottom: border, left: border, right: border };
const W = [800, 3900, 1500, 1300, 1526]; // Summe 9026 (A4 mit 2 cm Rand ≈ 9638) -> etwas schmaler
const cell = (txt, w, opts = {}) => new TableCell({
  borders, width: { size: w, type: WidthType.DXA },
  shading: opts.fill ? { fill: opts.fill, type: ShadingType.CLEAR, color: 'auto' } : undefined,
  margins: { top: 60, bottom: 60, left: 100, right: 100 },
  children: [new Paragraph({ alignment: opts.align || AlignmentType.LEFT,
    children: [new TextRun({ text: txt, bold: !!opts.bold, color: opts.color, size: 20 })] })],
});
const head = ['Folie', 'Inhalt', 'Sprecher/in', 'Dauer', 'Start bei'];
const rows = [new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, W[i], { bold: true, fill: LIGHT, color: NIGHT })) })];
S.forEach((x, i) => rows.push(new TableRow({ children: [
  cell(String(i + 1), W[0], { align: AlignmentType.CENTER }), cell(x[2], W[1]), cell(x[0], W[2]),
  cell(fmt(x[1]) + ' min', W[3]), cell(fmt(starts[i]), W[4]) ] })));
rows.push(new TableRow({ children: [cell('', W[0]), cell('Gesamt', W[1], { bold: true }), cell('', W[2]),
  cell(fmt(total) + ' min', W[3], { bold: true }), cell('', W[4])] }));

const P = (runs, o = {}) => new Paragraph({ spacing: { after: o.after ?? 120, before: o.before ?? 0 }, keepNext: o.keepNext,
  children: (Array.isArray(runs) ? runs : [runs]).map(r => typeof r === 'string' ? new TextRun(r) : new TextRun(r)) });
const bullet = (txt) => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 40 }, children: [new TextRun(txt)] });

const body = [];
body.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun('Vortragszettel Gruppe 4 Landnutzung')] }));
body.push(P([{ text: 'Verteidigung des Projektantrags DeepAlpine · Folien: DeepAlpine_G4_Verteidigung.pptx', color: GREY }]));
body.push(P([{ text: 'Zeitrahmen: ', bold: true }, 'Meilensteinplanung 8 bis 10 Minuten (Folien 1 bis 6, geplant ' + fmt(S.slice(0, 6).reduce((a, x) => a + x[1], 0)) +
  ' min), Verwertungsplan 3 bis 5 Minuten (Folien 7 bis 10, geplant ' + fmt(S.slice(6).reduce((a, x) => a + x[1], 0)) + ' min).']));
body.push(P([{ text: 'Sprecheraufteilung (Vorschlag): ', bold: true }, 'Laurin Folien 1 bis 3, Hanyu Folien 4 bis 6, Ben Folien 7 bis 10. ' +
  'Bei zwei Personen übernimmt eine die Folien 1 bis 6 (Meilensteinplanung) und die andere die Folien 7 bis 10 (Verwertungsplan). Die Übergabesätze stehen am Ende der Folien 3 und 6.']));
body.push(new Table({ width: { size: W.reduce((a, b) => a + b), type: WidthType.DXA }, columnWidths: W, rows }));
body.push(P([{ text: 'Tipp: Die Zeitangaben sind Richtwerte bei ruhigem Sprechtempo. Wer frei spricht, nutzt nur die Stichpunkte; der ausformulierte Text dient zum Üben.', italics: true, color: GREY, size: 18 }], { before: 120 }));

S.forEach((x, i) => {
  const [sp, d, title, keys, text] = x;
  body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(`Folie ${i + 1}: ${title}`)] }));
  body.push(P([{ text: sp, bold: true, color: GREEN }, { text: `  ·  ca. ${fmt(d)} min  ·  Start bei ${fmt(starts[i])}`, color: GREY }], { keepNext: true }));
  body.push(P([{ text: 'Stichpunkte', bold: true, color: NIGHT }], { after: 40, keepNext: true }));
  keys.forEach(k => body.push(bullet(k)));
  body.push(P([{ text: 'Sprechtext', bold: true, color: NIGHT }], { before: 100, after: 40, keepNext: true }));
  body.push(P(text, { after: 160 }));
});

const QA = [
 ['Warum reicht eine Hilfskraft mit 10 Stunden pro Woche?', 'Die methodisch anspruchsvollen Schritte (U-Net, Veränderungsanalyse, Score) liegen beim Professor, dessen Kosten die Universität trägt. Die Hilfskraft übernimmt Datenaufbereitung, Trainingsdaten, Orthofoto-Stichproben und Karten.'],
 ['Was passiert, wenn das Modell auf den alten Landsat-Bildern schlecht funktioniert?', 'Das ist unser Entscheidungspunkt am 03.01. (M4.2). Dann fassen wir Klassen zusammen oder werten weniger Stichjahre aus und prüfen die frühen Jahre an Orthofotos.'],
 ['Woher kommen Referenzdaten für 1990 und 2000?', 'Historische Pisten gibt es nicht als Datensatz, sie kommen aus dem Modell. Geprüft wird an kostenlosen Orthofotos, vor allem aus Südtirol (1989/90, 1992/97, 1999).'],
 ['Wie trennt ihr echte Veränderung von Klassifikationsfehlern?', 'Einmal bebaute oder planierte Flächen bleiben bebaut oder planiert. Außerdem prüfen wir die Ergebnisse an bekannten Ausbauten in den Skigebieten.'],
 ['Überschneidet sich das nicht mit der Gruppe Vegetation?', 'TP 3 und TP 4 stimmen Weide-, Pisten- und Verbuschungsflächen miteinander ab. Wir bewerten den Druck der Landnutzung, TP 3 die Vegetation selbst.'],
 ['Misst der Score wirklich Artenverlust?', 'Nein, nur näherungsweise. Der Score bildet den Verlust von Lebensraum ab und wird in allen Ergebnissen als Ersatzmaß gekennzeichnet. Eine Verknüpfung mit Artdaten ist als Folgeprojekt genannt.'],
 ['Warum kostet das Projekt keine Daten?', 'Landsat, Sentinel-2, OpenStreetMap, Copernicus DEM und die genutzten Orthofotos sind kostenlos. Kommerzielle Bilder wie Pléiades würden rund 12.500 US$ je 1.000 km² und Zeitpunkt kosten.'],
];
body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('Mögliche Rückfragen')] }));
body.push(P([{ text: 'Antworten nach dem Stand des Antrags; nur Geplantes, nichts als erledigt darstellen.', italics: true, color: GREY, size: 18 }]));
QA.forEach(([q, a]) => { body.push(P([{ text: q, bold: true }], { after: 40, keepNext: true })); body.push(P(a, { after: 160 })); });

const doc = new Document({
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: 'Cambria', size: 40, color: NIGHT }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: 'Cambria', size: 28, color: NIGHT }, paragraph: { spacing: { before: 320, after: 60 }, keepNext: true, outlineLevel: 0 } },
    ],
  },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '▪', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 400, hanging: 260 } }, run: { color: GREEN } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: 'Vortragszettel G4 · Seite ', color: GREY, size: 16 }), new TextRun({ children: [PageNumber.CURRENT], color: GREY, size: 16 })] })] }) },
    children: body }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('ok'); });
