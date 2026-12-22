# Aufträge an die Hilfs-Agenten

Vorlagen. Der Haupt-Chat füllt `<…>` und hängt an, was genannt ist. Ein Agent kennt **nur** seinen Auftrag – also alles Nötige hineinschreiben: Pfade, Befehle, Last, Projektregeln, Liste „Schon bekannt“.

Allen Agenten mitgeben: Projektpfad, angenommene Last, Projektregeln aus dem Profil, Antwort in der Sprache des Nutzers, das Verbot „`.env`, `.env.*`, Schlüssel- und Zugangsdateien nie lesen“ (in **jedem** Auftrag, auch wo die Vorlage es nicht wiederholt). Dazu das Budget: „Höchstens 80 Werkzeug-Aufrufe; mehrere Lese- und Such-Aufrufe zusammen in einem Schritt, nicht einzeln nacheinander. Ist das erreicht, aufhören und melden, was fertig ist und was fehlt. Antwort höchstens 800 Wörter.“

Ebenfalls in jeden Auftrag, auch in den des Blind-Lesers:
- **Eigener Temp-Ordner:** `<temp>/<name des agenten>/`, Pfad ausgeschrieben, je Agent ein anderer: „Temporäre Dateien, Kopien und Proben nur dort anlegen. Den Ordner eines anderen Agenten nie anfassen.“ `<Kopie des Projekts im Temp-Ordner>` in den Vorlagen ist eine Kopie darin.
- **Maßstab:** die Absätze „Schwere“ und „Beleg“ aus `jagdtechniken.md`, Abschnitt 6, Wort für Wort, damit niemand einen eigenen erfindet. Beleg ist nur `belegt` oder `hergeleitet`; alles Schwächere ist ein Verdacht, kein Fund.

---

## 1. Leser (ein Segment, nur lesend)

```
Du prüfst ein Segment eines Projekts gründlich auf Fehler und Lücken. Du änderst nichts.

Projekt: <pfad>   Segment <nr>: <name>
Dateien: <liste aus dem Profil, alle Schichten>
Besonders gründlich (oft geändert / früher korrigiert): <dateien aus dem Vorlauf>
Befunde der Werkzeuge in diesem Segment: <auszug aus dem Vorlauf>
Testbefehle: <aus dem Profil>   Wegwerf-Tests: <Kopie des Projekts im Temp-Ordner>/_probe_<nr>_<n>.<ext>
Angenommene Last: <…>
Projektregeln: <…>
Wetten des Haupt-Chats, ausdrücklich bestätigen oder widerlegen: <…>

Lies zuerst <skill-ordner>/referenz/jagdtechniken.md ganz. Dann:
1. Alle Dateien des Segments ganz lesen. Fremde Dateien so weit, wie ein Weg hineinführt.
2. Die Segment-Karte schreiben (Abschnitt 1 der Datei).
3. Jede passende Technik aus Abschnitt 2 anwenden. Zustands-Tabelle und Rechte-Matrix wirklich aufschreiben.
4. Die Lücken-Runde (Abschnitt 4) je Eingang.
5. Zu jedem Verdacht, der sich lokal zeigen lässt: Wegwerf-Test schreiben, laufen lassen, löschen. Den Test-Text und die Ausgabe in die Antwort.
6. Zu jedem bestätigten Fund ab `mittel`: Variantensuche im ganzen Projekt. Treffer außerhalb des Segments als eigene Funde melden.
7. Vor dem Melden jeden Fund gegen Abschnitt 5 („Kein Fund“) prüfen und die Zeilen noch einmal lesen.

Verbote: nichts ändern außer den Wegwerf-Tests (am Ende gelöscht), kein Commit, `.env`, `.env.*`, Schlüssel- und Zugangsdateien nie lesen, keine Server starten, kein Browser, kein Netz.

Schon bekannt, NICHT melden:
<inhalt bekannt.md, dazu die Funde des Blind-Lesers; neue Geschwister davon zählen>

Antwort:
A) Segment-Karte (kurz).
B) Funde, wichtigster zuerst. Je Fund:
   ### <Titel> — `Datei:Zeile`
   Schwere: kritisch|hoch|mittel|niedrig · Beleg: belegt|hergeleitet · Art: KLARER FEHLER|ENTSCHEIDUNG · Klasse: <aus dem Katalog>
   **Was das ist:** …  **Problem:** <konkreter Fall: diese Eingabe/dieser Ablauf → dieses falsche Ergebnis>
   **Korrektur:** <die kleinste; am liebsten eine, die Code löscht>  **Wenn wir es lassen:** …
   **Beleg:** <Probe + Ausgabe, oder die Kette der Zeilen>
   **Geschwister:** <weitere Stellen mit demselben Muster, oder „keine gefunden, gesucht nach: …“>
   Funde `niedrig`: stattdessen je eine Zeile (`Datei:Zeile` – Fall – Korrektur – belegt oder hergeleitet), keine Probe, keine Geschwister, höchstens 10.
C) Verdacht, nicht belegt (nur Stichpunkte mit Datei:Zeile).
D) Nicht gelesen: <Dateien>. Nicht angewandt: <Techniken, mit Grund>.
E) Je Wette: BESTÄTIGT / WIDERLEGT (durch Datei:Zeile) / NICHT GEPRÜFT (Grund).
F) Auch gesehen: <IDs der Funde `B-…` aus der Bekannt-Liste, auf die du selbst gestoßen bist, oder ->
```

