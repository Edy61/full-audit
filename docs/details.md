# Details

Everything that is too long for the [README](../README.md).

## Commands

```
/full-audit                    asks which level
/full-audit medium read only   report only, changes nothing
/full-audit large              report, fixes, click-through
/full-audit large compact      fewer tokens
/full-audit large 200k         compact the chat later
/full-audit segment 4 only     one part of the project
/full-audit continue           resume the last run
```

Installed as a plugin, the command is `/full-audit:full-audit`. The German version is `/komplettanalyse`, see [README.de.md](../README.de.md).

## Levels

| Level | For | What runs | Helpers at most |
|---|---|---|---|
| `medium` | quick look, small projects | Tools, one blind reader over the whole project, re-check, one fix wave, short report. | 3 |
| `large` | a project people use | Plus segments, cross-cut, refuter, fix review, click-through. Cluster for the hottest segment. | 25 |
| `ultra` | money, health, personal data, before a big release | Plus a cluster for every segment, theme hunt across the project, second round for suspicious segments. | 60 |

Name no level and the plan shows all three with a recommendation; you pick. The helper number is a hard limit: what does not fit stays `open` and is named in the report. `read only` works at every level and changes nothing.

## What it does

- **Segments, not folders.** The project is cut by what a user does. Each segment takes UI, server, database and tests together.
- **Hunt, don't read.** Per segment a map first (entry points, data, states, invariants, trust boundaries), then 13 targeted techniques: break an invariant, state table, permission matrix, boundary values, failure paths, pairs, races, variant search and more.
- **One blind reader first.** Before the guided readers, one agent gets the whole project and a single sentence: find the bugs. It costs little and catches what a guided reader walks past.
- **An adversarial cluster.** For the hottest segment (every one at `ultra`) five agents with opposing briefs work the same code: cartographer, attacker, wrecker, auditor, sceptic. The main chat places bets before each wave and checks afterwards what nobody looked at.
- **No concrete case, no finding.** Every finding names input and wrong result, ideally with a failing test. The sceptic tries to disprove it without seeing the proof.
- **Small things stay small.** `low` findings are listed in one line each, not re-checked and not fixed. A crash is never `low`, and neither is a wrong result a normal user runs into. Say `also low` to have them handled too.
- **No sugar-coating.** The code is guilty until cleared. Grades A–F per segment, before and after, following the findings.
- **Red, then green.** Fixes start with a failing test. One commit per wave, every diff re-read.
- **Scripts count, agents think.** `scripts/ka.py` finds hot spots from git history, files without tests, files no segment covers, and tallies the run ledger.
- **The running app.** At the end it clicks through – browser, simulator, command line or `curl`.
- **Memory per project.** Segments, commands and known issues stay local. The second run reports nothing twice.
- **Learns from its own runs.** A small local file of lessons carries over to every project. Each run checks which ones helped, deletes the ones that did not, and looks for bugs the last run missed. Lessons cannot loosen the rules.
- **A context limit you choose.** `150k` (default), `200k`, `300k` or `500k`, picked before the run like the level: `/full-audit large 200k`. A very full chat gets expensive and careless. At the limit the run writes its ledger, compacts the chat by itself and continues; it never stops to ask. This uses a hooks module (`hooks/compact.ts`, checked with Claude Code 2.1.354). Where modules are not available, the run keeps working lean until Claude Code compacts. Helper agents get a tool-call budget and small work packages.
- **Sized to the project.** Under 5,000 lines: at most 4 segments, one blind reader and one reader each, no cluster, one fix wave. A helper agent costs more than a small code base is long.
- **Compact mode.** `compact` cuts breadth and words (one reader, hot spots first, one-line findings, smaller models) but never the proof.

## Install with git instead

```bash
git clone https://github.com/edy61/full-audit.git ~/.claude/skills/full-audit
```

German version on top (optional):

```bash
ln -s full-audit/de ~/.claude/skills/komplettanalyse
```

The German version must be this link, not a copy: it uses the script one folder up. Update with `git pull` in the folder. To remove, delete the link and the folder.

The per-project memory lives outside the skill, in `~/.claude/full-audit/projects/` (German: `~/.claude/komplettanalyse/projekte/`). It survives updates; delete it yourself when you remove the skill.

## The script

Python 3, standard library only, read-only. Run inside the project:

```bash
python3 ~/.claude/skills/full-audit/scripts/ka.py prepass
```

`prepass` (hot spots) · `files` (lines per directory) · `coverage <profile>` (files no segment names, oversized segments) · `ledger <run ledger>` (counts; fails while a finding is unresolved) · `diff` (all changes since the last commit, new files too, without `.env` files) · `learn <projects folder>` (which steps found bugs that held up, over all past runs) · `context [LIMIT [ROOM]]` (context tokens of the chat and its agents; warns with exit 1 at 150,000, or at the chat's floor (its first turn, or the size right after the last compaction) plus 20,000 if that is higher) · `selftest`. German aliases: `vorlauf`, `dateien`, `abdeckung`, `laufbuch`, `lernen`, `kontext`. Exit codes: 0 fine, 1 the check failed, 2 wrong usage or nothing to measure.

## What it reads and sends

- The skill has no server and no telemetry. Your code goes only where Claude Code already sends it.
- `ka.py` makes no network calls. For the context limit it reads the token counts in Claude Code's own chat log on your machine; it does not store or send any of the chat. `ka.py learn` reads the run ledgers of all projects you audited and prints only counts and bug classes, no project names.
- The hooks module reads the size of the chat and during an audit, runs `/compact` at the limit and sends one message so the audit continues.
- An audit runs your project's own commands (tests, linter, build) and starts the app locally.


## Layout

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

## Safety

- Reads no `.env` files, does not push, does not deploy, touches nothing live.
- The project memory contains weaknesses and operational details of your projects. It lives in `~/.claude/`, outside this repo, and belongs in no repo.
- Fixes only clear bugs. Product, legal and redesign questions go into the report.

## Why it is built this way

- **Finder ≠ checker ≠ fixer.** An agent that found a bug defends it. So a fresh agent tries to disprove each serious finding without seeing the proof, and the main chat reads every diff.
- **The ledger is the memory, not the chat.** Long runs get summarised. Every finding is a table row with status and commit, and a script refuses to continue while rows are missing.
- **Scripts count.** Agents miscount and round. Everything mechanical is `ka.py`, with exit codes.
- **Context is the cost.** Each step pays for the whole context again. Without a limit most tokens of a long run are spent in the late, expensive steps. Hence the hard limit and small work packages.
