# Die britische Meilensteuer für Elektrofahrzeuge – Sprechernotizen

**Mathis Clément · HSG · IKT · Fall A.** Zeitplan: **13:39** für die 39 Hauptfolien. Die sieben Aufgabentrenner sind darin enthalten. Der Datenbankanhang A00–A16 bleibt unvertont. [PowerPoint](eved22_de.pptx) · [PDF mit Tabellenzoom und SQL-Lesefeldern](eved22_de.pdf).

## 01 · Die britische Meilensteuer für Elektrofahrzeuge

**22 s · 0:00–0:22**

**Sprechtext.** Auch wer weniger Benzin oder Diesel verbraucht, nutzt die Strassen. Für den Staat sinken aber die Einnahmen aus der Treibstoffsteuer. Bei Plug-in-Hybriden fällt diese Steuer auf den noch gekauften Treibstoff an. Ich zeige, wie die ab April 2028 geplante britische Abgabe für Elektrofahrzeuge anhand der gefahrenen Meilen erhoben werden könnte.

## 02 · Aufgabe 1 von 7 · Projektumfang und Grundannahmen

**4 s · 0:22–0:26**

**Sprechtext.** Welchen Teil der Meilensteuer bildet dieses Projekt ab?

## 03 · Was umfasst das Projekt?

**20 s · 0:26–0:46**

**Sprechtext.** Ich habe drei Prozesse gewählt. Sie führen von der Schätzung des Halters über eine unabhängige Prüfung der Fahrleistung bis zur Einnahmen- und Personalplanung. Die SQLite-Datenbank, die Abfragen, die Datenprüfungen und die Offline-Portale funktionieren. Die Schnittstellen zur Bank, zur Zulassungsbehörde DVLA und zu den Prüfzentren sind Entwürfe.

## 04 · Berechnung der Abgabe

**18 s · 0:46–1:04**

**Sprechtext.** Für die Planung verwende ich ein gemeinsames Abrechnungsjahr von April bis März. In Grossbritannien richtet sich die Erhebung nach dem Erneuerungstermin des Fahrzeugs. Im Fall gelten drei Pence je Meile für reine Elektrofahrzeuge und eineinhalb Pence für Plug-in-Hybride. Die Vorauszahlung ermöglicht eine frühe Einnahmenschätzung.

## 05 · Nachweis der Fahrleistung

**18 s · 1:04–1:22**

**Sprechtext.** Zwei vergleichbare Zählerstände eines zugelassenen Prüfzentrums reichen aus. Dafür brauche ich keine Fahrtrouten. Ich nehme an, dass der Zähler weder ersetzt noch zurückgesetzt wurde. Sinkt der Stand oder gehört er zum falschen Fahrzeug, verlangt die Sachbearbeitung eine Berichtigung. Bis dahin bleibt die Festsetzung offen.

## 06 · Halterwechsel und Steuerpflicht

**18 s · 1:22–1:40**

**Sprechtext.** Bei einem Verkauf brauche ich Verkäufer, Käufer, Fahrzeug, Datum und einen geprüften Übergabestand. Der Halter schuldet die Abgabe für die Meilen seiner Halterperiode, unabhängig davon, wer gefahren ist. Derselbe Stand beendet die Periode des Verkäufers und eröffnet die des Käufers. So wird keine Meile doppelt belastet.

## 07 · Aufgabe 2 von 7 · Modellierung der Geschäftsprozesse

**4 s · 1:40–1:44**

**Sprechtext.** Wie wird aus einer Schätzung ein Bericht für die Behördenleitung?

## 08 · P1 · Wertschöpfungskette

**20 s · 1:44–2:04**

**Sprechtext.** Wir begleiten Ben durch die fünf Stufen. Als neuer Halter schätzt er seine Fahrleistung für den Rest des Jahres auf 5 000 Meilen. Nach erfolgreicher Prüfung fordert die Behörde £150 an. Die Sachbearbeitung Finanzen ordnet den bestätigten Bankeingang seinem Fall zu. Geht nur ein Teil ein, bleibt der Rest offen.

## 09 · P1 · Ereignisgesteuerte Prozesskette

**41 s · 2:04–2:45**