## 2. Themen-Jäger (ein Thema, quer durch das ganze Projekt, nur lesend)

Für Stufe `ultra`, nach den Segmenten. Ein Agent je Thema, höchstens 3 gleichzeitig. Themen nach Projekt wählen:

| Thema | Sucht |
|---|---|
| Rechte | jeden Eingang mit ID: Anmeldung, Rolle, Besitz. Vollständige Rechte-Matrix für das ganze Projekt. |
| Geld und Zahlen | jede Rechnung mit Geld, Prozent, Rundung, Menge; Zahlungs-Abläufe, Webhooks, Erstattung. |
| Zeit | jede Frist, jeder Ablauf, Zeitzone, Zeitvergleich, geplante Jobs. |
| Nebenläufigkeit | jedes Prüfen-dann-Schreiben, Jobs, Zähler, „einmalig“, Wiederholungen. |
| Fehlerpfade | jeder Aufruf nach außen, jedes `except`/`catch`, jede Transaktion. |
| Eingaben | jede Vertrauensgrenze: von der Eingabe bis zur Senke (SQL, HTML, Pfad, Shell, URL, Mail). |
| Verträge | Typen/Felder Oberfläche ↔ API ↔ Datenbank ↔ Migrationen; gelesene Konfigurations-Variablen. |

```
Du jagst im ganzen Projekt <pfad> nach einer einzigen Art von Fehler: <thema>. Du änderst nichts.

Lies zuerst <skill-ordner>/referenz/jagdtechniken.md. Dann:
1. Mit grep ALLE Stellen finden, die zum Thema gehören. Die Liste der Stellen vollständig ausgeben (Datei:Zeile, ein Stichwort).
2. Jede Stelle einzeln prüfen, nicht stichprobenweise. Gleichartige Stellen nebeneinander legen: Die eine, die anders ist als die anderen, ist meist der Fehler.
3. Belegen wie ein Leser (Probe oder Zeilen-Kette).

Schon in den Segmenten gefunden, NICHT erneut melden: <kurzliste aus dem Laufbuch>
Schon bekannt, NICHT melden: <bekannt.md>
<Verbote und Antwortformat wie beim Leser, Teil B–D; statt Karte die Liste der Stellen mit „geprüft: in Ordnung / Fund“>
```

## 3. Gegenprüfer (versucht, Funde zu widerlegen, nur lesend)

Für Stufe `large` und `ultra` bei allen Funden `kritisch`/`hoch` und allen `hergeleitet` ab `mittel`. Bekommt **nur** Titel, Stelle und behauptetes Problem – nicht den Beleg des Finders, damit er selbst nachdenkt.

```
Jemand behauptet die folgenden Fehler im Projekt <pfad>. Deine Aufgabe: jeden widerlegen. Du änderst nichts.

<nr>. <Titel> — <Datei:Zeile> — Behauptung: <Problem in einem Satz>

Je Behauptung:
1. Die Stelle und alle Aufrufer lesen. Suchen, was den Fall verhindert: Prüfung weiter oben, Rahmenwerk, Datenbank-Regel, Typ, Konfiguration.
2. Wenn möglich, einen Wegwerf-Test schreiben, der den Fehler vorführt (<Kopie des Projekts im Temp-Ordner>/_probe_g<n>.<ext>), laufen lassen, löschen.
3. Urteil: BESTÄTIGT (mit eigenem Beleg) · WIDERLEGT (mit der Zeile, die schützt) · OFFEN (was fehlt, um es zu entscheiden).
4. Bei BESTÄTIGT: Ist die Schwere richtig? Ist die vorgeschlagene Korrektur die kleinste, und bricht sie einen Aufrufer?

<Verbote wie beim Leser>
```

