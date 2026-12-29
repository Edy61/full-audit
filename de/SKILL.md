---
name: komplettanalyse
description: Komplettanalyse eines beliebigen Projekts (Web, Backend, App, CLI, Bibliothek, jede Sprache) – Code in Segmente teilen, je Segment Karte, Invarianten, Zustands-Tabelle und Rechte-Matrix aufstellen, gezielt Fehler und Lücken jagen, jeden Fund belegen und gegenprüfen, klare Fehler mit Test rot→grün beheben, die laufende Anwendung durchklicken, Bericht. Merkt sich je Projekt Aufteilung und offene Entscheidungen. Nutzen bei „Komplettanalyse“, „prüfe den ganzen Code“, „teste jedes Segment durch“, „finde alle Fehler“, „Audit des ganzen Projekts“, /komplettanalyse.
---

# Komplettanalyse

Ein ganzes Projekt gründlich prüfen: Stück für Stück, alle Schichten zusammen, jeden Fund belegen, klare Fehler beheben, Rest als Entscheidung berichten.

Zusatz des Nutzers: $ARGUMENTS

Der Zusatz gilt vor dem Standard. Mögliche Angaben: Projektpfad · Stufe (`medium`, `large`, `ultra`) · Kontext-Grenze (`150k`, `200k`, `300k`, `500k`) · `kompakt` (Tokens sparen) · Ausschnitt („nur Segment 4“, „nur Sicherheit“) · „nur lesen“ (nichts beheben) · „auch Kleines“ (Funde `niedrig` auch nachprüfen und beheben) · „weiter“ (letzten Lauf fortsetzen).

## Grundsätze

- **Kein konkreter Fall, kein Fund.** Jeder Fund nennt die Eingabe oder den Ablauf und das falsche Ergebnis. Am besten mit einem Test, der es vorführt.
- **Jagen statt lesen.** Erst die Karte des Segments, dann gezielte Fragen an den Code (`referenz/jagdtechniken.md`).
- **Zwei Augenpaare.** Wer findet, prüft nicht ab. Wer behebt, gibt nicht frei. Der Haupt-Chat liest jeden Fund ab `mittel` und jeden Diff selbst nach.
- **Rot, dann grün.** Eine Logik-Korrektur beginnt mit einem Test, der rot ist, und endet mit demselben Test in grün.
- **Ein Fehler hat Geschwister.** Zu jedem bestätigten Fund dasselbe Muster im ganzen Projekt suchen.
- **Schuldig, bis entlastet. Nichts beschönigen.** Kein Lob, kein „insgesamt solide“, kein „könnte eventuell“. Hart suchen, streng melden. Wer nichts findet, schreibt auf, was er versucht hat und welche Zeile es abgewehrt hat (`referenz/cluster.md`, „Haltung“ – gilt in jeder Stufe).
- **Zählen lassen, nicht zählen.** Alles Mechanische macht `scripts/ka.py`, kein Agent.
- **Klare Fehler gleich beheben.** Geschmacks-, Produkt- und Rechtsfragen nur in den Bericht, Funde `niedrig` ebenso.

## Feste Entscheidungen (nicht neu fragen)

- Der Haupt-Chat teilt auf, schreibt die Aufträge, prüft nach, liest Diffs, speichert, schreibt den Bericht. Hilfs-Agenten (`Agent`, `subagent_type: "general-purpose"`, `model: "opus"`, wenn das Profil nichts anderes nennt) lesen, jagen, beheben, klicken.
- Alles in diesem einen Chat. Keine Neben-Sitzungen. Agenten nur kurz, danach geschlossen.
- Höchstens 3 lesende Agenten gleichzeitig, im Hintergrund. **Nie zwei Schreiber gleichzeitig.** Lesende Agenten ändern keine Projektdatei, auch nicht kurz für eine Probe: Proben laufen in einer Kopie in einem Temp-Ordner, dessen Pfad fest im Auftrag steht. Während ein Beheber schreibt, liest kein Agent denselben Code.
- Antworten in der Sprache des Nutzers, kurze einfache Sätze. Nach jeder Welle eine Zeile zum Stand.

## Stufen

Drei Größen, der Nutzer wählt. Jede enthält die kleinere. Die Namen sind in beiden Sprachen gleich.

| Stufe | Wofür | Was läuft | Höchstens Helfer |
|---|---|---|---|
| `medium` | schneller Blick, kleine Projekte | Vorlauf, Blind-Leser (A0) über das ganze Projekt, Nachprüfen durch den Haupt-Chat allein (B), eine Korrektur-Welle, kurzer Bericht. Keine Segmente, kein Querschnitt, kein Gegenprüfer, kein Fix-Prüfer, kein Durchklicken. | 3 |
| `large` | ein Projekt, das Leute benutzen | Alles von Vorlauf bis Bericht: ein Leser je Segment, Querschnitt, Gegenprüfer, Korrekturen mit Fix-Prüfung, Durchklicken. Höchstens 8 Segmente, **Cluster** nur für das heißeste (Geld, Rechte, Daten). Ohne Themen-Jagd. | 25 |
| `ultra` | Geld, Gesundheit, persönliche Daten, vor einer großen Veröffentlichung | Alles aus `large`, dazu das **Cluster für jedes Segment** (höchstens 8) (Kartograf, Angreifer, Zerstörer, Buchprüfer, Skeptiker), Denkschleife des Kopfes mit Wetten vor jeder Welle, Themen-Jagd quer durchs Projekt, zweite Runde für Segmente mit vielen Funden. | 60 |

