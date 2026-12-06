# Blatt „G4“ der Kostenkalkulation: Vorschlag (Stand 10.11.2026)

Zwei Varianten. Laurin entscheidet, welche ins Blatt „G4“ kommt. Formeln in Google-Sheets-Schreibweise mit Punkt als Dezimaltrenner; bei deutscher Tabelleneinstellung Komma statt Punkt und Semikolon statt Komma in ROUND (RUNDEN).

Entscheidung Laurin (10.11.2026): Variante A gilt, ohne Professur. Zelle H1 bleibt leer, in der Kostenübersicht kein Eintrag in G5.

## Variante A: Konvention der anderen Gruppen (wie G1), Ergebnis 21.494,73 €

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
| D1 | Kosten wissenschaftlicher Mitarbeiter (Doktorand/in) |
| D2 | Besoldungsstufe |
| E2 | TV-L E13, Stufe 1 |
| D3 | Arbeitszeit |
| E3 | 75,00 % |
| D4 | Grundgehalt pro Monat |
| E4 | 3.569,53 € |
| D5 | Jahressonderzahlung |
| E5 | =E4*0.4647 |
| D6 | AG-Anteil |
| E6 | 29,69 % |
| D7 | AG-Brutto |
| E7 | =E4*(1+E6) |
| D8 | Monate (November-Dezember-Januar) |
| E8 | 3 |
| D9 | Insgesamt |
| E9 | =E7*E8+E5 |
| D10 | Overhead |
| E10 | =E9*0.2 |
| D11 | Total |
| E11 | =E9+E10 |
| A15 | Gesamter Personalaufwand |
| B15 | =B14+E11 |

## Variante B: Folienmethode mit Stufe 2 ab Januar, Ergebnis 22.431,04 €

| Zelle | Inhalt |
|---|---|
| A1 | Kosten Studentische Hilfskraft ohne Bachelor |
| A4 | Stundensatz ab Sommersemester 2026 |
| B4 | 15,20 € |
| A5 | Wochenstunden |
| B5 | 10 |
| A6 | Gehalt pro Woche |
| B6 | =B4*B5 |
| A7 | Wochen pro Monat (Formblatt F207) |
| B7 | 4,348 |
| A8 | Monatsgehalt |
| B8 | =ROUND(B6*B7,2) |
| A9 | Monate (November-Dezember-Januar) |
| B9 | 3 |
| A10 | AG-Anteil (Rentenversicherung Werkstudent) |
| B10 | 9,30 % |
| A11 | AG-Brutto pro Monat |
| B11 | =ROUND(B8*(1+B10),2) |
| A12 | Insgesamt |
| B12 | =B11*B9 |
| A13 | Overhead |
| B13 | =B12*0.2 |
| A14 | Total |
| B14 | =B12+B13 |
| D1 | Kosten wissenschaftlicher Mitarbeiter (Doktorand/in) |
| D2 | Besoldungsstufe |
| E2 | TV-L E13, Stufe 1, ab 01.01.2027 Stufe 2 |
| D3 | Arbeitszeit |
| E3 | 75,00 % |
| D4 | Grundgehalt 2026 (Stufe 1, 100 %) |
| E4 | 4.759,37 € |
| D5 | Grundgehalt 2027 (Stufe 2, 100 %) |
| E5 | 5.259,27 € |
| D6 | AG-Anteil |
| E6 | 29,69 % |
| D7 | AG-Brutto pro Monat 2026 |
| E7 | =ROUND(ROUND(E4*E3,2)*(1+E6),2) |
| D8 | Monate 2026 (November, Dezember) |
| E8 | 2 |
| D9 | Jahressonderzahlung inkl. AG-Anteil |
| E9 | =ROUND(ROUND(E4*E3,2)*0.4647*(1+E6),2) |
| D10 | AG-Brutto pro Monat 2027 |
| E10 | =ROUND(ROUND(E5*E3,2)*(1+E6),2) |
| D11 | Monate 2027 (Januar) |
| E11 | 1 |
| D12 | Insgesamt |
| E12 | =E7*E8+E9+E10*E11 |
| D13 | Overhead |
| E13 | =E12*0.2 |
| D14 | Total |
| E14 | =E12+E13 |
| A16 | Gesamter Personalaufwand |
| B16 | =B14+E14 |

## Kostenübersicht, Zeile 5 (Gruppe 4)

| Zelle | Inhalt |
|---|---|
| A5 | Personalaufwand Gruppe 4 |
| B5 | ='G4'!B15 (Variante A) bzw. ='G4'!B16 (Variante B) |
| E5 | 1 HIWI (10 h/Woche) |
| F5 | 1 wiss. Mitarbeiter (75%-Stelle) |

Die Spaltenbuchstaben in G1 (A, D, H) sind geprüft. Die Zeilennummern stammen aus der Tabellenansicht von G1 und sollten beim Eintragen kurz verglichen werden.