**Sprechtext.** Am Anfang steht die Schätzung des Halters. Bei der Funktion «Selbstdeklaration prüfen» gleicht die Sachbearbeitung Fahrzeug, Halter und Daten mit der Zulassung ab. Am XOR-Konnektor wird genau ein Ausgang gewählt. Bei einem Fehler benennt die Behörde die zu berichtigenden Angaben. Der Halter reicht die Deklaration im Portal erneut ein; der Kontrollfluss führt zurück zur Prüfung. Bei einer angenommenen Deklaration setzt die Behörde die Vorauszahlung fest. Ein Nullbetrag endet mit einer Bestätigung ohne Zahlungsbuchung. Bei einer positiven Forderung prüft die Sachbearbeitung Finanzen, was tatsächlich bei der Bank eingegangen ist.

## 10 · P1 · Zuständigkeiten nach RASCI

**12 s · 2:45–2:57**

**Sprechtext.** Die fünf Spalten zeigen Ausführung, Ergebnisverantwortung, Unterstützung, Konsultation und Information. Die Sachbearbeitung Steuern prüft die Deklaration, die Sachbearbeitung Finanzen gleicht Eingänge ab. Ein Punkt bedeutet: keine ausdrückliche Zuordnung.

## 11 · P2 · Wertschöpfungskette

**23 s · 2:57–3:20**

**Sprechtext.** Ich folge dem Pfad für den Halterwechsel. Bei 26 000 Meilen endet Alices Halterperiode und Bens beginnt. Alice schuldet £180 und hat £300 vorausbezahlt. Die Erstattung beträgt £120. Erst nach Bestätigung durch die Bank wird die Zahlung gebucht und ihr Fall abgeschlossen. Ben kann seine Fahrleistung bereits vorher deklarieren.

## 12 · P2 · Ereignisgesteuerte Prozesskette

**46 s · 3:20–4:06**

**Sprechtext.** Für die Festsetzung brauche ich zwei angenommene Zählerstände an den Grenzen der Halterperiode. Kann das Prüfzentrum den Nachweis nicht liefern, bleibt die Festsetzung ausgesetzt. Liegen beide Stände vor, vergleicht die Steuerbehörde die endgültige Steuer mit der tatsächlich erhaltenen Vorauszahlung. Der XOR-Konnektor führt zur Nachforderung, zum Nullsaldo oder zur Erstattung. Bei Alice werden £120 freigegeben und überwiesen. Erst die Bankbestätigung erlaubt die Buchung. Ohne Bestätigung bleibt die Erstattung ausstehend und der Fall offen. Bens Deklaration kann unabhängig davon schon bearbeitet werden.

## 13 · P2 · Zuständigkeiten nach RASCI

**12 s · 4:06–4:18**

**Sprechtext.** Nachweis und Abrechnung sind getrennt: Die Prüfperson erfasst das Ergebnis der Hauptuntersuchung. Die Sachbearbeitung Steuern prüft Anfangs- und Endstand. Die Sachbearbeitung Finanzen gleicht den verbleibenden Saldo ab.

## 14 · P3 · Wertschöpfungskette

**22 s · 4:18–4:40**

**Sprechtext.** Ausgangspunkt sind das Abrechnungsjahr und der Stichtag. Sind alle Halterperioden berücksichtigt, beginnen zwei Analysen. £990 sind in diesem Beispiel für die Einnahmenplanung relevant. Drei Nachforderungen und eine Erstattung bestimmen den Arbeitsaufwand. Die Leitung prüft beide Ergebnisse, gibt den Bericht frei und hält ihren Planungsentscheid fest.

## 15 · P3 · Ereignisgesteuerte Prozesskette

**39 s · 4:40–5:19**

**Sprechtext.** Ich prüfe alle Halterperioden, die bis zum Stichtag begonnen haben. Würde ich nur von Steuerfällen ausgehen, bliebe ein fehlender Käufer unsichtbar. Entferne ich Bens Fall im Januar, fehlt ein BEV-Segment. Die Summe dieser Gruppe wird zurückgehalten; die £270 für Plug-in-Hybride bleiben sichtbar. Nach Annahme der Daten startet die UND-Verzweigung beide Analysen: die Steuerprognose und die Ermittlung des Abrechnungsaufwands. Die UND-Zusammenführung wartet auf beide Ergebnisse. Erst dann wird der Bericht erstellt, geprüft und freigegeben.

## 16 · P3 · Zuständigkeiten nach RASCI

**12 s · 5:19–5:31**

**Sprechtext.** Wer Zahlen vorbereitet, entscheidet nicht allein über ihren Einsatz. Das Berichtswesen prognostiziert die Steuer, das Controlling prüft die Abdeckung, und die Behördenleitung nutzt die geprüften Zahlen für die Personalplanung.

## 17 · Drei interaktive Portale

**12 s · 5:31–5:43**