- **Keine Stufe genannt:** die drei im Plan mit je einer Zeile zeigen, eine empfehlen und den Nutzer wählen lassen. Unter 5.000 Zeilen `medium` empfehlen, wenn weder Geld noch persönliche Daten im Spiel sind, sonst `large`; `ultra` nur, wenn ein Fehler schweren Schaden anrichten würde. Ist niemand da zum Fragen: die Empfehlung nehmen, nie `ultra`.
- **Die Helfer-Zahl ist eine feste Grenze**, Beheber und Prüfer zählen mit. In der Zeile `Stand:` des Laufbuchs mitzählen. Genug für die Korrekturen und ihre Prüfung aufheben. Ist sie verbraucht, bleibt der Rest `offen`, das Schwerste wird zuerst behoben, und der Bericht nennt es. Stufe oder Grenze nie selbst anheben; das macht nur der Nutzer.
- **`medium` im Einzelnen:** Das Profil besteht aus Steckbrief, Befehlen und einer Segment-Zeile für das ganze Projekt; über 4.000 Zeilen markiert `abdeckung` diese Zeile mit `SPLIT` und endet mit Exit 1, das ist hier erwartet – es zählen nur Dateien ohne Segment. Im Laufbuch steht `Wetten: keine (medium)`. Der Haupt-Chat liest die Fall-Datei des Blind-Lesers und führt sie aus, prüft die genannte Quelle jedes erwarteten Ergebnisses, liest die Zeilen nach, wo es keinen Fall gibt, und liest den ganzen Diff selbst. Was er weder ausführen noch nachlesen kann, steht im Bericht als „Verdacht“. Höchstens zwei Beheber nacheinander. Der Bericht hat Zahlen, Behoben, Deine Entscheidung, eine Note, Nicht geprüft – und sagt, dass dies der schnelle Blick war.
- „Nur lesen“ geht in jeder Stufe und lässt die Korrekturen und das Durchklicken weg (C und D); Schlussprüfung, Bericht und Gedächtnis (E) bleiben.

**Kleines Projekt** (`ka.py vorlauf` meldet `size: small`, unter 5.000 Zeilen ohne Tests): Jeder Helfer kostet je Schritt mehr Tokens Sockel, als der ganze Code lang ist. Deshalb in `large`: höchstens 4 Segmente, der Blind-Leser, ein Leser je Segment, kein Cluster, der Haupt-Chat schreibt das Profil selbst, eine Gegenprüf-Runde für alle Funde zusammen (so viele Gegenprüfer nacheinander, wie die Grenze von 15 Behauptungen verlangt), eine Korrektur-Welle nach dem Lesen mit ihrer Fix-Prüfung, ein Durchklick-Durchgang und eine zweite Korrektur-Welle nur für klare Fehler, die er findet. In `ultra` bleibt es bei 4 Segmenten, aber jedes bekommt sein Cluster; im Plan sagen, dass das ein Vielfaches kostet. `size:` misst das ganze Projekt; hat der Nutzer nur einen Teil gewählt, entscheiden die Zeilen dieses Teils (`ka.py abdeckung` zeigt sie).

### Kompakt (Tokens sparen)

Schalter `kompakt`, mit jeder Stufe kombinierbar. Auch ohne das Wort einschalten, wenn der Nutzer sagt, er wolle sparen. Dann vor dem Plan den Abschnitt „Kompakt“ in `referenz/sonderfaelle.md` lesen und im Plan nennen, was wegfällt. Haltung, Beleg-Regel und Rot-dann-Grün gelten unverändert.

## Kontext-Grenze: 150.000 Tokens, wenn der Nutzer nichts anderes wählt (Pflicht, jede Stufe)

Jeder Schritt bezahlt den ganzen bisherigen Kontext noch einmal. Ein Chat mit 300.000 Tokens kostet je Schritt doppelt so viel wie einer mit 150.000. Ohne Grenze fällt der größte Teil der Tokens eines langen Laufs in den späten, teuren Schritten an – beim Haupt-Chat wie bei den Helfern. Ein sehr voller Chat arbeitet auch weniger sorgfältig. Deshalb gibt es eine Grenze für den Haupt-Chat **und** für jeden Helfer.

**Die Grenze des Haupt-Chats wählt der Nutzer**, wie die Stufe: `150000` (Standard, empfohlen: am günstigsten, am sorgfältigsten), `200000`, `300000` oder `500000` (seltener unterbrochen, aber jeder Schritt kostet mehr). Nicht genannt: die vier im Plan in einer Zeile zusammen mit der Stufe zeigen, `150000` empfehlen und den Nutzer wählen lassen; ist niemand da zum Fragen: `150000`. Die Wahl als `Kontext-Grenze: <Zahl>` ins Laufbuch schreiben; `ka.py laufbuch` liest sie dort und gibt sie an das Modul weiter. Ändert der Nutzer sie im Lauf: die Zeile ändern, `ka.py laufbuch` aufrufen. Nie selbst anheben. Helfer bleiben immer bei 150.000. Ist das Fenster des Modells oder `CLAUDE_CODE_AUTO_COMPACT_WINDOW` kleiner als die Wahl, verdichtet Claude Code von selbst früher; das im Plan sagen.

**Haupt-Chat**
- **Messen:** `python3 <skill-ordner>/../scripts/ka.py kontext <grenze>` im Arbeitsverzeichnis der Sitzung – einmal nach jeder Welle, nicht öfter (jede Messung ist selbst ein Schritt). Verdichten bringt den Chat nur bis auf einen Sockel herunter (Werkzeuge, Skills, Zusammenfassung); vor dem ersten Verdichten ist der Sockel der erste Schritt des Chats. Die Grenze ist jedes Mal die gewählte. Nur wenn Sockel plus 20.000 darüber liegt, gilt dieser Wert, sonst würde der Chat endlos verdichten; das Skript rechnet das selbst und nennt die Grenze in der Ausgabe.
- **Automatisches Verdichten:** Das Modul `hooks/compact.ts` des Skills prüft die Größe nach jedem Schritt des Haupt-Chats. An der Grenze trägt ein Werkzeug-Ergebnis den Hinweis „automatic compaction is ready“. Dann sofort das Laufbuch fortschreiben (Zeile `Stand:` wie unten) und den Zug mit einer kurzen Zeile beenden, auch mitten in einer Welle. Das Modul verdichtet den Chat und lässt den Lauf von selbst weitergehen. Nur dafür darf ein Zug zum Verdichten enden. Vor dem ersten Verdichten zählt das Modul den Sockel als 0, seine Grenze ist dann also immer die gewählte. `ka.py laufbuch` schaltet es ein; `ka.py laufbuch <lauf.md> schluss` (sobald es `RUN CLOSED` ausgibt, die letzte Zeile also nicht abschneiden und die Ausgabe nicht in eine Datei umleiten) und ein Zug, den der Nutzer oder ein Fehler abbricht, schalten es aus. Nach einem Abbruch beim Weitermachen deshalb zuerst `ka.py laufbuch` aufrufen.
- **Über der Grenze (Exit 1) ohne diesen Hinweis: nicht anhalten.** Laufbuch sofort fortschreiben; die Zeile `Stand:` nennt Phase, Welle, nächsten Schritt und laufende Agenten. Dann weiterarbeiten, aber schlank (Fund-Zeilen und Diffs gehen an Gegenprüfer und Fix-Prüfer, statt hier gelesen zu werden; der Bericht nennt das unter „Nicht geprüft“): nichts mehr selbst lesen, was ein Helfer lesen kann, und je Schritt nur noch Laufbuch-Zeilen. Verdichtet wird von Claude Code selbst, mitten im Zug und ohne Eingabe, sobald sein Auslösepunkt erreicht ist (siehe „Ohne das Modul“). Der Chat selbst kann `/compact` nicht auslösen. Deshalb den Nutzer nie darum bitten und ohne den Hinweis den Zug nie dafür beenden.
- **Nach dem Verdichten** (der Kontext beginnt mit einer Zusammenfassung, `ka.py kontext` zeigt sie in der Zeile `compactions:`) ohne Rückfrage weiterarbeiten: `lauf.md` lesen und bei `Stand:` fortsetzen, nicht aus der Zusammenfassung.
- **Schlank bleiben:** Ausgaben kürzen (`| tail`, `| head`, `grep -c`). Keine Datei ganz lesen, die ein Agent lesen kann. Agenten-Antworten nicht wiederholen, sondern sofort als Zeilen ins Laufbuch. Was mehrere Aufträge teilen (Steckbrief, Befehle, Regeln, Karte, Fundliste, Diff), einmal als Datei in den Temp-Ordner schreiben; die Aufträge nennen nur den Pfad.

