# Themenvorschläge für Gruppe 4 (Landnutzung)

Grundlage: Aufgabenstellung Teilprojekt 4 aus den Folien („02-Projekt“, S. 16), Projektziel aus den gemeinsamen Notizen (Vulnerabilitäts-Score 0–5 je Gruppe, zusammengeführt zu einer Karte der Ötztaler Alpen) und die Aufteilung des Antrags (Gruppe 4 schreibt den Verwertungsplan).

Laut Folien soll Teilprojekt 4 drei Fragen bearbeiten:
- (A) Wie ändern sich landwirtschaftliche Anbauprodukte durch den Klimawandel im alpinen Raum?
- (B) Wie lässt sich Trockenstress bei Ackerfrüchten und deren Ernteertrag frühzeitig vorhersagen?
- (C) Wie haben sich Flächen für erneuerbare Energiegewinnung verändert?

**Wichtig für die Ötztaler Alpen:** Ackerbau gibt es im Gebiet kaum. Die Landwirtschaft besteht vor allem aus Grünland (Mähwiesen, Weiden, Almen). Nur auf der Südtiroler Seite (Schnalstal und Übergang zum Vinschgau) gibt es Obst- und Sonderkulturen mit Bewässerung. Die Fragen A und B sollten deshalb auf Grünland, Almen und Obstbau umgedeutet werden statt auf Ackerfrüchte.

---

## Vorschlag 1: Trockenstress auf Grünland und Almen (Frage B) — Empfehlung als Kern

**Forschungsfrage:** Wie häufig und wie stark leiden Mähwiesen, Weiden und Almen in den Ötztaler Alpen unter Trockenstress, wie hat sich das seit etwa 2017 verändert, und lässt er sich früh in der Saison vorhersagen?

- **Daten:** Sentinel-2 (NDVI, FAPAR, LAI; ab 2017, 10–20 m), Landsat für längere Zeitreihen, AgERA5 bzw. ERA5-Land (Temperatur, Niederschlag, Verdunstung), Bodenfeuchte (z. B. Copernicus SSM/SWI), Copernicus DEM GLO-30 (Höhe, Hangneigung, Exposition)
- **Methode:** LSTM oder Temporal CNN, das aus Klima- und Bodenfeuchtedaten der ersten Saisonhälfte die Vegetationsentwicklung bzw. eine Trockenstress-Klasse vorhersagt. Random Forest als Vergleichsmodell.
- **Validierung:** Dürrejahre wie 2018 und 2022 als Testjahre. Falls möglich Ertragsstatistiken (Statistik Austria, ASTAT Südtirol).
- **Score 0–5:** Häufigkeit und Trend der Trockenstress-Jahre je Fläche, gewichtet mit der Vorhersage unter Klimaszenarien.
- **Vorteil:** Klare Verbindung zum Klimawandel, direkt aus der Aufgabenstellung, gute Datenlage, liefert eine flächendeckende Karte.

## Vorschlag 2: Landnutzungsklassifikation und Wandel (Frage A) — Empfehlung als Grundlage

**Forschungsfrage:** Wie hat sich die Landnutzung (Grünland, Almen, Obstbau, Wald, Siedlung, Brache bzw. aufgelassene Almen) seit den 1990ern verändert, und wandert die landwirtschaftliche Nutzung nach oben?

- **Daten:** Landsat (ab ca. 1985) und Sentinel-2, CORINE Land Cover (1990–2018), Feldstücke aus INVEKOS (Österreich, offen verfügbar, mit Nutzungsart) als Trainingsdaten
- **Methode:** U-Net zur Klassifikation, danach Change Detection zwischen Zeitschritten
- **Score 0–5:** Anteil klimasensibler Nutzung und Stärke des Wandels je Fläche
- **Vorteil:** Die Landnutzungskarte ist zugleich die Maske für Vorschlag 1 und nützlich für andere Gruppen, z. B. Vegetation (Baumgrenze, Weidemanagement) und Naturgefahren (Zusammenhang mit Hitzeinseln und Landnutzung, Frage 5-C).

