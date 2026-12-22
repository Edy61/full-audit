# Jagdtechniken und Fehlerklassen

Lesen allein findet wenig. Fehler findet, wer **eine Behauptung aufstellt und versucht, sie zu brechen**. Diese Datei bekommt jeder Lese- und Jagd-Agent mit.

## 1. Erst die Segment-Karte (vor jeder Suche)

Kurz aufschreiben, mit `Datei:Zeile`. Die Karte kommt in die Antwort.

- **Eingänge:** jede Route, jeder Befehl, Hintergrund-Job, Webhook, Event-Handler, Formular, jede öffentliche Funktion. Je Eingang: wer darf rufen, was kommt herein, was wird geprüft, was wird geschrieben, welche Nebenwirkung (Mail, Zahlung, Datei, fremder Dienst).
- **Daten:** Tabellen, Dateien, Cache, Zustand im Speicher. Wer schreibt, wer liest, wer löscht.
- **Zustände:** jedes Feld wie `status`, `state`, `phase`, jedes Flag-Paar. Alle Werte, alle Übergänge, wer sie auslöst.
- **Invarianten:** 3–8 Sätze, die immer gelten müssen („ein Auftrag hat höchstens einen Gewinner“, „Summe der Posten = Gesamtbetrag“, „nur der Besitzer sieht X“).
- **Vertrauensgrenzen:** wo kommen Daten von außen herein (Nutzer, fremde API, Datei, URL, Header, Webhook), wo gehen sie hinaus (HTML, SQL, Shell, Dateipfad, Mail, Log).
- **Nachbarn:** was das Segment von anderen erwartet und was andere von ihm erwarten.

## 2. Die Techniken

Jede Technik ist eine gezielte Frage an den Code. Alle durchgehen, die zum Segment passen.

1. **Invariante brechen.** Zu jeder Invariante der Karte: Gibt es einen Eingang oder eine Reihenfolge von Aufrufen, nach der sie nicht mehr gilt? Auch: zweimal derselbe Aufruf, Abbruch in der Mitte, zwei Nutzer zugleich.
2. **Zustands-Tabelle.** Zustände × Aktionen als Tabelle. Jede Zelle: erlaubt, verboten oder **nicht geprüft**. Nicht geprüfte Zellen sind Kandidaten (löschen nach Abschluss, zahlen nach Storno, zweimal bestätigen).
3. **Rechte-Matrix.** Rolle (Gast, Nutzer, fremder Nutzer, Admin) × Eingang × Besitz. Für jeden Eingang mit einer ID im Pfad oder Körper: Wird geprüft, dass das Objekt **diesem** Nutzer gehört? Auch bei Listen, Exporten, Dateien, Unter-Objekten.
4. **Grenzwerte.** Je Eingabe: leer, nur Leerzeichen, 0, negativ, riesig, Komma statt Punkt, Unicode, sehr lang, falscher Typ, fehlt ganz, doppelt. Je Liste: leer, ein Element, genau an der Seiten- oder Mengengrenze. Stimmt `<` gegen `<=`?
5. **Fehlerpfad gehen.** Je Aufruf nach außen (Datenbank, HTTP, Datei, Mail, Zahlung): Was passiert bei Fehler, Zeitüberschreitung, halber Antwort? Ist danach etwas halb geschrieben? Wird der Fehler verschluckt (`except: pass`, leeres `catch`, ignorierter Rückgabewert, fehlendes `await`)? Erfährt der Nutzer davon?
6. **Paare prüfen.** Anlegen/Löschen, Öffnen/Schließen, Sperren/Freigeben, Schreiben/Lesen, Kodieren/Dekodieren, Abonnieren/Abmelden. Jedes Feld, das geschrieben wird, wird auch gelesen – und umgekehrt. Wird beim Löschen alles Abhängige mit aufgeräumt?
7. **Doppelte Regel.** Dieselbe Grenze, Formel oder Prüfung an zwei Stellen (Oberfläche und Server, zwei Dienste, Code und Text). Nebeneinander legen. Jede Abweichung ist ein Fund.
8. **Aufrufer gegen Funktion.** Zu jeder nicht trivialen Funktion: Was liefert sie wirklich (auch `None`/`null`, leere Liste, Ausnahme)? Kommt jeder Aufrufer damit klar? Einheiten (Cent/Euro, Sekunden/Millisekunden, UTC/Ortszeit) gleich?
9. **Wettlauf durchdenken.** Jedes „erst lesen, dann schreiben“: Was, wenn zwischen beiden ein zweiter Prozess dasselbe tut? Zähler, Kontingente, „einmalig“-Aktionen, Jobs, die auf mehreren Prozessen laufen. Lokal oft nicht nachstellbar – dann am Code herleiten und die zwei Abläufe Zeile für Zeile aufschreiben.
10. **Variantensuche.** Zu jedem bestätigten Fund sofort: dasselbe Muster im ganzen Projekt suchen (grep nach Aufruf, Helfer, Formulierung). Ein Fehler hat fast immer Geschwister.
11. **Geschichte lesen.** Dateien, die oft geändert werden, und Stellen neben früheren Korrekturen (`git log -p` auf die Datei) zuerst und doppelt gründlich. Kein Verlauf dort, wo du liest (eine Kopie): die Brennpunkte aus dem Auftrag nehmen. Marker `TODO`, `FIXME`, `HACK`, `XXX`, auskommentierter Code, abgeschaltete Tests (`skip`, `xfail`, `.only`).
12. **Test umdrehen.** Zu jeder riskanten Zeile: Würde irgendein Test rot, wenn man die Bedingung umkehrt oder die Zeile löscht? Wenn nein: fehlender Test. Tests, die nichts prüfen (kein `assert`, nur Mock gegen Mock), zählen nicht.
13. **Probe schreiben.** Für jeden Verdacht, der sich lokal zeigen lässt: Wegwerf-Test, der den Fehler vorführt. Läuft er rot wie erwartet, ist der Fund **belegt**. Danach löschen, den Test-Text in die Antwort.