**Helfer-Agenten** (hier fällt das meiste an)
- **Klein schneiden:** Beheber höchstens 10 Punkte je Agent, Fix-Prüfer höchstens 15 (mehrere dürfen gleichzeitig laufen, jeder nur mit dem Diff seiner Punkte), Durchklicker höchstens 12 Schritte je Agent; bei einer Bibliothek ist ein Schritt eine Doku-Seite, höchstens 3 Seiten je Agent. Mehr Arbeit → mehrere Agenten **nacheinander**, weiter ein Commit je Welle. Eine Welle ist nicht ein Agent: Innerhalb der Helfer-Grenze der Stufe wird jeder klare Fehler der Liste behoben, keiner wird zur `Entscheidung`, weil ein Paket voll war.
- **Budget in jeden Auftrag:** „Höchstens 80 Werkzeug-Aufrufe, mehrere Lese- und Such-Aufrufe zusammen in einem Schritt statt einzeln nacheinander. Ist das erreicht: aufhören und melden, was fertig ist und was fehlt.“ Den Rest bekommt ein frischer Agent. Jeder Schritt eines Helfers kostet je nach Rechner 50.000 bis 85.000 Tokens Sockel, bevor er etwas liest – halb so viele Schritte, halbe Kosten.
- **Kurze Antwort:** höchstens 800 Wörter, Funde als Laufbuch-Zeilen, Beleg je Fund höchstens 5 Zeilen.
- **Nachsehen:** `ka.py kontext` listet die letzten Agenten, die über der Grenze lagen (`AGENT OVER LIMIT`). Die nächste Welle bekommt entsprechend weniger je Agent.

**Ohne das Modul** (älteres Claude Code oder Module abgeschaltet): Die Umgebungsvariable `CLAUDE_CODE_AUTO_COMPACT_WINDOW=150000` (oder die gewählte Grenze) lässt Claude Code selbst dort verdichten (laut Doku der Auslösepunkt; kleinster erlaubter Wert 100000). Sie gilt für jeden Chat, nicht nur für Analysen, und auch für die Helfer. `ka.py kontext` zeigt ihn in der Zeile `auto-compact:`. Fehlt das Modul und steht der Wert nicht oder höher, im Plan einmal sagen, bei welchem Stand dann erst verdichtet wird und wie man ihn setzt (`"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "150000"}` in `~/.claude/settings.json`, danach einen neuen Chat öffnen). Liegt der Chat schon beim Start über der Grenze, im Plan einen neuen Chat empfehlen. Nie selbst in die Einstellungen schreiben. Der Lauf geht in jedem Fall ohne Halt weiter.

## Projekt-Gedächtnis

Je Projekt ein Ordner außerhalb des Skills: `~/.claude/komplettanalyse/projekte/<name>/`, `<name>` = Ordnername der Haupt-Arbeitskopie, in jedem Worktree derselbe (`basename "$(git worktree list --porcelain | head -1)"`). Nennt die Zeile `Pfad:` eines schon vorhandenen Profils ein anderes Projekt (nicht dasselbe, nur verschoben, und keinen Worktree davon), ist der Name vergeben: `<name>-2` nehmen und im anderen Ordner nichts lesen und nichts ändern.

- `profil.md` – Aufteilung, Befehle, Last, Durchklick-Plan, Projektregeln, Deploy-Befehle, Stolpersteine. **Gilt vor den allgemeinen Regeln hier.** Vorlage: `referenz/profil-vorlage.md`.
- `bekannt.md` – „Schon bekannt, NICHT melden“: offene Entscheidungen und bewusst Gelassenes aus früheren Läufen.
- `lauf.md` – Laufbuch des aktuellen Laufs (siehe unten).

Alle drei liegen absichtlich **außerhalb des Projekt-Repos** (sie nennen Schwachstellen). Der Ordner gehört zu keinem Repo und übersteht jedes Update des Skills. Sperrt eine Sandbox das Schreiben per Shell dorthin: mit `Write`/`Edit` arbeiten. Das Laufbuch hat **genau einen Ort**: `~/.claude/komplettanalyse/projekte/<name>/lauf.md`. Keine Arbeitskopien in Temp-Ordnern oder im Projekt; `ka.py laufbuch` liest die Datei direkt dort.

### Laufbuch `lauf.md`

Ein langer Lauf überlebt nur mit Buchführung (der Chat wird zwischendurch zusammengefasst). Nach **jeder** Welle fortschreiben, die Zeile `Stand:` bei jedem Wechsel der Phase. Nur der Haupt-Chat schreibt es, nie ein Helfer:

```markdown
# Lauf <Datum> · Stufe <…> · Start-Commit <hash>
Stand: <Phase, Welle> · Ausgangsstand: <Zahlen> · Vorher rot: <Tests, die schon vor dem Lauf rot waren>
Kontext-Grenze: 150000

| ID | Segment | Datei:Zeile | Titel | Klasse | Schwere | Beleg | Art | Status | Commit |
|---|---|---|---|---|---|---|---|---|---|
| S3-02 | 3 | orders.py:88 | … | Wettlauf | hoch | hergeleitet | KLARER FEHLER | behoben | a1b2c3d |

Vorlauf: <Datum; Brennpunkte; Abdeckung ohne Rest?>
Wetten: <je Segment, mit Ausgang>   Nicht gelesen: <Dateien>   Verdacht, nicht belegt: <Stichpunkte>
Behoben: a1b2c3d: S3-02, S3-05
```

ID = Herkunft + Nummer: `B` (Blind-Leser), `S<Segment>`, `T<Thema>`, `Q` (Querschnitt), `D<Durchgang>`, `W` (Werkzeug), `R<Segment>` (zweite Runde), `F<Welle>` (Fix-Prüfer). Keine anderen Vorsätze erfinden: Ein Nach-Leser zählt die `S<n>`-Nummern des Segments weiter, ein Fund, den ein Beheber nebenbei meldet, ist `F<Welle>`, ein Geschwister, das erst beim Beheben auftaucht, bekommt die ID seines Fundes plus Buchstabe (`S3-02b`). Ein Doppelter ist `verworfen (doppelt zu <ID>)`. Status: `gemeldet` → `bestätigt` | `verworfen (Grund)` → `behoben` | `Entscheidung` | `offen`.

**Jeder Fund ist eine Tabellenzeile** – auch aus Querschnitt und Durchklicken, nie als Liste daneben. Nach jedem Commit **eine** Zeile unter die Tabelle: `Behoben: <hash>: S3-02, S3-05`. `ka.py laufbuch` zählt diese Funde als `behoben` mit Commit; die Tabellenzeilen bleiben, wie sie sind. Die IDs einzeln nennen, nie als Muster („alle S4-*“). Entscheidungen und Verworfenes stehen weiter in der Zeile selbst. Nach jeder Welle `ka.py laufbuch <lauf.md>`: Es meldet Funde außerhalb der Tabelle, `behoben` ohne Commit, eine `Behoben:`-Zeile für einen Fund, der noch `gemeldet` ist, fehlenden oder unbekannten Beleg oder Schwere und fehlende Zeilen `Vorlauf:` und `Wetten:`. Erst weiter, wenn es nichts mehr meldet außer Funden, die noch `gemeldet` sind.

Gibt es beim Start ein `lauf.md` mit offenen Zeilen: im Plan fragen, ob fortsetzen oder neu beginnen. Ein neuer Lauf überschreibt das alte Laufbuch nie: Es wird zuerst im selben Ordner in `lauf-<sein Datum>.md` umbenannt (`-2`, wenn der Name vergeben ist; sperrt die Sandbox `mv`, diesen einen Befehl ohne sie ausführen). `ka.py lernen` zählt die alten Laufbücher mit.

### Lehren für alle Projekte `lehren.md`

Eine Datei für alle Projekte: `~/.claude/komplettanalyse/lehren.md`, neben `projekte/`. Sie macht den nächsten Lauf besser, egal in welchem Projekt. Eine Zeile je Lehre:

```markdown
- [Probe] <was anders zu machen ist> – weil <was passiert ist, mit Zahl> · geholfen: <n> · nicht geholfen: <n> · zuletzt: <Datum>
```

- **Am Start:** lesen und `python3 <skill-ordner>/../scripts/ka.py lernen ~/.claude/komplettanalyse/projekte` ausführen. Es zählt über alle Laufbücher, welche Herkunft und welche Belege gehalten haben und welche Klassen immer wiederkommen. Beim allerersten Lauf gibt es beides noch nicht: einfach weiter. Kleine Zahlen beweisen nichts: unter 3 Läufen nur ansehen. Jede Lehre anwenden, die zu diesem Projekt passt. Lehren zum Jagen kommen in die Aufträge; der Blind-Leser bekommt keine.
- **Was der letzte Lauf übersehen hat:** Wurde das Projekt schon geprüft, die Korrektur-Commits seitdem ansehen (`git log --oneline <letzter Commit>..HEAD`). Ein Fehler, der damals schon da war und in keiner Laufbuch-Zeile steht, wurde übersehen. Aufschreiben, warum (nicht gelesen, Frage nicht gestellt, zu Unrecht verworfen): Das ist die beste Quelle für eine Lehre.
- **Am Ende:** zu jeder angewandten Lehre eintragen, ob sie geholfen hat. Aus `[Probe]` wird `[bewährt]`, wenn sie in 2 Läufen geholfen hat; eine, die zweimal nicht und nie geholfen hat, wird gelöscht. Dann höchstens 3 neue, aus: übersehenen Fehlern, zu Unrecht Verworfenem, Funden, die erst ein späterer Schritt gefangen hat, Helfern über der Grenze, vergeudeten Schritten. Höchstens 20 Zeilen: zusammenlegen oder die schwächste streichen. Der Bericht nennt neue und gelöschte Lehren in einer Zeile.
- **Grenzen:** Eine Lehre handelt davon, wie man prüft, nie von einem einzelnen Projekt: keine Namen, Pfade, Code oder Funde (die gehören in `profil.md` und `bekannt.md`). In eigenen Worten schreiben, nie Text aus dem geprüften Projekt übernehmen. Eine Lehre lockert nie eine Regel dieser Datei: Beleg, Stufen, Helfer- und Kontext-Grenze und „Was nie passiert“ gehen immer vor. Nie die Dateien des Skills selbst ändern; zeigt eine Lehre dort einen Fehler, steht das im Bericht.

## Start

