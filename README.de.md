# komplettanalyse

**Ein Skill für [Claude Code](https://claude.com/claude-code), der dein ganzes Projekt prüft, nicht nur den letzten Diff.** Ein Fehler zählt nur mit Beleg: diese Eingabe, dieses falsche Ergebnis. Klare Fehler bekommen zuerst einen Test, der fehlschlägt, dann die Korrektur.

[English](README.md) · [Beispielbericht](de/beispiele/bericht.md) · [Gemessene Läufe (englisch)](docs/measurements.md) · [Alle Einzelheiten (englisch)](docs/details.md)

## Ausprobieren

In Claude Code, im eigenen Projekt:

```
/plugin marketplace add edy61/full-audit
/plugin install full-audit@full-audit
/full-audit:komplettanalyse medium nur lesen
```

Das berichtet nur, ändert keinen Code und nutzt höchstens 3 Helfer. Ohne `nur lesen` werden klare Fehler behoben.

Oder im Terminal über [skills.sh](https://skills.sh). Das installiert nur die englische Fassung, der Befehl heißt dann `/full-audit`:

```bash
npx skills add Edy61/full-audit
```

## Befehle

Als Plugin heißt der Befehl `/full-audit:komplettanalyse`, mit git eingerichtet nur `/komplettanalyse`:

```
/komplettanalyse                   fragt nach der Stufe
/komplettanalyse medium nur lesen  nur Bericht
/komplettanalyse large             Bericht, Korrekturen, Durchklicken
/komplettanalyse large kompakt     weniger Tokens
/komplettanalyse large 200k        erst ab 200k sparsam arbeiten
/komplettanalyse nur Segment 4     nur ein Teil des Projekts
/komplettanalyse weiter            letzten Lauf fortsetzen
```

| Stufe | Wofür | Höchstens Helfer |
|---|---|---|
| `medium` | schneller Blick, kleine Projekte | 3 |
| `large` | ein Projekt, das Leute benutzen | 25 |
| `ultra` | Geld, Gesundheit, persönliche Daten | 60 |

## Ehrliche Zahlen

- Vier volle Läufe auf öffentlichen Projekten: 106, 81, 74 und 163 Funde, davon 56, 32, 48 und 113 behoben.
- 30 zufällig gezogene Funde aus dem ersten Lauf: 17 echte Fehler, 11 richtig, aber klein, 2 nicht belegt oder kein Fehler.
- Ein einzelner Satz als Auftrag fand in einem Projekt etwa ein Drittel der Fehler für ein Zehntel der Tokens, den einzigen kritischen aber nicht.
- Ein voller Lauf ist teuer. Fang mit `medium` an.

## Sicherheit

Liest keine `.env`-Dateien, pusht nie, deployt nie. Kein eigener Server, keine Telemetrie. Notizen zu deinem Projekt bleiben in `~/.claude/`, außerhalb deines Repos.

Mit git einrichten: siehe [Einzelheiten](docs/details.md#install-with-git-instead).