## Vorschlag 3: Erneuerbare Energien und Infrastruktur (Frage C) — optional

**Forschungsfrage:** Wie haben sich Flächen für Wasserkraft (z. B. Gepatsch-Speicher im Kaunertal und Ausbaupläne), Photovoltaik und Speicherteiche für Beschneiung verändert, und wie stark sind sie von Klimafolgen betroffen (Abfluss, Naturgefahren)?

- **Daten:** Sentinel-2, hochaufgelöste Orthofotos (tiris Tirol, Geoportal Südtirol), Sentinel-1 für Wasserflächen
- **Methode:** Objekterkennung oder Segmentierung (U-Net, ggf. YOLO für PV-Anlagen)
- **Score 0–5:** eher schwierig, am ehesten als Exposition der Infrastruktur in Verbindung mit den Karten von Gruppe 2 und 5
- **Nachteil:** Im Gebiet gibt es wenige Objekte und kaum einen direkten Vulnerabilitäts-Score. Eignet sich als Zusatzbaustein, nicht als Hauptthema.

---

## Empfehlung

Vorschlag 2 als Grundlage (Landnutzungskarte) und Vorschlag 1 als Kern (Trockenstress-Vorhersage) kombinieren. Daraus ergibt sich ein Score von 0–5, der wie bei den anderen Gruppen auf die gemeinsame Karte passt. Vorschlag 3 kann als kleiner optionaler Teil dazukommen, wenn genug Leute in der Gruppe sind.

## Bezug zum Verwertungsplan (eure Aufgabe im Antrag)

Mögliche Nutzer der Ergebnisse: Landwirtschaftskammer Tirol, Südtiroler Bauernbund und Beratungsring, Gemeinden und Tourismusverbände im Ötztal, Pitztal, Kaunertal und Schnalstal, Bewässerungs- und Beregnungsplanung, Agrarförderung (Ausgleichszahlungen bei Dürre), Energieversorger (Wasserkraft). Dazu kommen wissenschaftliche Verwertung (Paper, offene Code-Notebooks, Daten) und die Übertragbarkeit auf andere Alpenregionen.

## Was noch zu klären ist
- Wie viele Personen sind in Gruppe 4, und wie sind die Programmierkenntnisse (Python, PyTorch/TensorFlow)?
- Wird die italienische Seite einbezogen? Gruppe 1 tut das bereits.
- Soll der Score pixelbasiert oder je Gemeinde/Einzugsgebiet berechnet werden? Das sollte die Koordination für alle Gruppen einheitlich festlegen.

---

# Runde 2 (03.11.): Freie Themenideen und Einschätzung des Plans aus der Gruppe

## Einschätzung: Plan „Landnutzungsänderungen und Nutzungsdruck“
Der Plan sieht vor, Siedlungen, Straßen, Parkplätze, touristische Einrichtungen und Skigebiets-Infrastruktur mit einem U-Net zu klassifizieren, die Veränderungen über die Jahre zu messen und die Empfindlichkeit gegenüber weiterer Bebauung zu bewerten.

- **Stärken:** Methodisch sauber und gut machbar. Die Gruppe ist unabhängig von anderen Gruppen. Das Ötztal (Sölden, Obergurgl, Längenfeld) hat sich durch den Tourismus stark verändert.
- **Schwäche:** Der Bezug zum Klimawandel fehlt. Die Ausschreibung und das Gesamtprojekt fragen nach *klimawandelbedingter* Vulnerabilität. Bisher misst der Score die Empfindlichkeit gegenüber Bebauung, nicht gegenüber dem Klimawandel.
- **Lösung:** Den Plan behalten und mit einer Klimakomponente verbinden. Das gelingt am einfachsten mit Idee A oder B unten. Die U-Net-Klassifikation bleibt dabei der Kern, sodass die Gruppe weiterhin eigenständig arbeitet.

## Neue Ideen