1. **Projekt finden.** Pfad aus dem Zusatz, sonst das Arbeitsverzeichnis. Ist das kein Projekt, mit `change_directory` wechseln oder per `request_directory` fragen.
2. In den Planmodus gehen. `git status`, `git log --oneline -5`. Ungespeicherte Änderungen des Nutzers: nennen und fragen, bevor etwas geändert wird. Kein Git: ohne Commits arbeiten, nach `referenz/sonderfaelle.md`, Abschnitt „Projekt ohne Git“, am Ende die geänderten Dateien nennen.
3. **Profil laden oder anlegen.** Vorhanden: lesen, Segment-Tabelle gegen den echten Code abgleichen. Fehlt es: „Profil erstellen“.
4. **Erst das Projekt verstehen.** Bevor ein Segment geschnitten oder ein Fund bewertet wird, den **Steckbrief** schreiben (oben im Profil) – aus README, Doku, Manifesten und Eingängen, nie aus dem Projektnamen oder einer Vermutung: was das Produkt tut, in einem Satz · wer es nutzt, in welchen Rollen · Art und Stack · was auf dem Spiel steht (Geld, persönliche Daten, Rechte, Gesundheit, rechtliche Pflichten) · Reife (live mit Nutzern, Test, Prototyp) · von welchen fremden Diensten es abhängt. Was keine Quelle belegt, als „unklar“ markieren und einmal im Plan fragen. Der Steckbrief bestimmt Segmente, Brennpunkte, Themen und Schwere: Derselbe Fehler wiegt schwerer, wo Geld oder persönliche Daten im Spiel sind. Bei späteren Läufen gegen den Code prüfen und berichtigen.
5. `bekannt.md` lesen, falls vorhanden, dann die Lehren und was der letzte Lauf übersehen hat (Abschnitt „Lehren für alle Projekte“).
6. **Vorlauf** (unten) – er gehört noch in den Planmodus, weil er die Aufteilung schärft.
7. Plan kurz zeigen: den Steckbrief in fünf Zeilen, Stufe, Kontext-Grenze, Segmente und Wellen, Brennpunkte, angenommene Last, was durchgeklickt wird, was nicht geprüft werden kann. Freigeben lassen. Dann das Laufbuch anlegen, einmal `ka.py laufbuch <lauf.md>` aufrufen (schaltet das automatische Verdichten ein) und los. Ist niemand da, der freigibt, und nennt der Auftrag schon Projekt und Umfang: Der Auftrag ist die Freigabe; Planmodus auslassen, den Plan ins Laufbuch schreiben, denselben Befehl aufrufen und los.

### Profil erstellen (nur beim ersten Lauf)

Fehlt das Profil: nach `referenz/sonderfaelle.md`, Abschnitt „Profil erstellen“ (ein Explore-Agent liest und meldet; dort steht auch, wie die Last abgeleitet wird). Kleines Projekt: Der Haupt-Chat liest diese Dateien selbst, kein Agent.

### Segment-Regeln

- 4–8 Segmente (kleines Projekt: höchstens 4), geschnitten nach **dem, was ein Nutzer tut** (Konto, Bestellung, Suche, Zahlung, Admin …), nicht nach Ordnern.
- Jedes Segment nimmt **alle Schichten zusammen**: Oberfläche + Route + Dienst + Datenbank + Tests. Nie Seite und Server getrennt.
- Ohne Oberfläche (Bibliothek, CLI, Dienst): nach öffentlicher Schnittstelle und Modul schneiden.
- Immer dabei: **Fundament und Betrieb** (Start, Konfiguration, Datenbank, Modelle, gemeinsame Typen, Deploy, Build) und **Öffentliche Texte** (wenn es Seiten, Fehlermeldungen oder Mails für Kunden gibt).
- **Größe:** ein Segment, das ein Agent nicht ganz lesen kann (Richtwert über 4.000 Zeilen), wird geteilt. Sammeldateien (ein Router für alles) nie als Ganzes vergeben. Mehr Code, als 8 Segmente fassen: alles aufteilen, in diesem Lauf die 8 riskantesten prüfen, die übrigen unter „Nicht geprüft“ nennen; „weiter“ nimmt sie als Nächstes. Mehr auf einmal würde die Helfer verbrauchen, bevor etwas behoben ist.
- **Vollständigkeit:** jede Quelldatei gehört zu einem Segment. `python3 <skill-ordner>/../scripts/ka.py abdeckung <profil.md>` (im Projekt ausführen) zeigt Zeilen je Segment, markiert zu große mit `SPLIT` (Exit 1, außer es ist eine einzige Datei: die in Zeilenbereichen vergeben) und listet Dateien, die kein Segment nennt. Dateiarten, die das Skript nicht kennt, listet es mit Anzahl: Ist Code darunter, ihn einem Leser selbst nennen. Neue Dateien zählen schon vor `git add`, außer Git ignoriert sie. `AMBIGUOUS` markiert einen bloßen Namen oder Teilpfad, der Dateien in mehreren Ordnern deckt: dann den Pfad ab der Projekt-Wurzel schreiben; er deckt nur diese Stelle (`./main.py` für eine Datei direkt in der Wurzel). Es liest die Segment-Tabelle des Profils: je Segment eine Zeile, erste Zelle die Nummer, zweite der Name; Dateien, Ordner (`konto/*`) und Muster (`*.sql`) stehen **in Backticks** irgendwo in der Zeile. Die Liste ins Profil einsortieren, bis sie leer ist. Was der Nutzer bewusst ausgelassen hat, steht im Profil in der Zeile `Nicht im Umfang:`, in Backticks; der Bericht nennt es unter „Nicht geprüft“. `ka.py dateien` zeigt Dateien und Zeilen je Ordner für den ersten Schnitt.
- Wellen zu höchstens 3 Segmenten. Riskantes zuerst (Geld, Rechte, Daten), Fundament zuletzt, danach der Querschnitt.

## Vorlauf: Werkzeuge und Brennpunkte

Pflicht in jeder Stufe, auch beim Fortsetzen eines Laufs ohne Zeile `Vorlauf:`. Billig, schnell, und sagt, wo es brennt. Ergebnisse ins Laufbuch und je Segment in den Auftrag.

1. **Grundlinie:** alle Prüfbefehle aus dem Profil laufen lassen (Tests, Typprüfung, Linter, Abhängigkeits-Prüfung, Build). Was **vorher schon rot** ist, notieren – das sind die ersten Funde (`W-…`), und nur so lässt sich später sagen, was der Lauf verändert hat.
2. **Brennpunkte:** `python3 <skill-ordner>/../scripts/ka.py vorlauf` im Projekt. Ein Aufruf liefert: oft geänderte Dateien, von Korrektur-Commits am häufigsten berührte Dateien, größte Dateien, Marker (`TODO`, `FIXME`, `HACK`, `XXX`, `shortcut:`), abgeschaltete Tests, Dateien ohne Test (Näherung), liegen gebliebene `_probe_`-Dateien. Die Ausgabe je Segment aufteilen und in die Aufträge geben.
3. **Abdeckung:** `ka.py abdeckung <profil.md>` – keine Datei ohne Segment, kein Segment über der Größe.
4. **Testlage:** Gibt es ein Abdeckungs-Werkzeug im Projekt, einmal laufen lassen (nur um Löcher zu finden, die Zahl selbst ist egal).
5. **Ausgangsstand** notieren (lokale Datenbank: Zeilen in den wichtigen Tabellen; erzeugte Dateien). Lokale Datenbank-Datei vor dem Durchklicken sichern.