**Sprechtext.** Jedes Portal lässt sich offline ausprobieren. Die EPK daneben zeigt den aktuellen Prozessschritt. Die Portale veranschaulichen den Ablauf. Die finanziellen Ergebnisse der Präsentation stammen aus den fünf Geschäftsvorfällen in SQLite.

**Vorführhinweis:** Die Bildschirmansichten sind deutsch. «Lokales Portal (EN)» öffnet die ausführbare englische Demo, «Quellcode (EN)» den zugehörigen GitHub-Ordner. Die eigenständigen Beispiele aus P1 und P2 betreffen 2026; die fünf Datenbankfälle betreffen 2028/29.

## 18 · Aufgabe 3 von 7 · Entity-Relationship-Modell (ERM)

**4 s · 5:43–5:47**

**Sprechtext.** Welche Datensätze verbinden ein Fahrzeug mit seinen Haltern und Steuerfällen?

## 19 · Entity-Relationship-Modell

**42 s · 5:47–6:29**

**Sprechtext.** Ich folge einem Fahrzeug durch das Modell. Es kann mehrfach den Halter wechseln, aber jede Halterperiode hat genau einen steuerpflichtigen Halter. Ein Steuerfall verbindet diese Periode mit einem Abrechnungsjahr. Die Deklaration hält die Vorauszahlungsforderung fest. Zwei geprüfte Zählerstände belegen die Festsetzung; ein Übergabestand kann Alices Fall beenden und Bens eröffnen. Zahlungen sind separat modelliert: Eine Bankbewegung gehört zu einem Halter. Erst die Zuordnung bestimmt, welchen Steuerfall sie deckt. Das Modell entspricht den 13 SQLite-Tabellen und 21 Fremdschlüsselbezügen, darunter drei Verweise auf frühere Fassungen.

## 20 · Ein Zählerstand auf drei Ebenen

**35 s · 6:29–7:04**

**Sprechtext.** Als Beispiel nehme ich den Übergabestand von 26 000 Meilen. Extern zeigen die rosa Markierungen O und M: Halter und MOT-Prüfzentrum sehen Datum und Fahrleistung. Die Belegreferenz sieht in diesem Beispiel nur das Prüfzentrum. Auf der konzeptionellen Ebene hat ein Fahrzeug mehrere datierte Zählerstände. Dieser eine Stand grenzt zwei Halterperioden ab. Intern findet SQLite den angenommenen Datensatz über einen Index für Fahrzeug und Zeitpunkt. Alle drei Ebenen beschreiben denselben Sachverhalt.

## 21 · Was muss die Datenbank unterstützen?

**28 s · 7:04–7:32**

**Sprechtext.** Die Anforderungsanalyse fragt nach Informationsbedarf, möglichen Operationen und benötigten Berichten. Der Halter braucht eine verständliche Abrechnung: gefahrene Meilen, Steuersatz, Vorauszahlung und verbleibender Saldo. Die Sachbearbeitung braucht die Nachweise, um sie ausstellen zu können. Die Behördenleitung benötigt verdichtete Zahlen für Einnahmen und Personalbedarf. Diese beiden Auswertungen sind etwas anderes als die einzelne Schlussabrechnung.

## 22 · Aufgabe 4 von 7 · Implementierung der Datenbank und Abbildung der Geschäftsvorfälle

**4 s · 7:32–7:36**

**Sprechtext.** Wie bildet SQLite einen Halterwechsel tatsächlich ab?

## 23 · Codds 12 Anforderungen an relationale Datenbanken

**18 s · 7:36–7:54**

**Sprechtext.** Tabelle, Schlüssel und Spalte identifizieren einen bestimmten Zählerstand. Aktivierte Fremdschlüssel verhindern einen Steuerfall ohne Halterperiode. Unsere Sichten sind aber nicht aktualisierbar, und bei direktem Schreibzugriff kann die Fremdschlüsselprüfung deaktiviert werden. Darum fallen die zwölf Beurteilungen unterschiedlich aus.

## 24 · Fachliche Anforderungen an Datenbanken

**17 s · 7:54–8:11**

**Sprechtext.** Der Index findet den Zählerstand eines Fahrzeugs. Fünf Fälle belegen aber keinen landesweiten Durchsatz. Das Portal hilft beim Berichtigen einer Deklaration; produktive Zugriffsrechte setzt es nicht durch. Auch ein geprüfter Neuaufbau ist noch keine Wiederherstellung aus einer laufenden Datensicherung.

## 25 · Fünf Geschäftsvorfälle der Schlussabrechnung

