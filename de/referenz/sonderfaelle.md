# Sonderfälle

Nur lesen, wenn der Fall eintritt: Schalter `kompakt`, erster Lauf ohne Profil, fehlendes Werkzeug, Projekt ohne Git.

## Kompakt (Tokens sparen)

Schalter `kompakt`, mit jeder Stufe kombinierbar. Auch ohne das Wort einschalten, wenn der Nutzer sagt, er wolle sparen. Im Plan nennen, was dadurch wegfällt.

- **Kein Cluster, keine Themen-Jagd, keine zweite Runde.** Der Blind-Leser bleibt, er ist der billigste Schritt; danach, ab Stufe `large`, ein Leser je Segment (`medium` hat keine). Gegenprüfung macht nur der Haupt-Chat.
- **Brennpunkte zuerst.** Der Leser liest die Dateien aus dem Vorlauf (oft geändert, oft korrigiert, ohne Test) ganz, den Rest nur entlang der Wege. „Nicht gelesen“ wird nicht nachgeholt, sondern im Bericht genannt.
- **Schlanke Aufträge.** Aus `bekannt.md` nur die Zeilen des Segments. Der Agent liest aus `jagdtechniken.md` nur Abschnitt 2 und 5.
- **Kompakt-Format** (`referenz/auftraege.md`, Nr. 7): eine Zeile je Fund, höchstens 12, nichts unter `mittel`.
- **Kleinere Modelle:** Blind-Leser, Leser und Querschnitt `model: "sonnet"`, Profil-Erkundung `model: "haiku"`. Beheber bleibt `opus`.
- **Durchklicken:** ein Durchgang, Hauptrolle, Hauptweg – und nur, wenn Korrekturen die Oberfläche berühren.
- **Kurzer Bericht:** Muss und Sollte je Fund zwei Zeilen, Kann als Liste, kein Beispiel-Code.
- **Kurze Zwischenstände:** eine Zeile je Welle, sonst nichts.
- Die Haltung, die Beleg-Regel und Rot-dann-Grün gelten unverändert. Gespart wird an Breite und Worten, nie am Beleg.

## Profil erstellen (nur beim ersten Lauf)

Ein Explore-Agent liest und meldet, ändert nichts:
- **Art und Stack:** README, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, Manifeste (`package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`, `*.csproj`, `Package.swift`, `pubspec.yaml` …), Monorepo-Ordner.
- **Befehle:** Tests, Typprüfung, Linter, Build, Abhängigkeits-Prüfung – aus Skripten, `Makefile`, CI-Dateien. Nur Befehle, die es im Projekt wirklich gibt.
- **Starten:** `.claude/launch.json`, Dev-Server, Ports, wie Mails/Zahlungen/fremde Dienste lokal abgefangen werden.
- **Eingänge:** alle Routen, Befehle, Jobs, Webhooks, Seiten – als Liste mit Datei. Daraus entstehen die Segmente.
- **Projektregeln** und Helfer, die man nutzen muss.

**Last:** aus Deploy-Dateien ableiten (Prozesse, Datenbank live gegenüber Test, Cache, Warteschlangen). Unklar → einmal im Plan fragen, mit Vorschlag.

## Projekt ohne Git

`ka.py vorlauf`, `dateien` und `abdeckung` brauchen Git und enden mit 2. Im Projekt des Nutzers kein `git init` ausführen.
- **Name des Gedächtnis-Ordners:** der Name des Projektordners.
- **Vorlauf:** Dateien und Zeilen mit `find` und `wc -l` auflisten, Marker mit `grep -rn --exclude=".env*" --exclude="*.env" --exclude-dir=".env*"`. Eine Korrektur-Geschichte gibt es nicht; das in der Zeile `Vorlauf:` sagen. Von Hand prüfen, dass jede Quelldatei in einem Segment steht.
- **Vor der ersten Korrektur:** das Projekt (ohne Geheimnisse und Abhängigkeiten) in den Temp-Ordner kopieren. `diff -ruN -x ".env*" -x "*.env" -x <Abhängigkeits-Ordner> <kopie> <projekt>` ersetzt `git diff` für den Fix-Prüfer (`-N` zeigt neue und gelöschte Dateien; alles, was in der Kopie fehlt, bekommt ein eigenes `-x`, sonst steht sein Inhalt samt Geheimnissen im Diff), die Kopie ersetzt `git stash` für Rot-dann-Grün.
- **Laufbuch:** Status `behoben` und `-` als Commit in der Zeile selbst, keine Zeile `Behoben:`. `ka.py laufbuch` und `ka.py kontext` gehen wie immer.

## Ohne die Desktop-App

Fehlt ein Werkzeug, gilt der Ersatz – nie deshalb abbrechen:
- kein `propose_branch` / `change_directory` / `request_directory` → kurz in Worten fragen bzw. `cd`.
- kein eingebauter Browser → Chrome-Erweiterung (`mcp__claude-in-chrome__*`), sonst Durchklicken per `curl` und Tests; im Bericht unter „Nicht geprüft“ nennen.
- kein `Agent`-Werkzeug → dieselben Aufträge nacheinander selbst abarbeiten, Stufe `kompakt`.
- kein `python3` oder `ka.py kontext` findet kein Protokoll → ohne Messung weiterarbeiten und das Laufbuch nach jeder Welle fortschreiben.
- kein `python3` → die Befehle aus `scripts/ka.py` von Hand (`git log`, `git grep`, `git diff`, `wc -l`), immer ohne `.env`-Dateien.