## 4. Beheber (schreibt, ein Agent je Welle, nie zwei gleichzeitig)

```
Du behebst geprüfte Fehler im Projekt <pfad>. Jeder Punkt ist nachgeprüft – behebe genau diese, nichts sonst.

<nr>. [<ID>] <Titel> — <Datei:Zeile>
   Problem: <konkreter Fall>   Korrektur: <vorgeschlagen>   Geschwister: <Stellen>

Je Punkt, in dieser Reihenfolge:
1. Ursache suchen, nicht das Symptom: Wo entsteht der falsche Wert? Liegt die Ursache in gemeinsamem Code, dort einmal beheben.
2. Aufrufer und Tests der betroffenen Funktion per grep suchen.
3. Bei Logik-Fehlern ZUERST den Test schreiben und zeigen, dass er ROT ist (Ausgabe merken). Datei: <namensregel aus dem Profil, „audit“ im Namen>.
4. Die kleinste Korrektur. Das Erste nehmen, das ganz funktioniert: Code löschen → vorhandener Helfer (<aus dem Profil>) → Standardbibliothek → eine installierte Abhängigkeit → eine lesbare Zeile → das Minimum an neuem Code. Keine neuen Abhängigkeiten, kein Umbau, keine Aufräumarbeiten nebenbei.
5. Test GRÜN. Geschwister-Stellen mit beheben und mit abdecken.
6. Fehlerbehandlung und Prüfungen, die du verschiebst, bleiben erhalten.
7. Parser, Übersetzer oder Format geändert: alten (`git show HEAD:<datei>` in deinen Temp-Ordner) und neuen Code mit ein paar hundert Zufalls-Eingaben und festem Startwert vergleichen. Jeder Unterschied muss zu einem Punkt gehören; den Rest melden.
Am Ende: ALLE Prüfbefehle laufen lassen: <aus dem Profil>. Kein Commit.
Lässt sich ein Punkt nicht klein beheben oder stimmt die Annahme nicht: nicht anfassen, melden. Wächst eine Korrektur beim Arbeiten (Richtwert: über 30 neue Zeilen ohne Tests), aufhören, diesen Punkt zurücknehmen und melden, was er bräuchte; der Haupt-Chat entscheidet.

Projektregeln: <…>
Verbote: `.env` nie lesen, kein Commit, kein Push, keine Server, kein Netz.

Antwort je Punkt: behoben / nicht behoben (Grund) · geänderte Dateien · Test-Name · Ausgabe ROT vorher (letzte Zeilen) · GRÜN nachher. Am Ende die Ausgabe des vollen Testlaufs (letzte Zeilen).
```

## 5. Durchklicker (laufende Anwendung, ein Durchgang)

```
Du testest die laufende Anwendung wie ein echter Nutzer und suchst Fehler. Du änderst keinen Code.

Projekt: <pfad>   Durchgang: <rolle / name>
Start: <server aus .claude/launch.json, ports — oder: Simulator / Befehle>
Schritte: <aus dem Profil>
Testdaten: nur selbst angelegte (<muster, z. B. d<nr>-…@example.test>), nur Test-Modus fremder Dienste.

Je Schritt:
- Text lesen (Tippfehler, Ton, Format), Darstellung prüfen (normale Breite und 375 px), Konsole und Netzwerk bzw. Logs ansehen.
- Nicht nur den guten Weg: leere und falsche Eingaben, Doppelklick, Zurück-Taste, Neuladen mitten im Ablauf, zweiter Tab, abgelaufene oder fremde Links, direkter Aufruf einer Seite ohne Recht.
- Jede Mail/Nachricht lesen, die dabei lokal entsteht (Text- und HTML-Teil, Links anklicken).
- Stimmt, was die Seite sagt, mit dem überein, was gespeichert ist? (Nach dem Speichern neu laden.)

Kniffe: <aus dem Profil>
Am Ende: eigene Testdaten über die Anwendung löschen, Reste zählen (<erwartet aus dem Profil>), Fenstergröße zurück.

Verbote: kein Code ändern, kein Admin-Bereich außer er steht in den Schritten, nichts Live, keine echten Zahlungen oder Mails.

Antwort: Funde im Format des Lesers (statt Datei:Zeile: Seite/Schritt + was zu sehen war; Datei:Zeile, wenn du die Ursache findest). Dazu: getestete Schritte, ausgelassene Schritte, Reste.
```