### A) Skigebiete unter Klimadruck (Empfehlung, passt direkt zum Plan)
**Frage:** Wie haben sich die Skigebiete (Sölden, Obergurgl-Hochgurgl, Pitztaler und Kaunertaler Gletscher, Schnalstaler Gletscher) als Reaktion auf den Klimawandel räumlich verändert? Dazu gehören Pisten, Lifte, Speicherteiche für Kunstschnee und die Ausdehnung in höhere Lagen bzw. auf Gletscher. Welche Gebiete werden künftig nicht mehr schneesicher sein?
- **Daten:** Sentinel-2/Landsat-Zeitreihen, Orthofotos (tiris Tirol, Geoportal Südtirol), OpenStreetMap (Pisten und Lifte als Trainings- und Validierungsdaten), DEM, Schneedaten von Gruppe 2
- **Methode:** U-Net für Pisten, Infrastruktur und Speicherteiche; Change Detection über die Jahre; Abgleich mit der Höhe der Schneesicherheit
- **Score 0–5:** Ausmaß der Infrastruktur mal Gefährdung durch abnehmende Schneesicherheit
- **Plus:** Übernimmt den Plan aus der Gruppe fast vollständig, hat einen klaren Klimabezug und ist politisch aktuell (Diskussion um den Zusammenschluss der Gletscherskigebiete Pitztal und Ötztal). Gute Schnittstelle zu Gruppe 2 (Skitourismus, Frage 2-B).

### B) Exposition von Siedlungen und Infrastruktur gegenüber Naturgefahren
**Frage:** Wie viel Siedlungs-, Straßen- und Tourismusfläche ist in den letzten Jahrzehnten in Bereiche gewachsen, die durch klimabedingt zunehmende Muren, Hochwasser und Steinschlag gefährdet sind?
- **Methode:** U-Net-Klassifikation der bebauten Fläche (wie im Plan), überlagert mit Gefahrenhinweiskarten (Gefahrenzonenpläne Tirol) oder den Karten von Gruppe 5
- **Score 0–5:** Exposition (gefährdete bebaute Fläche) entsprechend der IPCC-Logik Vulnerabilität = Exposition × Empfindlichkeit
- **Plus:** Sehr klarer Vulnerabilitätsbezug. Bekanntes Beispiel: Murenabgänge im Ötztal und Pitztal in den letzten Jahren
- **Minus:** Für den Score abhängig von Gefahrenkarten (offizielle Karten wären verfügbar, die Gruppe ist also nicht zwingend auf Gruppe 5 angewiesen)

### C) Mahdzeitpunkte und Nutzungsintensität von Bergwiesen
**Frage:** Wird auf Bergwiesen durch die Erwärmung früher und öfter gemäht, und verschiebt sich das mit der Höhe?
- **Daten/Methode:** Sentinel-2- und Sentinel-1-Zeitreihen (ab 2017); ein LSTM oder 1D-CNN erkennt Mahdereignisse als plötzliche Einbrüche der Vegetation. Abgleich mit Temperatursummen aus ERA5-Land
- **Plus:** Ungewöhnliches, aber gut erforschtes Thema mit klarem Klimabezug. Wenige Gruppen machen so etwas
- **Minus:** Der Vulnerabilitätsscore ist weniger offensichtlich (eher Anpassung als Gefährdung); Mahdereignisse müssen gelabelt werden

### D) Aufgelassene Almen und Verbuschung
**Frage:** Welche Almen und Bergmähder werden aufgegeben und wachsen mit Grünerlen und Wald zu? Welche Rolle spielen dabei Klima und Höhenlage?
- **Methode:** Klassifikation von Landsat- und Sentinel-2-Zeitreihen ab ca. 1985, Change Detection
- **Minus:** Deutliche Überschneidung mit Gruppe 3 (Baumgrenze, Weidemanagement). Nur nach Absprache mit Gruppe 3

## Empfehlung Runde 2
Den Plan aus der Gruppe als Grundlage nehmen und mit **Idee A (Skigebiete unter Klimadruck)** verbinden. Mit genug Leuten zusätzlich Idee B als zweiten Baustein. So bleibt die Gruppe methodisch eigenständig (eigene U-Net-Klassifikation), hat einen klaren Klimawandelbezug und einen gut begründbaren Score von 0–5.
