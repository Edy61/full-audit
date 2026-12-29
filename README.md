# full-audit / komplettanalyse

A skill for [Claude Code](https://claude.com/claude-code): a hard, thorough audit of a whole project – any language, web, app, CLI or library. English at the repo root (`full-audit`), German in [`de/`](de/) (`komplettanalyse`).

*Ein Skill für Claude Code: die harte, gründliche Prüfung eines ganzen Projekts. Englisch im Hauptordner, Deutsch in `de/`.*

**It checks your whole project, not just the diff.** Most AI reviews read a few files and say "looks solid". This one splits the project into feature segments, checks each across all layers, and accepts a finding only with a concrete case: this input, this wrong result. A fresh agent tries to disprove every serious finding, clear bugs are fixed test-first, and the running app is clicked through at the end.

In four measured runs on public projects it reported 106, 81, 74 and 163 findings and fixed 56, 32, 48 and 113 of them; the rest went to the owner as decisions or was rejected on re-check. It reads no `.env` files, never pushes and never deploys.

*Der Skill prüft das ganze Projekt, nicht nur den letzten Diff. Kein konkreter Fall, kein Fund. Wer findet, prüft nicht ab. Jede Korrektur beginnt mit einem Test, der fehlschlägt.*

![Summary of a measured run on a public Flask example app: 106 findings, 56 fixed, tests from 4 to 52, grade D to C](examples/run.svg)

**Try it** inside Claude Code · *Ausprobieren in Claude Code:*

```
/plugin marketplace add edy61/full-audit
/plugin install full-audit@full-audit
/full-audit:full-audit medium read only
```

The last line only reports, it fixes nothing, and uses at most 3 helper agents. *Die letzte Zeile berichtet nur, behebt nichts und nutzt höchstens 3 Helfer.*

## What it does differently · Was er anders macht

- **Segments, not folders.** The project is cut by what a user does. Each segment takes UI, server, database and tests together.
- **Hunt, don't read.** Per segment a map first (entry points, data, states, invariants, trust boundaries), then 13 targeted techniques: break an invariant, state table, permission matrix, boundary values, failure paths, pairs, races, variant search and more.
- **One blind reader first.** Before the guided readers, one agent gets the whole project and a single sentence: find the bugs. It costs little and catches what a guided reader walks past.
- **An adversarial cluster.** For the hottest segment (every one at `ultra`) five agents with opposing briefs work the same code: cartographer, attacker, wrecker, auditor, sceptic. The main chat places bets before each wave and checks afterwards what nobody looked at.
- **No concrete case, no finding.** Every finding names input and wrong result, ideally with a failing test. The sceptic tries to disprove it without seeing the proof.
- **Small things stay small.** `low` findings are listed in one line each, not re-checked and not fixed. A crash is never `low`, and neither is a wrong result a normal user runs into. Say `also low` / `auch Kleines` to have them handled too.
- **No sugar-coating.** The code is guilty until cleared. Grades A–F per segment, before and after, following the findings.
- **Red, then green.** Fixes start with a failing test. One commit per wave, every diff re-read.
- **Scripts count, agents think.** `scripts/ka.py` finds hot spots from git history, files without tests, files no segment covers, and tallies the run ledger.
- **The running app.** At the end it clicks through – browser, simulator, command line or `curl`.
- **Memory per project.** Segments, commands and known issues stay local. The second run reports nothing twice.
- **Learns from its own runs.** A small local file of lessons carries over to every project. Each run checks which ones helped, deletes the ones that did not, and looks for bugs the last run missed. Lessons cannot loosen the rules.
- **A context limit you choose.** `150k` (default), `200k`, `300k` or `500k`, picked before the run like the level: `/full-audit large 200k`. A very full chat gets expensive and careless. At the limit the run writes its ledger, compacts the chat by itself and continues; it never stops to ask. This uses a hooks module (`hooks/compact.ts`, checked with Claude Code 2.1.354). Where modules are not available, the run keeps working lean until Claude Code compacts. Helper agents get a tool-call budget and small work packages.
- **Sized to the project.** Under 5,000 lines: at most 4 segments, one blind reader and one reader each, no cluster, one fix wave. A helper agent costs more than a small code base is long.
- **Compact mode.** `compact` / `kompakt` cuts breadth and words (one reader, hot spots first, one-line findings, smaller models) but never the proof.

Example output: [English](examples/report.md) · [Deutsch](de/beispiele/bericht.md)

## A measured run · Ein gemessener Lauf

A public Flask example application: 53 source files, about 2,400 lines, 4 tests. Measured before the levels had a helper limit (now 25 at `large`).

| | |
|---|---|
| Findings | 106: 56 fixed in 4 commits, 50 left as decisions |
| Severity | 12 high, 42 medium, 52 low |
| Tests | 4 before, 52 after, all green |
| Grade | D before, C after |
| Time | about 1 h 45 min, no question to the user |
| Helper agents | 46 |

Three of the fixed bugs:

- **Search past the last page.** Input: a search with `page` beyond the result count. Result: an SQL `CASE` without a branch, HTTP 500. Now an empty page.
- **`MAIL_USE_TLS=false` turned TLS on.** The setting only checked that the variable exists. Now it reads the value.
- **`PUT /api/users/<id>` with the body `null`.** Result: `TypeError`, HTTP 500. Now a 400 with a message.

The fix checker earned its place: the first fix for an open redirect after login (`next=/\evil.com`) could still be bypassed with a tab character. It was caught before the commit.

**How good are the findings?** 30 of the 106 were drawn at random and judged by hand against the code at each spot (not re-executed): 17 real bugs with a wrong result, 11 true but small (hardening, cosmetics), 2 not a bug or not proven. None was plainly wrong. Two of the `high` ratings were too high.

**What it cost.** Too much for this size: 46 agents on 2,400 lines, and the main chat spent most of its tokens above 150,000. The run used a full 5-hour usage window of a subscription. This is why small projects (under 5,000 lines) now get at most 4 segments, one reader each and no cluster.

**Second run, with that rule.** A public Node command-line server, 2,100 lines: 35 minutes and 13 helper agents instead of 1 h 45 min and 46. 81 findings (1 critical, 4 high, 23 medium, 43 low): 32 fixed in one commit, 37 left as decisions, 10 rejected, 2 open. Of 20 drawn at random, 9 were real bugs and 11 true but small, so the share of small stuff did not go down. The tests grew from 532 to 604; on re-running the whole suite one existing test file timed out, while it passes on its own. The size rule did not trigger by itself (the script counted test files) and the main chat started at 120,000 tokens, so it passed the limit after the first wave; both are fixed since, see the third run.

**The same project with a plain prompt.** One agent with a one-sentence task reported 39 findings in 4 minutes for about a tenth of the helper tokens. Roughly 25 overlap, 8 only it found. The one critical bug (WebSocket connections bypassed the password and the host list) and the 32 tested fixes came only from the skill.

**Third run.** TinyDB, a public Python library, 2,800 lines without tests: 18 helper agents, 31 minutes of helper time (3 h 43 min on the clock, with an interruption and waiting for the user). 74 findings (12 medium, 58 low, 4 rejected): 48 fixed in 2 commits, 22 left as decisions. Tests from 259 to 323, all green. Of 20 drawn at random, 9 were real bugs and 11 true but small. The size rule triggered by itself this time; the main chat still went over the limit after the readers. A plain one-agent prompt found 14 proven bugs in 3 minutes, 13 of them also in the skill's ledger; for pure code bugs it was nearly level with the skill's reading step. The difference came from the click-through, the fix review and the fixes themselves. Since then the plain prompt is the first step of every run, and `low` findings are only listed; the fourth run measures both.

**Fourth run.** mistune, a public Python Markdown parser: 26 helper agents, 163 findings (1 critical, 7 high, 115 medium, 38 low, 2 rejected), 113 fixed, 36 open, 12 left as decisions. Tests from 1,327 to 1,465, all green. The blind reader paid off: 41 findings, none refuted, 26 of them seen by no other reader, the one critical bug among them. Of 20 findings drawn at random, 8 were real bugs, 12 true but small, none wrong. The run was not cheaper: 4.2 million helper tokens, because too many rare deviations counted as `medium` and were fixed. The scale is stricter since then; that change is not measured yet.

**Five small projects at `medium`.** parse, humanize, xmltodict, tabulate and mustache.js, 7,600 lines together, read only: five helper agents, 774,000 helper tokens, 17 minutes of helper time. 81 claims, all reproduced by running them; 1 was a duplicate. The other 80 after re-check: 3 high, 65 medium, 12 low. Nothing was fixed or clicked through, so the numbers do not compare directly with the runs above, and nobody has judged yet how many of them the projects themselves would call a bug.

*Ein Lauf auf einer öffentlichen Flask-Beispielanwendung mit 2.400 Zeilen: 106 Funde, 56 behoben, Tests von 4 auf 52. Von 30 zufällig gezogenen Funden waren 17 echte Fehler, 11 Kleinkram, 2 kein Fehler. Der Lauf war für die Größe zu teuer; dafür gibt es jetzt die Regel für kleine Projekte. Ein zweiter Lauf mit dieser Regel (Node-Werkzeug, 2.100 Zeilen): 35 Minuten, 13 Helfer, 81 Funde, 32 behoben. Ein einzelner Helfer mit einem Satz als Auftrag fand etwa ein Drittel davon (rund 25 von 81) für ein Zehntel der Tokens, den einzigen kritischen Fehler aber nicht. Ein dritter Lauf (TinyDB, Python-Bibliothek, 2.800 Zeilen ohne Tests): 18 Helfer, 74 Funde, 48 behoben, Tests von 259 auf 323. Ein vierter Lauf (mistune, Markdown-Parser in Python): 26 Helfer, 163 Funde, 113 behoben, Tests von 1.327 auf 1.465.*

## Install · Einrichten

Needs Claude Code with the Agent tool, `git` and Python 3 (tested with 3.9 and 3.14). Browser and simulator tools are optional; without them the click-through step is skipped.

```bash
git clone https://github.com/edy61/full-audit.git ~/.claude/skills/full-audit
```

German version on top (optional):

```bash
ln -s full-audit/de ~/.claude/skills/komplettanalyse
```

The German version must be this link, not a copy: it uses the script one folder up. Update with `git pull` in the folder. To remove, delete the link and the folder.

Or as a plugin, inside Claude Code (both languages at once):

```
/plugin marketplace add edy61/full-audit
/plugin install full-audit@full-audit
```

The per-project memory lives outside the skill, in `~/.claude/full-audit/projects/` (German: `~/.claude/komplettanalyse/projekte/`). It survives updates; delete it yourself when you remove the skill.

Then, inside a project in Claude Code:

```
/komplettanalyse                 /full-audit
/komplettanalyse medium          /full-audit medium
/komplettanalyse large           /full-audit large
/komplettanalyse ultra           /full-audit ultra
/komplettanalyse large kompakt   /full-audit large compact
/komplettanalyse large 200k      /full-audit large 200k
/komplettanalyse nur Segment 4   /full-audit segment 4 only
/komplettanalyse weiter          /full-audit continue
```

| Level · Stufe | For | What runs | Helpers at most |
|---|---|---|---|
| `medium` | quick look, small projects | Tools, one blind reader over the whole project, re-check, one fix wave, short report. | 3 |
| `large` | a project people use | Plus segments, cross-cut, refuter, fix review, click-through. Cluster for the hottest segment. | 25 |
| `ultra` | money, health, personal data, before a big release | Plus a cluster for every segment, theme hunt across the project, second round for suspicious segments. | 60 |

Name no level and the plan shows all three with a recommendation; you pick. The helper number is a hard limit: what does not fit stays `open` and is named in the report. `read only` / `nur lesen` works at every level and changes nothing.

## The script · Das Skript

Python 3, standard library only, read-only. Run inside the project:

```bash
python3 ~/.claude/skills/full-audit/scripts/ka.py prepass
```

`prepass` (hot spots) · `files` (lines per directory) · `coverage <profile>` (files no segment names, oversized segments) · `ledger <run ledger>` (counts; fails while a finding is unresolved) · `diff` (all changes since the last commit, new files too, without `.env` files) · `learn <projects folder>` (which steps found bugs that held up, over all past runs) · `context [LIMIT [ROOM]]` (context tokens of the chat and its agents; warns with exit 1 at 150,000, or at the chat's floor (its first turn, or the size right after the last compaction) plus 20,000 if that is higher) · `selftest`. German aliases: `vorlauf`, `dateien`, `abdeckung`, `laufbuch`, `lernen`, `kontext`. Exit codes: 0 fine, 1 the check failed, 2 wrong usage or nothing to measure.

## What it reads and sends · Was er liest und sendet

- The skill has no server and no telemetry. Your code goes only where Claude Code already sends it.
- `ka.py` makes no network calls. For the context limit it reads the token counts in Claude Code's own chat log on your machine; it does not store or send any of the chat. `ka.py learn` reads the run ledgers of all projects you audited and prints only counts and bug classes, no project names.
- The hooks module reads the size of the chat and during an audit, runs `/compact` at the limit and sends one message so the audit continues.
- An audit runs your project's own commands (tests, linter, build) and starts the app locally.

*Kein eigener Server, keine Telemetrie. Das Skript liest die Token-Zahlen aus dem lokalen Chat-Protokoll und mit `lernen` die Laufbücher aller geprüften Projekte. Es sendet nichts.*

## Layout · Aufbau

```
SKILL.md, reference/, examples/            English skill
de/SKILL.md, de/referenz/, de/beispiele/   German skill
scripts/ka.py                              shared helper
scripts/check.sh                           all tests; run it before a push, CI runs it too
hooks/                                     automatic compaction during an audit
.claude-plugin/                            plugin and marketplace manifest
~/.claude/full-audit/projects/<name>/      outside the repo: profile, known issues, run ledger
~/.claude/full-audit/lessons.md            outside the repo: lessons for all projects
```

## Safety · Sicherheit

- Reads no `.env` files, does not push, does not deploy, touches nothing live.
- The project memory contains weaknesses and operational details of your projects. It lives in `~/.claude/`, outside this repo, and belongs in no repo.
- Fixes only clear bugs. Product, legal and redesign questions go into the report.

## Why it is built this way · Warum so gebaut

- **Finder ≠ checker ≠ fixer.** An agent that found a bug defends it. So a fresh agent tries to disprove each serious finding without seeing the proof, and the main chat reads every diff.
- **The ledger is the memory, not the chat.** Long runs get summarised. Every finding is a table row with status and commit, and a script refuses to continue while rows are missing.
- **Scripts count.** Agents miscount and round. Everything mechanical is `ka.py`, with exit codes.
- **Context is the cost.** Each step pays for the whole context again. Without a limit most tokens of a long run are spent in the late, expensive steps. Hence the hard limit and small work packages.

## Status

Measured on nine public projects (above): four full runs and five read-only runs at `medium`. `large` with its new helper limit and `ultra` as a whole have not been measured yet. Expect to tune the profile after the first run.

See [CHANGELOG.md](CHANGELOG.md). Licence: [MIT](LICENSE).
