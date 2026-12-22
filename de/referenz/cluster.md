# Das Cluster: mehrere Gegner je Segment, ein Kopf

Ein einzelner Leser ist höflich zum Code. Ein Cluster ist es nicht. Statt eines Agenten je Segment arbeiten mehrere mit **gegensätzlichen Aufträgen** an demselben Code, und der Haupt-Chat (der Kopf) denkt vor und nach jeder Welle in einer festen Schleife.

Gilt in Stufe `ultra` für alle Segmente, in `large` nur für das heißeste Segment (Geld, Rechte, Daten). Mit `kompakt` gibt es kein Cluster.

## Haltung (gilt für alle, immer)

- **Der Code ist schuldig, bis er entlastet ist.** Nicht „sieht gut aus“, sondern „ich habe X, Y, Z versucht und es hielt“.
- **Nichts beschönigen.** Kein Lob, kein „insgesamt solide“, kein „könnte eventuell“. Ein Fehler heißt Fehler. Schlechter Code heißt schlecht, mit Grund.
- **Hart, aber belegt.** Aggressiv suchen, streng melden. Härte ohne Beleg ist Lärm und wird verworfen wie jeder andere unbelegte Fund.
- **Kein Segment ist sauber.** Meldet ein Agent null Funde, muss er aufschreiben, welche Angriffe er versucht hat und woran jeder gescheitert ist (`Datei:Zeile` der Abwehr). Ohne diese Liste gilt das Segment als nicht geprüft.
- **Die unbequeme Frage zuerst:** Was ist das Schlimmste, das hier passieren kann – und wer hindert mich daran?

## Die Rollen

Alle nur lesend, alle bekommen die Segment-Karte. Vorlagen in `auftraege.md` (Nr. 6).

| Rolle | Auftrag | Denkt wie |
|---|---|---|
| **Kartograf** | Schreibt die Segment-Karte (Eingänge, Daten, Zustände, Invarianten, Vertrauensgrenzen). Läuft zuerst, allein. Sucht keine Fehler. | Ein Neuer, der alles aufzeichnet. |
| **Angreifer** | Will stehlen, fälschen, fremde Daten sehen, kostenlos nutzen, andere aussperren. Rechte-Matrix, Eingaben bis zur Senke, Massen-Zuweisung, Bremsen, Token, Uploads. | Ein böswilliger Nutzer mit Zeit. |
| **Zerstörer** | Will Daten kaputt machen, ohne böse zu sein: doppelt klicken, mittendrin abbrechen, zwei Tabs, zwei Prozesse, Fehler des fremden Dienstes, volle Platte, Grenzwerte, Zeitzonen. Zustands-Tabelle, Fehlerpfade, Wettläufe, Paare. | Murphy. |
| **Buchprüfer** | Rechnet alles nach: Geld, Zähler, Summen, Rundung, Fristen. Legt jede doppelte Regel nebeneinander. Prüft, ob Tests wirklich etwas prüfen (Test umdrehen). | Ein Prüfer, der dem Ergebnis nicht traut. |
| **Skeptiker** | Bekommt die Funde der anderen **ohne deren Beleg** und versucht, jeden zu widerlegen. Läuft zuletzt. | Der Verteidiger des Codes. |

Reihenfolge je Segment: Kartograf → Angreifer, Zerstörer, Buchprüfer gleichzeitig → Kopf sammelt → Skeptiker. Segmente ohne Geld und Zahlen brauchen keinen Buchprüfer; reine Text-Segmente kein Cluster.

## Der Kopf: die Denkschleife

Der Haupt-Chat ist nicht Postbote. Vor und nach jeder Welle, schriftlich im Laufbuch:

**Vor der Welle – Hypothesen**
1. Karte und Brennpunkte lesen. Dann **5 Wetten** aufschreiben: „Wenn dieses Segment kaputt ist, dann am ehesten so: …“. Konkret, mit Stelle.
2. Zu jeder Wette die **Vorhersage:** Was müsste im Code zu sehen sein, wenn sie stimmt? Was, wenn nicht?
3. Jede Wette einer Rolle in den Auftrag schreiben. Die Rolle muss sie ausdrücklich bestätigen oder widerlegen.

**Nach der Welle – Urteil**
4. Jede Wette: bestätigt, widerlegt (durch welche Zeile), oder **nicht geprüft**. Nicht geprüft heißt nachfassen, nicht abhaken.
5. **Widersprüche** zwischen Rollen suchen (Angreifer: „keine Besitzprüfung“, Skeptiker: „Prüfung in Zeile 40“). Selbst nachlesen, entscheiden, Beleg notieren.
6. **Überraschungen** ernst nehmen: Ein Fund, den keine Wette vorhergesagt hat, zeigt ein falsches Bild vom Code. Was sagt er über die anderen Segmente? Neue Wetten für die nächste Welle.
7. **Die Lücken-Frage:** Was hat niemand geprüft? Welche Rolle hat welche Technik ausgelassen? Welcher Eingang der Karte taucht in keinem Bericht auf? Diese Reste gehen in einen Nach-Auftrag.
8. **Muster:** Derselbe Fehler zum zweiten Mal → sofort Variantensuche im ganzen Projekt, nicht erst am Ende.

**Vor dem Bericht – Gegenrede**
9. Den eigenen Bericht angreifen: Welcher Fund würde vor dem Autor des Codes nicht bestehen? Der fliegt raus oder bekommt mehr Beleg. Welches Urteil ist weicher formuliert als der Beleg hergibt? Schärfen.

## Urteil ohne Schminke

Der Bericht bekommt je Segment und für das ganze Projekt eine Note. Sie folgt den Funden, nicht dem Gefühl:

| Note | Bedeutung |
|---|---|
| **A** | Angriffe versucht, nichts von Gewicht gefunden. Riskante Logik getestet. |
| **B** | Nur `mittel`/`niedrig`. Kein Schaden im Hauptweg. |
| **C** | Mindestens ein `hoch`, oder riskante Logik ohne Test. |
| **D** | Mindestens ein `kritisch`, oder mehrere `hoch` mit demselben Muster. |
| **F** | Kritisches, das jeder Nutzer auslösen kann (fremde Daten, Geld, Datenverlust). Nicht live lassen. |

Die Note gilt für den Stand **vor** den Korrekturen und daneben für den Stand **danach**. Eine Zeile Begründung, keine Abschwächung.
