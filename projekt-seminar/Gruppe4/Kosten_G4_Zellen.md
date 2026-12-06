# Blatt „G4“ der Kostenkalkulation (Stand 12.11.2026)

Entscheidung Laurin (12.11.2026): Kein Doktorand mehr. Gruppe 4 hat nur noch eine studentische Hilfskraft und eine Professur, deren Kosten die Universität übernimmt (wie bei Gruppe 3). Rechenweg wie bei den anderen Gruppen. Ergebnis: **2.838,65 €** inklusive 20 % Overhead.

Formeln in Google-Sheets-Schreibweise mit Punkt als Dezimaltrenner; bei deutscher Tabelleneinstellung Komma statt Punkt.

| Zelle | Inhalt |
|---|---|
| A1 | Kosten Studentische Hilfskraft ohne Bachelor |
| A4 | Geschätzter Stundensatz 04/2026 -04/2027 |
| B4 | 15,20 € |
| A5 | Wochenstunden |
| B5 | 10 |
| A6 | Gehalt 2026/2027 |
| B6 | =B4*B5 |
| A7 | Monate (November-Dezember-Januar) |
| B7 | 3 |
| A8 | AG-Anteil Brutto |
| B8 | 29,69 % |
| A10 | Grundgehalt |
| B10 | =B6*4*B7 |
| A11 | AG-Brutto |
| B11 | =B10*(1+B8) |
| A12 | Insgesamt |
| B12 | =B11 |
| A13 | Overhead |
| B13 | =B12*0.2 |
| A14 | Total |
| B14 | =B12+B13 |
| H1 | Kosten für Professor werden von Universität übernommen. |
| A15 | Gesamter Personalaufwand |
| B15 | =B14 |

## Kostenübersicht, Zeile 5 (Gruppe 4)

| Zelle | Inhalt |
|---|---|
| A5 | Personalaufwand Gruppe 4 |
| B5 | ='G4'!B15 |
| E5 | 1 HIWI (10 h/Woche) |
| F5 | 1 Professor (Kosten trägt Universität) |

Ältere Fassungen mit Doktorand/in liegen in Gruppe4/alt/.