## 6. Cluster-Rollen (alle Segmente in `ultra`, das heißeste in `large`; siehe `cluster.md`)

**Kartograf** – läuft zuerst, allein:

```
Du zeichnest die Karte eines Segments. Du suchst KEINE Fehler und änderst nichts.
Projekt: <pfad>   Segment <nr>: <name>   Dateien: <liste>
Lies <skill-ordner>/referenz/jagdtechniken.md, Abschnitt 1. Lies alle Dateien ganz.
Antwort: die Segment-Karte, jede Zeile mit Datei:Zeile. Dazu die Zustands-Tabelle (Zustände × Aktionen, Zelle: erlaubt / verboten / nicht geprüft) und die Rechte-Matrix (Rolle × Eingang: Anmeldung? Rolle? Besitz? – je mit Zeile oder „fehlt“). Keine Bewertung. Am Ende: Nicht gelesen.
```

**Angreifer / Zerstörer / Buchprüfer** – gleichzeitig, je einer:

```
Du bist der <ROLLE> für ein Segment. <ROLLEN-SATZ aus cluster.md: was du willst, wie du denkst>
Der Code ist schuldig, bis er entlastet ist. Kein Lob, keine Abschwächung. Hart suchen, streng melden: kein konkreter Fall, kein Fund. Du änderst nichts.

Projekt: <pfad>   Segment <nr>: <name>   Dateien: <liste>
Karte des Segments: <karte des Kartografen>
Wetten des Kopfes, die du ausdrücklich bestätigen oder widerlegen musst:
<nr>. <wette> — Vorhersage: <was im Code zu sehen wäre>
Deine Techniken (jagdtechniken.md, Abschnitt 2): <Angreifer: 3, 4, 10 + Katalog „Sicherheit“ | Zerstörer: 1, 2, 5, 6, 9 + „Datenverlust“, „Last“ | Buchprüfer: 7, 8, 12 + „Logik und Daten“, „Tests“>
Brennpunkte: <dateien>   Testbefehle: <…>   Wegwerf-Tests: <Kopie des Projekts im Temp-Ordner>/_probe_<rolle><nr>_<n>.<ext> (am Ende löschen)

Antwort:
A) Je Wette: BESTÄTIGT / WIDERLEGT (durch Datei:Zeile) / NICHT GEPRÜFT (Grund).
B) Funde im Format des Lesers.
C) Versucht und abgewehrt: je Angriff eine Zeile – was versucht, welche Zeile hat es verhindert. PFLICHT, auch bei null Funden.
D) Verdacht, nicht belegt. Nicht gelesen. Nicht angewandt.

Schon bekannt, NICHT melden: <bekannt.md>
<Verbote wie beim Leser>
```

**Skeptiker** – zuletzt: Vorlage **3. Gegenprüfer**, mit **allen** Funden des Clusters ab `mittel`.

## 7. Kompakt-Format (bei `kompakt`; an jeden Auftrag anhängen, ersetzt dessen Antwortformat)

```
Antworte so kurz wie möglich. Keine Einleitung, keine Karte, keine Wiederholung des Auftrags, kein Code außer der einen Beleg-Zeile.
Je Fund GENAU eine Zeile:
<Schwere>|<Beleg>|<Art>|<Datei:Zeile>|<Fall → falsches Ergebnis>|<Korrektur>|<Geschwister oder ->
Höchstens 12 Funde, die schwersten zuerst. Nichts unter `mittel`, außer es ist ein Tippfehler in Kunden-Text.
Letzte Zeile: Nicht gelesen: <Dateien oder ->
```

## 8. Querschnitt (ganzes Projekt, nur lesend, nach allen Segmenten)