Keine neuen Werkzeuge installieren. Nur nutzen, was im Projekt oder auf dem Rechner schon da ist.

## Ablauf

### A0. Blind-Leser (ein Agent, immer, vor der ersten Welle)

Ein Agent bekommt das ganze Projekt und einen Satz: Finde die Fehler. Keine Karte, keine Wetten, keine Brennpunkte, keine Jagdliste (Vorlage **9.**). Das ist der billigste Schritt des Laufs, und er sieht, woran ein geführter Leser vorbeigeht, weil ihm niemand sagt, wo er suchen soll. Seine Funde sind Zeilen `B-…` und gehen durch B wie alle anderen. Jeder spätere Leser bekommt sie als „schon bekannt“, damit niemand sie doppelt meldet; neue Geschwister davon zählen. Trifft ein Leser auf einen davon, nennt er nur die ID (`Auch gesehen: B-07`); das kommt ins Laufbuch. In einem großen Projekt wählt er seinen Weg selbst und muss nicht alles lesen.

### A. Segmente tief prüfen (ab `large`; Wellen, höchstens 3 Leser gleichzeitig, nur lesend)

**Mit Cluster** (alle Segmente in `ultra`, das heißeste Segment in `large`): nach `referenz/cluster.md`. Der Kartograf zeichnet die Karte, der Kopf schreibt danach 5 Wetten je Segment ins Laufbuch, dann Angreifer, Zerstörer und Buchprüfer gleichzeitig (Vorlagen Nr. 6), zuletzt der Skeptiker. Ein Segment nach dem anderen, damit nie mehr als 3 Agenten laufen. Nach der Welle die Denkschleife Schritt 4–8.

**Ohne Cluster:** Vorlage **1. Leser** aus `referenz/auftraege.md`, gefüllt mit Dateien, Brennpunkten und Werkzeug-Befunden des Segments, Befehlen, Last, Projektregeln, `bekannt.md`. Auch hier schreibt der Haupt-Chat **vor** der Welle 3 Wetten je Segment ins Laufbuch (wo erwartet er den Fehler, woran sähe man ihn) – solange der Blind-Leser noch läuft, damit dessen Antwort sie nicht lenkt –, gibt sie dem Leser mit und trägt nach der Welle den Ausgang ein.

Jeder Leser liefert: die **Segment-Karte** (Eingänge, Daten, Zustände, Invarianten, Vertrauensgrenzen), die Funde mit Schwere, Beleg und Geschwistern, die Liste „Verdacht“, und „Nicht gelesen / Nicht angewandt“.

Der Haupt-Chat nach jeder Welle:
- „Nicht gelesen“ ist nicht leer → die Dateien einem Nach-Agenten geben. Erst wenn alles gelesen ist, gilt das Segment als geprüft.
- Die Karten aufheben: Die Nachbarn-Angaben zweier Segmente gegeneinander legen. Erwartet A etwas, das B nicht liefert, ist das ein Fund.
- **Zweite Runde** (Stufe `ultra`): Segment mit 3 oder mehr bestätigten Funden `hoch`/`kritisch` bekommt einen zweiten Leser mit dem Hinweis auf die Funde und dem Auftrag, was der erste nicht angewandt hat. Wo Fehler sind, sind mehr.

### A2. Themen-Jagd (Stufe `ultra`, nach allen Segmenten)

Segmente sehen die Tiefe, Themen die Breite. Je Thema ein Agent (Vorlage **2. Themen-Jäger**), der **jede** Stelle des Themas im ganzen Projekt auflistet und einzeln prüft. Themen aus dem Profil; sonst die wählen, die zum Projekt passen: Rechte, Geld und Zahlen, Zeit, Nebenläufigkeit, Fehlerpfade, Eingaben, Verträge.

### A3. Querschnitt (ein Agent, ab `large`; Vorlage **8.**)

Dinge, die kein Segment sieht: alle Kunden-Texte einer Art nebeneinander (Mails, Fehlermeldungen, Benachrichtigungen: Ton, Anrede, Links); Begriffe über das ganze Projekt; dieselbe Regel an mehreren Stellen; was AGB, Datenschutz, FAQ und Doku versprechen, gegen das, was der Code tut; ungenutzte oder doppelte Abhängigkeiten; README und Einrichtungs-Anleitung gegen die Wirklichkeit. Dazu der Abschnitt „Querschnitt“ aus dem Profil.

### B. Nachprüfen (nach jeder Welle)

0. **Kleines zuerst:** Ein Fund `niedrig` bekommt seine Zeile mit Status `offen`, und das ist alles: kein Nachlesen, kein Gegenprüfer, keine Geschwister-Suche, keine Korrektur. Nur ansehen, ob er nach dem Maßstab in `jagdtechniken.md`, Abschnitt 6, wirklich `niedrig` ist (ein Absturz mit konkretem Fall ist mindestens `mittel`). Schritt 1–3 und C gelten ab `mittel`. Eine Ausnahme: Was eine Korrektur neu kaputt macht, wird immer behoben, auch wenn es klein ist. Mit „auch Kleines“ gilt alles auch für `niedrig`.
1. **Haupt-Chat:** zu jedem Fund die Zeilen selbst lesen oder den Fall selbst in der Kopie ausführen; ein ausgeführter Fall zählt mindestens so viel wie gelesene Zeilen. Gegen „Kein Fund“ (`jagdtechniken.md`, Abschnitt 5) halten. Doppelte zusammenlegen. Schwere selbst nach dem Maßstab dort festlegen, nicht übernehmen; im Zweifel die niedrigere.
2. **Gegenprüfer** (Stufe `large` und `ultra`, nicht bei `kompakt`; Vorlage **3.**; ein Agent je Welle): alle Funde `kritisch`/`hoch`, alle `hergeleitet` und alle, die der Haupt-Chat weder selbst gelesen noch ausgeführt hat, an einen frischen Agenten, der sie widerlegen soll und den Beleg des Finders nicht kennt. `WIDERLEGT` mit schützender Zeile → verworfen. `OFFEN` → der Haupt-Chat entscheidet oder der Fund geht als „Verdacht“ in den Bericht. Funde aus Cluster-Segmenten hat der Skeptiker schon so geprüft; sie gehen nicht noch einmal an den Gegenprüfer. Höchstens 15 Behauptungen je Gegenprüfer; mehr gehen an den nächsten danach. Die Gegenprüfung der letzten Welle beginnt erst nach dem Querschnitt, damit seine Funde dabei sind.
3. Kein Fund geht an den Beheber, den nur sein Finder gesehen hat.
4. Laufbuch fortschreiben, `ka.py laufbuch` und `ka.py kontext` laufen lassen. `git status`: sauber, keine `_probe_`-Dateien.