**40 s · 8:11–8:51**

**Sprechtext.** Die beiden hervorgehobenen Zeilen gehören zu DEMO001. Alice fährt von 20 000 bis 26 000 Meilen, Ben übernimmt dort und beendet seine Periode bei 32 000. Für je 6 000 Meilen schulden beide £180. Alice hat £300 vorausbezahlt und erhält £120 zurück. Ben hat £150 vorausbezahlt und bezahlt £30 nach. Bei Clara ist der Saldo null. Daniel bezahlt seine £30 nach; Emmas Nachforderung über £30 bleibt offen. Insgesamt stehen bei fünf Festsetzungen auf vier Fahrzeugen £990 endgültige Steuer den ursprünglich geforderten £1 020 gegenüber.

## 26 · Aufgabe 5 von 7 · SQL-Abfragen und Datenanalyse

**4 s · 8:51–8:55**

**Sprechtext.** Was verraten diese Fälle über Einnahmen und Arbeitsaufwand?

## 27 · Erwartete Steuer nach Abrechnungsjahr und Fahrzeugtyp

**24 s · 8:55–9:19**

**Sprechtext.** Ausgangspunkt sind die erwarteten Halterperioden innerhalb eines Steuerjahrs. So verschwindet ein fehlender Fall nicht aus der Abfrage. Pro Periode gilt die festgesetzte Steuer oder, solange die Periode offen ist, eine passende angenommene Schätzung. Die letzte SELECT-Anweisung gruppiert nach Jahr und Fahrzeugtyp. Eine Lücke wird ausgewiesen, die betroffene Summe zurückgehalten.

## 28 · Nachforderungen und Erstattungen nach Abrechnungsjahr

**18 s · 9:19–9:37**

**Sprechtext.** Hier vergleiche ich die festgesetzte Steuer mit der ersten angenommenen Vorauszahlungsforderung. Eine positive Differenz ergibt eine Nachforderung, eine negative eine Erstattung. Ich zähle und summiere beide getrennt, weil der Nettowert den Aufwand verdeckt. Hier geht es um Forderungen, nicht um Bankeingänge.

## 29 · Abfrageergebnisse für die Planung

**36 s · 9:37–10:13**

**Sprechtext.** Am 4. April sind für jeden Fahrzeugtyp zwei Fahrzeuge mit je insgesamt 22 000 Meilen erfasst. Es gibt keine Lücke. Wegen der unterschiedlichen Sätze ergeben sich £660 für BEV und £330 für PHEV, zusammen £990. Für das Personal sind drei Nachforderungen über zusammen £90 und eine Erstattung von £120 relevant. Vier Fälle verursachen also £210 Bruttovolumen. Nach Verrechnung bleiben minus £30. Dieser Nettowert allein sagt wenig über den Aufwand aus. Ein Halter benötigt keinen Ausgleich.

**Zahlungsabgleich:** £960 netto eingegangen + £30 offene Nachforderung gegenüber Emma = £990 festgesetzte Steuer.

## 30 · Aufgabe 6 von 7 · Unternehmensarchitektur: Risiken und Architekturprinzipien

**4 s · 10:13–10:17**

**Sprechtext.** Welche Risiken entstehen bei einem landesweiten Betrieb?

## 31 · Vom Prototyp zur Soll-Architektur

**30 s · 10:17–10:47**

**Sprechtext.** Die zwei Abfragen liefern aus fünf Fällen einen Einnahmenbetrag und die Zahl der Nachforderungen und Erstattungen. Heute laufen sie mit Python auf einer lokalen SQLite-Datenbank. Die rechte Seite zeigt die Soll-Architektur. Zuerst würde ich festlegen, was Halter, DVLA und Prüfzentren liefern. Sobald die Behörde diese Angaben verarbeiten und prüfen kann, lassen sich das Berichtswesen auslagern und die erforderlichen Zugriffsrechte je Rolle festlegen.

## 32 · Steuerfälle auch bei hoher Berichtslast bearbeiten

**25 s · 10:47–11:12**

**Sprechtext.** Bei einer Deklarationsspitze sollen beide Abfragen auf demselben Datenabzug laufen. So hält ein langer Bericht keine Zahlung auf. Häufigere Aktualisierungen belasten die operative Datenbank; das Stichtagsdatum macht die Aktualität sichtbar. Ich würde die Spitzenlast testen und eine Zahlung unterbrechen und erneut auslösen. Es darf nur eine Buchung entstehen.

## 33 · Wer verantwortet welche Daten?

**25 s · 11:12–11:37**

