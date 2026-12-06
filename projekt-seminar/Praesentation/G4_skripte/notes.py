# Sprechtexte je Folie: (Sprecher, Dauer in Sekunden, Folientitel, Kernpunkte, Sprechtext)
SLIDES = [
 ("Laurin", 30, "Titel",
  ["Begrüßen, Gruppe und Thema nennen", "Ablauf: erst Meilensteinplanung, dann Verwertungsplan"],
  "Guten Tag, wir sind Gruppe 4 und bearbeiten im Projekt DeepAlpine das Teilprojekt Landnutzung. "
  "Unser Thema ist der Habitatverlust durch Landnutzungswandel seit 1990. "
  "Wir stellen zuerst unsere Meilensteinplanung vor und danach den Verwertungsplan, also Kapitel 4 des Antrags, das unsere Gruppe für das Gesamtprojekt geschrieben hat."),
 ("Laurin", 90, "Überblick",
  ["Frage: verdrängte naturnahe Fläche, zuwachsende Almen", "Daten: Landsat 1990 bis 2010, Sentinel-2 2020 und 2025, kostenlos",
   "Methode: U-Net, fünf Klassen", "Ergebnis: Score-Karte 0 bis 4 je 100-m-Zelle für AP 6"],
  "In den Ötztaler Alpen haben Skigebiete, Siedlungen und Straßen in den letzten Jahrzehnten Fläche beansprucht. "
  "Gleichzeitig werden Wiesen und Almen aufgegeben und wachsen zu. Beides verändert natürliche Lebensräume. "
  "Unsere Frage ist deshalb: Wie viel naturnahe Fläche ist seit 1990 verloren gegangen, und wo? "
  "Dafür nutzen wir nur kostenlose Satellitendaten, Landsat für 1990, 2000 und 2010 und Sentinel-2 für 2020 und 2025. "
  "Ein U-Net, also ein Deep-Learning-Modell für die Bildsegmentierung, teilt jedes Bild in fünf Klassen ein: "
  "Piste und Planierfläche, Siedlung und Verkehr, Grünland, Wald und Gebüsch sowie Sonstiges. "
  "Am Ende steht eine Score-Karte von 0 bis 4 je 100-Meter-Zelle, die in die gemeinsame Vulnerabilitätskarte des Projekts eingeht."),
 ("Laurin", 120, "Gantt mit M4.1 bis M4.5",
  ["Sechs Phasen nacheinander, keine Überlappung", "M4.1 06.12. Datensatz bereit", "M4.2 03.01. U-Net validiert (längste Phase, über die Ferien)",
   "M4.3 10.01., M4.4 13.01. Score-Karte an Koordination", "M4.5 19.01. Poster fertig (Postertermin T3)"],
  "Hier sehen Sie unseren Zeitplan. Wir arbeiten in sechs Phasen, die nacheinander ablaufen. "
  "Phase 1, Konzept und Antrag, endet mit der Abgabe am 22. November. "
  "In Phase 2 sammeln wir bis zum 6. Dezember die Daten, dann ist Meilenstein M4.1 erreicht: der Datensatz ist bereit. "
  "Die längste Phase ist Phase 3, das U-Net. Sie läuft vom 7. Dezember bis 3. Januar, auch über die Ferien, und endet mit M4.2, dem validierten Modell. "
  "Danach geht es schnell: Bis zum 10. Januar berechnen wir die Veränderung, das ist M4.3. "
  "Bis zum 13. Januar liefern wir die Score-Karte an die Koordination, das ist M4.4. "
  "Und mit M4.5 ist am 19. Januar das Poster für den Postertermin fertig. "
  "Ich gebe jetzt an Hanyu weiter."),
 ("Hanyu", 135, "Phasen 2 und 3: Daten und U-Net",
  ["Zeitstrahl: drei Archivjahre (Landsat), zwei aktuelle Jahre (Sentinel-2, Landsat 8/9)",
   "Phase 2: Zusatzdaten OSM, INVEKOS, Realnutzungskarte oder CORINE 2018, DEM; Labels räumlich getrennt",
   "Phase 3: zwei U-Nets in PyTorch, ca. 300 Kontrollpunkte je Jahr, F1 und IoU",
   "Prüfung bis 03.01. (Gegenmaßnahme Tab. 4): Orthofotos, sonst Klassen zusammenfassen oder weniger Stichjahre"],
  "Der Kern unserer Methode steht auf dem Zeitstrahl oben. Für 2020 und 2025 haben wir aktuelle Bilder und können Trainingsdaten erstellen. "
  "Für 1990 bis 2010 gibt es das nicht. Deshalb trainieren wir ein Modell auf heutigen Landsat-8- und 9-Bildern und übertragen es auf die Archivbilder. "
  "In Phase 2 laden wir neben den Satellitenbildern Zusatzdaten: OpenStreetMap für Pisten, Lifte, Gebäude und Straßen, "
  "INVEKOS und die Realnutzungskarte Südtirol, ersatzweise CORINE 2018, und das Copernicus-Höhenmodell. "
  "Daraus erstellen wir Labels für die fünf Klassen und teilen sie räumlich getrennt in Training und Validierung. "
  "In Phase 3 trainieren wir zwei U-Nets in PyTorch, eines für Sentinel-2 und eines für Landsat, auf einem GPU-Rechner der Universität. "
  "Geprüft wird an etwa 300 zufälligen Punkten je Stichjahr auf Orthofotos, mit F1-Score und IoU je Klasse. "
  "Das größte Risiko ist die Übertragung auf alte Bilder. Deshalb entscheiden wir am 3. Januar: "
  "Wenn das Landsat-Modell ältere Bilder deutlich schlechter erkennt, fassen wir Klassen zusammen oder werten weniger Stichjahre aus."),
 ("Hanyu", 120, "Phasen 4 bis 6: Veränderung, Score, Poster",
  ["Übergangsmatrizen zwischen den Stichjahren", "Ausbau und Nutzungsaufgabe getrennt erfassen; Regel gegen Fehler",
   "Score 4 bis 0, plus 1 ab 2.200 m (max. 4)", "Poster 14. bis 20.01., Score-Karte an AP 6.1"],
  "In Phase 4 vergleichen wir die Karten der Stichjahre und erstellen Übergangsmatrizen. "
  "Wir unterscheiden zwei Arten von Veränderung: Ausbau, wenn Grünland oder naturnahe Flächen zu Piste, Siedlung oder Verkehr werden, "
  "und Nutzungsaufgabe, wenn Wiesen und Almen verbuschen. "
  "Damit Klassifikationsfehler nicht als Veränderung erscheinen, gilt eine einfache Regel: Was einmal bebaut oder planiert ist, bleibt bebaut oder planiert. "
  "In Phase 5 vergeben wir den Score. Siedlung, Verkehr und Planierflächen bekommen eine 4, Pisten ohne Planierung eine 3, "
  "seit 1990 aufgegebenes Grünland eine 2, ein 100-Meter-Puffer um Pisten, Lifte und Gebäude eine 1 und ungestörte Flächen eine 0. "
  "Ab 2.200 Metern gibt es einen Punkt Zuschlag, weil hochalpine Lebensräume empfindlicher sind. Fels, Gletscher und Wasser werden nicht bewertet. "
  "Der Score wird je 100-Meter-Zelle gemittelt und geht an die Koordination. In Phase 6 machen wir daraus das Poster."),
 ("Hanyu", 75, "Personal und Kosten",
  ["2.838,65 € inkl. 20 % Projektpauschale", "Professor: Leitung, Modelle, Score; Kosten trägt die Uni",
   "Hilfskraft ohne Abschluss, 10 h/Woche, 608 €/Monat (13,98 €/h)", "Rechenweg wie im Antrag"],
  "Zum Personal: Das Teilprojekt leitet Professor Parzeller. Er verantwortet die U-Net-Modelle, die Veränderungsanalyse und den Score. "
  "Seine Kosten trägt die Universität. "
  "Dazu kommt eine studentische Hilfskraft ohne Abschluss mit 10 Stunden pro Woche. Sie bereitet die Satellitenbilder auf, erstellt Trainingsdaten, "
  "prüft Stichproben auf Orthofotos und erstellt Karten. Weil die anspruchsvollen Schritte beim Professor liegen, reicht das aus. "
  "Gerechnet ist wie im Antrag: Eine Hilfskraft ohne Abschluss bekommt nach der Vergütungstabelle der Universität bei 10 Stunden pro Woche 608 Euro im Monat, das sind 13,98 Euro pro Stunde. Für drei Monate, November bis Januar, sind das 1.824 Euro, plus Arbeitgeberanteil und 20 Prozent Projektpauschale. "
  "Das ergibt 2.838,65 Euro. Ben stellt jetzt den Verwertungsplan vor."),
 ("Ben", 105, "Verwertungsplan 4.1: Wirtschaftlich",
  ["Keine Gewinnabsicht, kein Verkauf", "Kostenvergleich: ca. 12.500 US$ je Aufnahme und 1.000 km² vs. 0 €",
   "Nutzen der Landnutzungskarten für Naturschutz, Gemeinden, Almen, Skigebiete", "MIT-Lizenz, GeoTIFF/GeoPackage, keine Patente, Ausgründung möglich"],
  "Den Verwertungsplan hat unsere Gruppe für das ganze Projekt geschrieben. Ich fange mit dem wirtschaftlichen Teil an. "
  "Wir sind Lehrstühle einer Universität und wollen nichts verkaufen. Den wirtschaftlichen Nutzen haben die Anwender in der Region. "
  "Ein Beispiel: Hochaufgelöste Archivbilder des Satelliten Pléiades kosten 12,50 US-Dollar pro Quadratkilometer, "
  "für 1.000 Quadratkilometer also rund 12.500 US-Dollar, und das für jeden einzelnen Zeitpunkt. "
  "Unsere Modelle nutzen kostenlose Landsat- und Sentinel-Daten und lassen sich jedes Jahr wiederholen, über das Landsat-Archiv sogar zurück bis 1990. "
  "Unsere Landnutzungskarten helfen etwa Naturschutzbehörden, dem Naturpark Ötztal, Gemeinden, der Almverwaltung und Skigebieten: "
  "Ausgleichsflächen, Schutzgebiete und Almförderung können dort eingesetzt werden, wo Lebensraum verloren geht. "
  "Code, Daten und Karten veröffentlichen wir frei. Patente sind nicht geplant, eine Ausgründung für ein jährliches Monitoring wäre bei Nachfrage möglich."),
 ("Ben", 75, "Verwertungsplan 4.2: Wissenschaftlich",
  ["Neu: gemeinsamer Index aus fünf Themen, Skala 0 bis 4", "Etablierte Verfahren, Vergleich mit Random Forest",
   "TP 4: Übertragung Landsat 8/9 auf Landsat 5", "Nachwuchs, Lehre, Code frei auf GitHub", "Score = Ersatzmaß"],
  "Wissenschaftlich ist neu, dass alle fünf Teilprojekte in einen gemeinsamen Vulnerabilitätsindex auf einer Skala von 0 bis 4 einfließen. "
  "Wir nutzen etablierte Verfahren wie U-Net, CNN und LSTM und vergleichen sie, wo es sinnvoll ist, mit einem Random Forest. "
  "Unser Teilprojekt testet zusätzlich, ob sich ein Modell von heutigen Landsat-Bildern auf Bilder ab 1990 übertragen lässt. "
  "Gelingt das, kann man Landnutzungskarten auch für Jahre ohne Trainingsdaten erstellen. "
  "Die Ergebnisse fließen in Abschluss- und Doktorarbeiten und in die Lehre ein. Skripte und Abbildungen stellen wir frei auf GitHub bereit, damit andere die Methode nachvollziehen und in anderen Regionen nutzen können. "
  "Eine Grenze nennen wir offen: Der Verlust von Lebensraum bildet den Verlust von Arten nur näherungsweise ab."),
 ("Ben", 75, "Verwertungsplan 4.3: Anschlussfähigkeit",
  ["Jährliches Monitoring mit neuen Sentinel-2-Jahrgängen", "Übertragbar auf andere Alpentäler",
   "Folgeanträge: Interreg Alpenraum, EU-Mission Anpassung", "Folgeaufträge: Tirol, Südtirol, Gemeinden"],
  "Auf unseren Ergebnissen kann man direkt aufbauen, weil alle Eingangsdaten frei sind und laufend neu aufgenommen werden. "
  "Mit jedem neuen Sentinel-2-Jahrgang lassen sich neue Pisten, Planierungen und zuwachsende Almen erkennen, aus der Bestandsaufnahme wird ein Monitoring. "
  "Die Methode ist so dokumentiert, dass sie auf andere Täler wie das Stubaital oder Zillertal übertragbar ist. "
  "Für Folgeanträge kommt vor allem Interreg Alpenraum mit der Priorität klimaresilienter und grüner Alpenraum in Frage, außerdem die EU-Mission zur Anpassung an den Klimawandel. "
  "Und für die Lehrstühle sind Folgeaufträge möglich, etwa die jährliche Aktualisierung der Karten für das Land Tirol."),
 ("Ben", 15, "Abschluss",
  ["Kernaussage wiederholen", "Fragen einladen"],
  "Zusammengefasst: Bis zum 13. Januar liefert unser Teilprojekt die Score-Karte des Habitatverlusts. Vielen Dank, wir freuen uns auf Ihre Fragen."),
]
NOTES = {i + 1: f"{sp} · ca. {d // 60}:{d % 60:02d} min\n\n{txt}" for i, (sp, d, _, _, txt) in enumerate(SLIDES)}