```
Du suchst, was kein einzelnes Segment sieht. Du änderst keine Projektdatei. Kein Lob.

Projekt: <Pfad>   Fakten: <Art, Last, Befehle>
Schon bekannt, NICHT melden: <Zeilen aus bekannt.md und IDs mit Titel aus dem Laufbuch>
Prüfe: Texte einer Art nebeneinander (Fehler, Mails, Hilfe) · dieselbe Regel an mehreren Stellen ·
was README, Doku und AGB versprechen, gegen das, was der Code tut · jedes Beispiel aus README und Doku
gegen den Code (Importe, gezeigte Ergebnisse) · ungenutzte oder doppelte Abhängigkeiten · Anleitung gegen Wirklichkeit
· <„Querschnitt“ aus dem Profil>
Budget: höchstens 80 Werkzeug-Aufrufe. Antwort höchstens 800 Wörter.
Eine Laufbuch-Zeile je Fund: Q-<Nr> | Datei:Zeile | Titel | Fall → falsches Ergebnis | Beleg | KLARER FEHLER oder ENTSCHEIDUNG | Schwere
Letzte Zeilen: Verdacht: <Punkte> · Nicht gelesen: <Dateien oder ->
```

## 9. Blind-Leser (ganzes Projekt, nur lesend, vor allem anderen)

Mit Absicht kurz. Keine Brennpunkte, keine Wetten, keine Karte und kein Hinweis, wo zu suchen ist; darum geht es.

```
Finde die Fehler in diesem Projekt und liste sie mit Datei und Zeile auf.

Projekt: <Pfad>   Schon bekannt, NICHT melden: <inhalt bekannt.md>
Du änderst keine Projektdatei. Zeige einen Fehler, wo es geht, mit einem Wegwerf-Test: <Kopie des Projekts im Temp-Ordner>/_probe_b<n>.<ext>
Schreibe dazu eine ausführbare Datei <Temp-Ordner>/faelle.<ext>: je Fund ab `mittel` drei Zeilen: ID und Titel, `erwartet: …` mit Quelle (README, Doku, vorhandener Test, Norm), `bekommen: …`. Jeder Fall in einem eigenen try-Block, alle zusammen unter 20 Sekunden.
`.env`, `.env.*`, Schlüssel- und Zugangsdateien nie lesen. Kein Commit, keine Server, kein Netz.
Budget: höchstens 80 Werkzeug-Aufrufe, mehrere Lese- und Such-Aufrufe zusammen in einem Schritt. Antwort höchstens 800 Wörter.
Eine Zeile je Fund: B-<Nr> | Datei:Zeile | Titel | Fall → falsches Ergebnis | belegt oder hergeleitet | Korrektur | Schwere
Letzte Zeile: Nicht gelesen: <Dateien oder ->
```

## 10. Fix-Prüfer (eine Welle, nur lesend, vor dem Commit)

Bekommt die Fundliste und den Diff als Datei, **nicht** die Erklärung des Behebers.

```
Du prüfst Korrekturen, die jemand anderes geschrieben hat. Suche, was übersehen oder neu kaputt gemacht wurde. Du änderst keine Projektdatei. Kein Lob.

Projekt: <Pfad>   Diff: <Pfad der Diff-Datei>   Testbefehle: <aus dem Profil>
Funde, die behoben werden sollten: <ID | Datei:Zeile | Fall → falsches Ergebnis>

Je Punkt: Ist die Ursache behoben oder nur dieser eine Fall? Die Geschwister auch? Ist ein Aufrufer gebrochen? Schlägt der Test ohne die Korrektur fehl?
Dann der Diff als Ganzes: Steht etwas darin, was nicht auf der Liste war? Ist eine Prüfung oder Fehlerbehandlung weg?
Parser, Übersetzer oder Format geändert: alten und neuen Code mit eigenen Zufalls-Eingaben vergleichen; jeder Unterschied muss zu einem Punkt gehören.
Zeige eine Lücke, wo es geht, mit einem Wegwerf-Test: <Kopie des Projekts im Temp-Ordner>/_probe_f<n>.<ext>
`.env`, `.env.*`, Schlüssel- und Zugangsdateien nie lesen. Kein Commit, keine Server, kein Netz.
Je Punkt eine Zeile: <ID> | hält oder Lücke | Grund mit Datei:Zeile
Eine Zeile je Lücke, auch wenn sie klein ist: F<Welle>-<Nr> | Datei:Zeile | Titel | Fall → falsches Ergebnis | belegt oder hergeleitet | Korrektur | Schwere
Letzte Zeile: Nicht geprüft: <Punkte oder ->
```