**Sprechtext.** Vor der Annahme des Halterwechsels gleiche ich Verkäufer, Käufer, Fahrzeug, Datum und Prüfnachweis ab. Auch eine wiederholte Meldung darf nur eine Übergabe auslösen. Alice bleibt für ihre frühere Periode steuerpflichtig. Die gleich langen Balken stehen für Meilen, nicht für Monate. Ändert ein Partner sein Datenformat, müssen beide Seiten die Schnittstellenversion vereinbaren.

## 34 · Zugriff auf Personen- und Finanzdaten begrenzen

**25 s · 11:37–12:02**

**Sprechtext.** Wir benötigen Zählerstände, keine Fahrtrouten. Die Karten zeigen vorgeschlagene Benutzersichten. Alices Erstattung entspricht hier der Gesamtsumme, weil es nur eine Erstattung gibt. Ich würde verweigerte Zugriffe testen, Protokolle prüfen, gespeicherte und übermittelte Daten schützen und die Verantwortung für Aufbewahrungsfristen festlegen. Weniger Daten begrenzen auch spätere Nachforschungen der Behörde.

## 35 · Aufgabe 7 von 7 · Reflexion der eigenen Nutzung von KI-Werkzeugen

**4 s · 12:02–12:06**

**Sprechtext.** Wo half mir KI, und was entschied ich selbst?

## 36 · Wie ich KI eingesetzt und was ich selbst gestaltet habe

**24 s · 12:06–12:30**

**Sprechtext.** KI half mir bei der Recherche, den ersten Annahmen, allen draw.io-Diagrammen und der Formulierung. Ich wählte die Vorlesungsmodelle und skizzierte die Abläufe, bevor die KI sie zeichnete. Die Abgrenzung habe ich selbst festgelegt: P1 erhebt die Vorauszahlung auf geschätzte Meilen. P2 bestimmt aus geprüften Meilen die endgültige Steuer und rechnet mit der erhaltenen Vorauszahlung ab.

## 37 · Welche Annahme ich nach dem Coachinggespräch geändert habe

**38 s · 12:30–13:08**

**Sprechtext.** Die KI schlug zunächst vor, für das ganze Steuerjahr nur einen Halter anzunehmen. Im Coachinggespräch wies mich der Dozent darauf hin, dass das zu stark vereinfacht ist. Ein Fahrzeug kann verkauft werden, nachdem der Verkäufer schon vorausbezahlt hat. Deshalb ordnete ich die gefahrenen Meilen der jeweiligen Halterperiode zu. Ein geprüfter Übergabestand beendet Alices Periode und eröffnet Bens. Beide schulden £180. Wegen der unterschiedlichen Vorauszahlungen erhält Alice £120 zurück, während Ben £30 nachbezahlt.

## 38 · Wie ich die Abrechnungslogik geprüft habe

**28 s · 13:08–13:36**

**Sprechtext.** Ich verglich die erzeugten Diagramme mit meiner Beschreibung oder Skizze: Gehört jede Funktion zum richtigen Prozess und steht sie an der vorgesehenen Stelle? XOR bedeutet exklusives Oder. Ziehen wir die erhaltene Vorauszahlung von der endgültigen Steuer ab, ist das Ergebnis positiv, null oder negativ. Genau ein Ausgang trifft zu. Ben, Clara und Alice belegen diese drei Fälle – jeweils vor einer späteren Zahlung.

## 39 · Vielen Dank

**3 s · 13:36–13:39**

**Sprechtext.** Vielen Dank für Ihre Aufmerksamkeit.

**Anhang A00–A16:** Auf Folie 40 führt das Tabellenverzeichnis zu allen 63 gespeicherten Datensätzen. Die Rücksprünge bleiben in PDF und PowerPoint erhalten.

**Grundlagen:** HSG, *Cases IKT HS2026*, Fall A, Aufgaben 1–7; VL02 Prozessmodellierung, VL03 Datenmodellierung, VL04 Datenbanken und BI, VL05 Architektur und Integration. [HMRC: Electric Vehicle Excise Duty](https://www.gov.uk/government/publications/electric-vehicle-excise-duty-eved/electric-vehicle-excise-duty-eved) · [Deutsche Prozessmodelle](../diagrams/business_processes/) · [Deutsche Datenmodelle](../diagrams/er_diagram/) · [SQLite-Datenbank](../database/electromobility.db) · [Einnahmenabfrage](../database/queries/expected_revenue.sql) · [Abrechnungsabfrage](../database/queries/additional_tax.sql).