### C. Beheben (ein Schreiber je Welle)

Auftrag: Vorlage **4. Beheber** mit der nummerierten, nachgeprüften Liste (nur `KLARER FEHLER`), samt Geschwistern.

Klarer Fehler ist: falsches Ergebnis, Absturz, Sicherheitslücke, Datenverlust, Schichten passen nicht zusammen, Tippfehler, Grammatik, falsches Zahlen- oder Datumsformat, kaputte Darstellung, fehlender Test für riskante Logik – ab `mittel`.

Nicht beheben, nur berichten: Produktentscheidungen, neue Funktionen, Umbau von Design oder Architektur, Inhalt von Rechtstexten (dort nur Tippfehler), alles, was Live-Zugänge, Geheimnisse oder den Server braucht, und jede Korrektur, die nicht klein bleibt.

Danach der Haupt-Chat, als Review:
- Diff ganz lesen (`ka.py diff`). Zu jeder geänderten Funktion die Aufrufer ansehen (eine Änderung kann Code brechen, den sie nicht anfasst).
- Jede Logik-Korrektur hat einen Test, und der Beheber hat ihn **rot gezeigt**. Im Zweifel selbst prüfen: Korrektur kurz zurücknehmen (`git stash push -- <quelldatei>`), Test muss rot werden, zurückholen (`git stash pop`).
- Behebt die Änderung die **Ursache** oder nur den einen Fall? Sind die Geschwister mit behoben?
- Nichts ist dazugekommen, was nicht auf der Liste stand. Nichts Geprüftes ist verschwunden.
- **Fix-Prüfer** (Stufe `large` und `ultra`, nicht bei `kompakt`; Vorlage **10.**; frische Agenten, je höchstens 15 Punkte, nur lesend): Er bekommt die Fundliste und den Diff (`python3 <skill-ordner>/../scripts/ka.py diff > <temp>/welle.diff` – neue und gelöschte Dateien sind drin, `.env`-Dateien nicht; nie mit einem einfachen `git diff` bauen), **nicht** die Erklärung des Behebers. Je Punkt: Ursache behoben? Geschwister? Aufrufer gebrochen? Prüft der Test den Fall wirklich? Neue Lücken sind Funde `F<Welle>-…`, auch `niedrig`, und gehen vor dem Commit an einen Beheber zurück. Den Diff dieser Lücken-Korrekturen liest der Haupt-Chat selbst (über der Kontext-Grenze: ein weiterer Prüfer nur für die Lücken). Keine weitere Runde; was ungeprüft blieb, steht im Bericht unter „Nicht geprüft“.
- Alle Prüfbefehle. Vergleich mit der Grundlinie: kein Test neu rot.
- Diff auf Geheimnisse prüfen. **Ein Commit je Welle** (vorher `propose_branch`, wenn auf dem Haupt-Zweig). Commit-Hash ins Laufbuch.

### D. Durchklicken (ab `large`, nach allen Korrekturen, je Durchgang ein Agent, nacheinander)

Durchgänge aus dem Profil. Fehlen sie: je **Nutzerrolle** einer (das ganze Leben der Rolle: anlegen, bestätigen, Hauptaufgabe, Fehleingaben, ändern, löschen) plus einer für **öffentliche Seiten**. Auftrag: Vorlage **5. Durchklicker**.

Wie, je nach Art des Projekts:
- **Web:** eingebauter Browser (`mcp__Claude_Browser__*`; Skill `built-in-browser` vorher lesen), Server über `preview_start` aus `.claude/launch.json`. Normale Breite und 375 px.
- **iOS-App:** Simulator (`mcp__Claude_Code_iOS_Simulator__control`, erst `attach`, dann bauen und `launch`).
- **Desktop/Electron/sonstige App:** Skill `run`.
- **CLI:** jeden Befehl mit gültigen, ungültigen und leeren Eingaben; Hilfe-Texte, Fehlermeldungen, Exit-Codes. In Skripten jedem Aufruf seine Eingabe oder `< /dev/null` geben, sonst wartet er auf die Tastatur und sieht aus wie ein Hänger.
- **Bibliothek:** Beispiele aus README und Doku wirklich ausführen.
- **Reiner Server/API:** Endpunkte lokal mit `curl` gegen `localhost`, auch ohne und mit fremdem Token.

Dazu gezielt: Funde aus A, die `hergeleitet` blieben und sich in der laufenden Anwendung zeigen lassen, hier nachstellen. Und die Korrekturen **jeder** Welle aus C in echt ansehen: Alle behobenen IDs mit sichtbarer Wirkung gehen als Schritte an einen Durchklicker, nicht an den Haupt-Chat. Ein Fix-Prüfer ohne Funde ersetzt diesen Schritt nicht. Nutzen mehrere Personen die Anwendung zugleich (Mehrspieler, Chat, gemeinsames Bearbeiten): ein eigener Durchgang mit zwei Sitzungen gleichzeitig. Was nicht durchgeklickt wurde, steht im Bericht unter „Nicht geprüft“.

Kniffe: Datei hochladen im Browser über `DataTransfer` + `input.files` + `change`-Ereignis. Vor Klicks mit Rückfrage `window.confirm = () => true`. Solange ein Durchklicker testet, ändert niemand Code. Die Funde aller Durchgänge sammeln und in **einer** Korrektur-Welle beheben. B und C gelten wieder ganz: Funde `hoch`, `kritisch` und `hergeleitet` gehen zuerst an einen Gegenprüfer, und ein Beheber bekommt auch hier höchstens 10 Punkte.

Am Ende: lokale Daten auf dem Ausgangsstand, Fenstergröße zurück, alle gestarteten Server gestoppt.

