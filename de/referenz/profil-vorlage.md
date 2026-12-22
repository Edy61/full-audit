# Profil: <Projekt>

Pfad: `<pfad>`. Art: <Web/App/CLI/Bibliothek/Dienst>. Stack: <…>. Regeln: `<AGENTS.md o. ä.>`.

## Steckbrief (zuerst ausfüllen, mit Quelle je Zeile)
Zweck: <ein Satz>. Nutzer und Rollen: <…>. Auf dem Spiel: <Geld / persönliche Daten / Rechte / Gesundheit / Recht / nichts davon>. Reife: <live / Test / Prototyp>. Fremde Dienste: <…>. Unklar: <…>.

## Angenommene Last
<Zahl der Prozesse/Worker, Datenbank live gegenüber Test, Cache, Warteschlangen. Was lokal nicht nachstellbar ist.>

## Ausgangsstand
<Was vor und nach dem Lauf gezählt oder gesichert wird: Tabellen, Dateien, Datenbank-Datei.>

## Segmente (alle Schichten zusammen)

| # | Segment | Oberfläche | Server/Kern |
|---|---|---|---|

Format für `ka.py abdeckung`: je Segment eine Zeile, erste Zelle die Nummer; Dateien, Ordner und Muster in Backticks (`konto/*`, `auth.py`), Pfade ab der Projekt-Wurzel (`./main.py` für die Wurzel selbst).
Nicht im Umfang: <Dateien und Ordner in Backticks, die der Nutzer bewusst ausgelassen hat, oder ->
Wellen: <z. B. 1–3, 4–6, 7–9, Fundament, dann Querschnitt>
Sammeldateien, die nie als Ganzes vergeben werden: <…>

## Befehle
- Einzeltests: …
- Alle Tests / Typprüfung / Linter: …
- Schlussprüfung zusätzlich (Abhängigkeits-Prüfung, Build): …
- Wegwerf-Tests: `<Kopie des Projekts im Temp-Ordner>/_probe_<n>.<ext>`
- Neue Tests aus Korrekturen: `<pfad>/…audit<NN>…`

## Projektregeln
<Feste Vorgaben aus AGENTS.md/CLAUDE.md. Helfer, die man nutzen muss.>

## Themen für die Themen-Jagd
<Welche Themen aus referenz/auftraege.md hier zählen, plus eigene (z. B. Mails, Mandanten-Trennung).>

## Querschnitt (Zusatz)
<Begriffe, Regeln an mehreren Stellen, Rechtstexte gegen Code.>

## Durchklicken
<Server und Ports, Durchgänge je Rolle mit Schritten, Testkonten, Kniffe, erwartete Reste.>

## Nie
<Was in diesem Projekt zusätzlich verboten ist.>

## Deploy-Befehle (nur in den Bericht, der Nutzer führt sie aus)

## Stolpersteine