## 3. Fehlerklassen (Katalog)

Reihenfolge = Rang: richtig, sicher, hält unter Last, getestet, schnell, schlank.

**Logik und Daten**
- Falsches Ergebnis, vertauschte Bedingung, falscher Operator, Off-by-one, falsche Sortierung, falsche Voreinstellung.
- Null/leer nicht bedacht, Zugriff auf erstes/letztes Element einer leeren Liste, Division durch 0.
- Zahlen: Geld als Fließkomma, Rundung an zwei Stellen verschieden, Rundung vor statt nach der Summe, Überlauf, Prozent gegen Faktor, Brutto gegen Netto.
- Zeit: Zeitzone, Sommerzeit, Monatsende, „heute“ auf dem Server gegen „heute“ beim Nutzer, naive gegen bewusste Zeitstempel, Frist „bis einschließlich“.
- Text: Kodierung, Groß/Klein-Vergleich, Umlaute, führende/folgende Leerzeichen, gleiche Adresse in zwei Schreibweisen.

**Sicherheit**
- Fehlende Anmelde- oder Besitzprüfung (IDOR), Rolle nur in der Oberfläche geprüft, Massen-Zuweisung (Client setzt `role`, `price`, `user_id`).
- Injection: SQL, Shell, Pfad (`../`), Template, HTML/XSS, Header, offene Weiterleitung, SSRF bei vom Nutzer genannten URLs.
- Geheimnis im Code oder Log, Token ohne Ablauf, schwacher Zufall für Token, Vergleich nicht zeitkonstant, Passwort-Regeln nur im Client.
- Datei-Upload: Typ nur am Namen geprüft, keine Größengrenze, Ablage unter Nutzernamen, Ausführbares im öffentlichen Ordner.
- Fehlende Bremse (Rate-Limit) bei Anmeldung, Registrierung, Mail-Versand, teuren Abfragen. Auskunft über fremde Konten (Antwort verrät, ob eine Adresse existiert).
- Webhooks ohne Signaturprüfung oder ohne Schutz gegen Wiederholung. CSRF, CORS zu weit, Cookie ohne `HttpOnly`/`Secure`/`SameSite`.

**Datenverlust und Konsistenz**
- Mehrere Schreibvorgänge ohne Transaktion, Nebenwirkung (Mail, Zahlung) vor dem Speichern, kein Rückweg bei Teilerfolg.
- Löschen ohne Aufräumen der Abhängigen, verwaiste Dateien, harte Löschung, wo Aufbewahrung nötig ist.
- Migration: neue Spalte ohne Voreinstellung, Modell und Schema uneins, Migration nicht umkehrbar oder sperrt große Tabelle.

**Last und Nebenläufigkeit**
- Prüfen-dann-Schreiben, fehlende eindeutige Schlüssel, Job läuft in jedem Prozess, nicht idempotente Wiederholung (Webhook, Retry, Doppelklick).
- Abfrage je Zeile (N+1), Liste ohne Grenze oder Seiten, alles in den Speicher laden, fehlender Index auf Filter- oder Sortierspalte.
- Zustand im Prozess (Cache, Zähler, Sperre), der bei mehreren Prozessen geteilt sein müsste. Tabellen, Logs, Warteschlangen, die nur wachsen.
- Fehlende Zeitgrenze bei Aufrufen nach außen, blockierender Aufruf im asynchronen Code, nicht geschlossene Verbindungen oder Dateien.

**Schichten und Schnittstellen**
- Feldname, Typ, Pflicht/Optional, Einheit, Enum-Wert verschieden zwischen Oberfläche, API, Datenbank.
- Fehlercode oder Fehlertext, den der Client nicht behandelt. API ändert sich, alter Client bricht.
- Konfiguration: Variable im Code gelesen, aber nirgends gesetzt oder dokumentiert; Voreinstellung unsicher (Debug an, Geheimnis mit Standardwert).