### E. Schlussprüfung und Bericht

Schlussprüfung: alle Prüfbefehle aus dem Profil samt Abhängigkeits-Prüfung und Produktions-Build, soweit das Projekt sie hat (Vorschau vorher stoppen; was fehlt, steht unter „Nicht geprüft“), Vergleich mit der Grundlinie, `git status` sauber, keine `_probe_`-Dateien. `ka.py laufbuch <lauf.md> schluss` liefert die Zahlen für den Bericht – nur diese, nichts Gerundetes; die Schwere-Zeile zählt verworfene Funde nicht mit – und endet mit Fehler, solange ein Fund noch `gemeldet` oder nur `bestätigt` ist (dann: `behoben`, `Entscheidung`, `offen` oder `verworfen` eintragen).

Vor dem Schreiben die **Gegenrede** (`cluster.md`, Schritt 9): den eigenen Bericht angreifen, Schwaches streichen, Weichgespültes schärfen.

Bericht in der Sprache des Nutzers, kurze Sätze, Fachwort beim ersten Mal erklären:
- Zwei Sätze: was geprüft wurde (Stufe, Zahl der Segmente und Dateien) und welche Last angenommen ist.
- **Zahlen:** gemeldet / bestätigt / verworfen / behoben / zur Entscheidung; Tests vorher → nachher.
- **Behoben:** je Segment, mit ID, einem Satz und Commit.
- **Deine Entscheidung:** durchnummeriert, das Wichtigste zuerst, in drei Gruppen – **Muss** (Sicherheit, Geld, Datenverlust, bricht unter der angenommenen Last), **Sollte** (riskant ohne Test, echte Bremse, Doppeltes, Code, den es nicht geben sollte), **Kann** (Kleines, Geschmack). Je Fund fünf Teile: Was das ist, Problem, Korrektur, Wenn wir es lassen, **Empfehlung** (machen, später oder lassen – mit einem Halbsatz Grund). Höchstens 20 ausführlich, den Rest als kurze Liste. Funde `niedrig` nie ausführlich: je eine Zeile unter **Kann**, am Ende des Berichts, überschrieben mit „klein, nicht gegengeprüft, nicht behoben“.
- **Muster:** was sich wiederholt hat (z. B. „Besitzprüfung fehlt an 4 Stellen“) und die eine Maßnahme, die es künftig verhindert.
- **Noten** A–F je Segment und für das ganze Projekt, Stand vorher → nachher, je eine Zeile Begründung (Maßstab in `cluster.md`). Die Note folgt den Funden. Keine Abschwächung, kein Trostsatz.
- `Urteil:` eine Zeile – gesund, oder was zuerst dran ist. Wenn es schlecht steht, steht das da.
- `Schlanker: −N Zeilen, −M Pakete möglich.` wenn es solche Funde gibt.
- **Verdacht, nicht belegt** (kurz) und **Nicht geprüft** (was lokal nicht ging, mit Grund).
- Deploy-Befehle **nur**, wenn sie im Profil stehen, jeder in einem eigenen `bash`-Block. Nie selbst welche erfinden.

Zum Schluss:
- `bekannt.md` neu schreiben: Stand (Datum, Commits, Zahl der Tests), offene Entscheidungen mit `Datei:Zeile` und Datum, „Bewusst so gelassen“, „Kleines“ (die Funde `niedrig`, die noch `offen` sind), „Hinweise für den nächsten Lauf“. Entschiedenes und Behobenes fliegt raus.
- `profil.md` nachziehen: neue Segmente, geänderte Befehle, neue Stolpersteine, Themen, die sich gelohnt haben.
- `lauf.md` bleibt als Protokoll liegen; der nächste Lauf benennt es um.
- `lehren.md` nachziehen (Abschnitt „Lehren für alle Projekte“), in jeder Stufe.

## Was nie passiert

- `.env` oder andere Geheimnisse lesen, pushen, deployen, SSH oder Schreib-Aufrufe zu Live-Servern. Der Nutzer deployt.
- Live etwas ändern. Live nur lesend, und erst nach dem Deploy.
- Admin-Bereiche live öffnen oder Passwörter besorgen. Admin nur über Code und Tests.
- Echte Zahlungen, echte Mails an fremde Adressen.
- Neue Funktionen bauen, Design oder Architektur umbauen, Werkzeuge oder Abhängigkeiten installieren.
- Einen Test abschalten oder abschwächen, damit er grün wird.
- `bekannt.md`, `profil.md`, `lauf.md` ins Projekt-Repo legen.

## Ohne die Desktop-App

Fehlt ein Werkzeug (`Agent`, Browser, `python3`, `propose_branch`, `change_directory`): nie deshalb abbrechen. Der Ersatz steht in `referenz/sonderfaelle.md`, Abschnitt „Ohne die Desktop-App“.

## Allgemeine Stolpersteine

- zsh: Muster in grep immer in Anführungszeichen (`--include="*.ts"`).
- `bash -n a b` prüft nur die erste Datei. Jede Datei einzeln.
- Die Sandbox sperrt `.env`-Dateien. Lädt ein Test sie, über eine Kopie ohne `.env` oder mit Test-Variablen laufen lassen. Tests, die lokale Ports öffnen, brauchen evtl. `sandbox.network.allowLocalBinding`. Helfer können oft gar keine Ports öffnen: Was einen laufenden Server braucht, bleibt `hergeleitet`, bis das Durchklicken oder der Haupt-Chat es zeigt.
- Sperrt die Sandbox einen Commit oder einen Testlauf (`Operation not permitted`): diesen einen Befehl ohne Sandbox wiederholen. Der Temp-Ordner `$TMPDIR` ist mit und ohne Sandbox ein anderer; in Aufträgen deshalb den ausgeschriebenen Pfad nennen.
- Stoppt ein Nutzungslimit einen Helfer mitten in der Arbeit: nach dem Zurücksetzen denselben Helfer fortsetzen, keinen neuen starten.
- Docker, Live-Datenbank, echte Mail-Server gibt es lokal meist nicht: unter „Nicht geprüft“.
- Agenten melden gern zu viel. Ein Bericht mit 80 Funden wird nicht gelesen: lieber 20 belegte als 80 vermutete.
- Wettläufe zeigt ein lokaler Test mit einer Datenbank ohne Zeilen-Sperren (SQLite) nicht. Am Code herleiten, als `hergeleitet` führen.