**Oberfläche**
- Zustand fehlt: lädt, leer, Fehler, kein Recht, abgelaufen. Doppelklick sendet zweimal. Formular verliert Eingaben nach Fehler.
- Veraltete Anzeige nach Änderung, Rücktaste/Neuladen bricht den Ablauf, Link ins Leere, Überlauf bei langen Texten und schmaler Breite.
- Bedienbarkeit: Feld ohne Beschriftung, nur per Maus erreichbar, Fokus verloren, Kontrast, Fehler nur als Farbe.

**Tests**
- Riskante Logik ohne Test, Test ohne Aussage, Test hängt von Reihenfolge, Uhrzeit oder Netz ab, abgeschaltete Tests, Mock verdeckt den echten Fehler.

**Tempo** – nur echte Bremsen, mit Messung oder klarer Rechnung (Zahl der Abfragen, Größe der Daten).

**Schlank**
- Toter Code, ungenutzte Optionen/Flags/Abhängigkeiten, zwei Helfer für dasselbe, Eigenbau statt Standardbibliothek, Fast-Kopien, Funktion mit mehreren fremden Aufgaben.

**Texte**
- Tippfehler, Grammatik, Anrede gemischt, Zahlen-/Datums-/Währungsformat, Reste in fremder Sprache, uneinheitliche Begriffe, Fachwort ohne Erklärung, Text verspricht etwas, das der Code nicht tut.

## 4. Lücken: was fehlt?

Fehler stehen im Code. Lücken stehen **nicht** da – darum eine eigene Runde. Je Eingang der Karte fragen:

- Fehlt eine Prüfung (Eingabe, Recht, Besitz, Zustand, Größe, Bremse)?
- Fehlt ein Weg zurück (stornieren, abmelden, löschen, widerrufen, Fehler beheben)?
- Fehlt eine Rückmeldung (Bestätigung, Fehlertext, Mail, Benachrichtigung an die andere Seite)?
- Fehlt ein Zustand in der Oberfläche (lädt, leer, Fehler)?
- Fehlt Aufräumen (abgelaufene Token, verwaiste Dateien, alte Zeilen)?
- Fehlt eine Spur (Log oder Eintrag bei Geld, Rechten, Löschen)?
- Fehlt ein Test für den riskantesten Weg?
- Fehlt der Fall „zweimal“, „gleichzeitig“, „mittendrin abgebrochen“?

Eine Lücke ist nur dann ein Fund, wenn ein konkreter Fall zeigt, was dadurch schiefgeht. Sonst ist sie ein Wunsch.

## 5. Kein Fund

- Kein konkreter Fall („diese Eingabe → dieses falsche Ergebnis“).
- Steht in der Liste „Schon bekannt“.
- `shortcut:`-Kommentar mit genannter Grenze, die die angenommene Last nicht überschreitet.
- Geschmack, Stil, „man könnte“, „best practice“ ohne Schaden.
- „Ungenutzt“, ohne im ganzen Baum gesucht zu haben (Tests, Fixtures, Konfiguration, Templates, dynamische Aufrufe, Text).
- Ein Rahmenwerk oder eine höhere Schicht fängt den Fall nachweislich schon ab (Stelle nennen).
- Verhalten, das nur in Test- oder Entwicklungsmodus auftritt, außer es kann live aktiv werden.

## 6. Einstufung

**Schwere:** `kritisch` (Sicherheit, Geld, Datenverlust) · `hoch` (falsches Ergebnis oder Absturz im Hauptweg, bricht unter der angenommenen Last) · `mittel` (falsches Ergebnis, das ein normaler Nutzer mit üblicher Eingabe abseits des Hauptwegs bemerkt, jeder andere Absturz, unbemerkt veränderte Daten, fehlender Test für riskante Logik, Schichten uneins) · `niedrig` (Text, Darstellung, Schlankheit, seltene Abweichung ohne Schaden, Härtung ohne vorgeführten Schaden). Ein Absturz mit konkretem Fall ist nie `niedrig`. Bei einem falschen Ergebnis fragen: Wer gibt das ein, und was verliert er? Nur ungewöhnliche Eingabe und nichts verloren: `niedrig`. Im Zweifel die niedrigere Stufe: `hoch` nur, wenn ein normaler Nutzer auf dem Hauptweg den Fall auslöst.

**Beleg:** `belegt` (Probe läuft rot oder Fehler in der laufenden Anwendung gesehen) · `hergeleitet` (lückenlose Kette von Zeilen, lokal nicht nachstellbar – z. B. Wettlauf) · `Verdacht` (Rest; wird nicht als Fund gemeldet, nur als Liste am Ende).

**Art:** `KLARER FEHLER` (wird behoben) oder `ENTSCHEIDUNG` (Produkt, Recht, Umbau – nur Bericht).
