---
name: full-audit
description: Full audit of any project (web, backend, app, CLI, library, any language) – split the code into feature segments, build a map, invariants, state table and permission matrix per segment, hunt bugs and gaps with an adversarial agent cluster, prove and cross-examine every finding, fix clear bugs test-first (red→green), click through the running app, write a blunt graded report. Remembers segments and open decisions per project. Use for "full audit", "audit the whole codebase", "check all the code", "test every segment", "find all the bugs", /full-audit.
---

# Full audit

Audit a whole project thoroughly: piece by piece, all layers together, prove every finding, fix clear bugs, report the rest as decisions.

User's addition: $ARGUMENTS

The addition overrides the defaults. Possible: project path · level (`medium`, `large`, `ultra`) · context limit (`150k`, `200k`, `300k`, `500k`) · `compact` (save tokens) · scope ("segment 4 only", "security only") · "read only" (fix nothing) · "also low" (re-check and fix `low` findings too) · "continue" (resume the last run).

## Principles

- **No concrete case, no finding.** Every finding names the input or sequence and the wrong result. Best with a test that demonstrates it.
- **Hunt, don't read.** First the segment map, then targeted questions to the code (`reference/hunting.md`).
- **Two pairs of eyes.** Whoever finds does not verify. Whoever fixes does not approve. The main chat re-reads every finding from severity `medium` up and every diff itself.
- **Red, then green.** A logic fix starts with a failing test and ends with the same test passing.
- **A bug has siblings.** For every confirmed finding, search the whole project for the same pattern.
- **Guilty until cleared. No sugar-coating.** No praise, no "overall solid", no "might possibly". Search hard, report strictly. Whoever finds nothing writes down what was tried and which line repelled it (`reference/cluster.md`, "Stance" – applies at every level).
- **Let the script count.** Everything mechanical is done by `scripts/ka.py`, not by an agent.
- **Fix clear bugs right away.** Taste, product and legal questions go into the report only, and so do `low` findings.

## Fixed decisions (do not ask again)

- The main chat splits the work, writes the briefs, re-checks, reads diffs, commits, writes the report. Helper agents (`Agent`, `subagent_type: "general-purpose"`, `model: "opus"` unless the profile says otherwise) read, hunt, fix, click.
- Everything in this one chat. No side sessions. Agents are short-lived.
- At most 3 reading agents at once, in the background. **Never two writers at once.** Reading agents change no project file, not even briefly for a probe: probes run in a copy in a temp folder whose path is written out in the brief. While a fixer writes, no agent reads the same code.
- Answer in the user's language, short plain sentences. One status line after each wave.

## Levels

Three sizes, the user picks. Each one contains the smaller one.

| Level | For | What runs | Helpers at most |
|---|---|---|---|
| `medium` | a quick look, small projects | Prepass, blind reader (A0) over the whole project, re-check by the main chat alone (B), one fix wave, short report. No segments, no cross-cut, no refuter, no fix reviewer, no click-through. | 3 |
| `large` | a project people use | Everything from prepass to report: one reader per segment, cross-cut, refuter, fixes with fix review, click-through. At most 8 segments, **cluster** only for the hottest one (money, permissions, data). No theme hunt. | 25 |
| `ultra` | money, health, personal data, before a big release | Everything in `large`, plus the **cluster for every segment** (at most 8) (cartographer, attacker, wrecker, auditor, sceptic), the head's thinking loop with bets before each wave, theme hunt across the project, second round for segments with many findings. | 60 |

- **No level named:** show the three in the plan with one line each, recommend one and let the user pick. Recommend `medium` under 5,000 lines when neither money nor personal data is at stake, otherwise `large`; `ultra` only when a bug would do serious harm. Nobody there to ask: take the recommendation, never `ultra`.
- **The helper number is a hard limit**, fixers and reviewers included. Count along in the ledger's `State:` line. Keep enough for the fixes and their review. When it is used up, what is left stays `open`, most severe fixed first, and the report names it. Never raise the level or the limit yourself; only the user does.
- **`medium` in detail:** the profile is the fact sheet, the commands and one segment row for the whole project; over 4,000 lines `coverage` marks that row `SPLIT` and exits 1, which is expected here – only files in no segment count. The ledger line reads `Bets: none (medium)`. The main chat reads the blind reader's case file and runs it, checks the source named for each expected result, reads the lines of whatever has no case, and reads the whole diff itself. A finding it can neither run nor read goes into the report as "suspicion". At most two fixers, one after another. The report has numbers, fixed, your decision, one grade, not checked – and says that this was the quick look.
- "Read only" works at every level and drops the fixes and the click-through (C and D); the final check, the report and the memory files (E) stay.

**Small project** (`ka.py prepass` reports `size: small`, under 5,000 lines without tests): every helper pays more tokens of fixed overhead per step than the whole code is long. So at `large`: at most 4 segments, the blind reader, one reader per segment, no cluster, the main chat writes the profile itself, one refuting round for all findings together (as many refuters one after another as the limit of 15 claims needs), one fix wave after reading with its fix review, one click-through pass and a second fix wave only for clear bugs it finds. At `ultra` the 4 segments stay, but each gets its cluster; say in the plan that this costs a multiple. `size:` measures the whole project; if the user chose only a part, the lines of that part decide (`ka.py coverage` shows them).

### Compact (save tokens)

Switch `compact`, combinable with any level. Turn it on without the word too when the user says they want to save. Then read the section "Compact" in `reference/special-cases.md` before the plan and say in the plan what it drops. Attitude, the proof rule and red-then-green apply unchanged.

## Context limit: 150,000 tokens unless the user picks another (mandatory, every level)

Every step pays for the whole context so far again. A chat at 300,000 tokens costs twice as much per step as one at 150,000. Without a limit most tokens of a long run are spent in the late, expensive steps – in the main chat and in the helpers alike. A very full chat also works less carefully. So there is a limit for the main chat **and** for every helper.

**The user picks the limit of the main chat**, like the level: `150000` (default, recommended: cheapest, most careful), `200000`, `300000` or `500000` (fewer interruptions, but every step costs more). Not named: show the four in the plan in one line together with the level, recommend `150000` and let the user pick; nobody there to ask: `150000`. Write the choice into the ledger as `Context limit: <number>`; `ka.py ledger` reads it there and hands it to the module. If the user changes it during the run: change the line, run `ka.py ledger`. Never raise it yourself. Helpers always stay at 150,000. If the model's own window or `CLAUDE_CODE_AUTO_COMPACT_WINDOW` is smaller than the choice, Claude Code compacts earlier by itself; say so in the plan.

**Main chat**
- **Measure:** `python3 <skill-dir>/scripts/ka.py context <limit>` in the session's working directory – once after each wave, not more often (each measurement is a step itself). Compaction only brings the chat down to a floor (tools, skills, summary); before the first compaction the floor is the chat's first turn. The limit is the chosen one every time. Only if the floor plus 20,000 is above that, this value is the limit, or the chat would compact without end; the script works it out and names the limit in its output.
- **Automatic compaction:** the skill's module `hooks/compact.ts` checks the size after every step of the main chat. At the limit a tool result carries the note "automatic compaction is ready". Then update the ledger at once (`State:` line as below) and end the turn with one short line, even in the middle of a wave. The module compacts the chat and lets the run continue by itself. This is the only reason to end a turn for compaction. Before the first compaction the module counts the floor as 0, so its limit is then always the chosen one. `ka.py ledger` switches it on; `ka.py ledger <run.md> final` (once it prints `RUN CLOSED`, so do not cut off its last line or send the output to a file) and a turn stopped by the user or an error switch it off. So after a stop, run `ka.py ledger` first when you continue.
- **Over the limit (exit 1) without that note: do not stop.** Update the ledger at once; the `State:` line names phase, wave, next step and running agents. Then keep working, but lean (finding lines and diffs go to refuters and the fix reviewer instead of being read here; the report names that under "Not checked"): read nothing yourself that a helper can read, and add only ledger rows per step. Claude Code compacts by itself, in the middle of the turn and without input, once its trigger point is reached (see "Without the module"). The chat itself cannot trigger `/compact`. So never ask the user for it and, without the note, never end the turn for it.
- **After compaction** (the context starts with a summary, `ka.py context` shows it in the `compactions:` line) continue without asking: read `run.md` and resume at `State:`, not from the summary.
- **Stay lean:** cut output (`| tail`, `| head`, `grep -c`). Read no file in full that an agent can read. Do not repeat agent answers; put them into the ledger as rows at once. What several briefs share (fact sheet, commands, rules, map, finding list, diff) goes once into a file in the temp folder; the briefs name only the path.

**Helper agents** (most of the cost is here)
- **Cut small:** fixer at most 10 items per agent, fix reviewer at most 15 (several may run at once, each with only the diff of its items), click-tester at most 12 steps per agent; for a library one step is one docs page, at most 3 pages per agent. More work → several agents **one after another**, still one commit per wave. A wave is not one agent: within the level's helper limit every clear bug on the list gets fixed, none becomes a `decision` because a package was full.
- **Budget in every brief:** "At most 80 tool calls, several read and search calls together in one step instead of one after another. When reached: stop and report what is done and what is missing." A fresh agent gets the rest. Every step of a helper costs 50,000 to 85,000 tokens of fixed overhead, depending on the machine, before it reads anything – half the steps, half the cost.
- **Short answer:** at most 800 words, findings as ledger rows, proof per finding at most 5 lines.
- **Look back:** `ka.py context` lists the latest agents that went over the limit (`AGENT OVER LIMIT`). The next wave gets less per agent.

**Without the module** (older Claude Code, or modules switched off): the environment variable `CLAUDE_CODE_AUTO_COMPACT_WINDOW=150000` (or the chosen limit) makes Claude Code compact there by itself (per the docs the trigger point; smallest allowed value 100000). It applies to every chat, not only to audits, and to the helpers too. `ka.py context` shows it in the `auto-compact:` line. If the module is missing and the value is not set or higher, say once in the plan at which size compaction will then happen and how to set it (`"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "150000"}` in `~/.claude/settings.json`, then open a new chat). If the chat is already over the limit at the start, recommend a new chat in the plan. Never write to the settings yourself. The run continues without a stop in every case.

## Project memory

One folder per project outside the skill: `~/.claude/full-audit/projects/<name>/`, `<name>` = folder name of the main working copy, the same in every worktree (`basename "$(git worktree list --porcelain | head -1)"`). If the `Path:` line of a profile already there names a different project (not the same one moved, and not a worktree of it), the name is taken: use `<name>-2`, read and change nothing in the other folder.

- `profile.md` – segments, commands, load, click-through plan, project rules, deploy commands, pitfalls. **Overrides the general rules here.** Template: `reference/profile-template.md`.
- `known.md` – "Already known, do NOT report": open decisions and things left on purpose from earlier runs.
- `run.md` – ledger of the current run (below).

All three deliberately live **outside the project repo** (they name weaknesses). The folder belongs to no repo and survives every update of the skill. If a sandbox blocks shell writes there, use `Write`/`Edit`. The ledger has **exactly one place**: `~/.claude/full-audit/projects/<name>/run.md`. No working copies in temp folders or in the project; `ka.py ledger` reads the file right there.

### Run ledger `run.md`

A long run only survives with bookkeeping (the chat gets summarised along the way). Update after **every** wave, the `State:` line at every change of phase. Only the main chat writes it, never a helper:

```markdown
# Run <date> · level <…> · start commit <hash>
State: <phase, wave> · Baseline: <numbers> · Red before: <tests already failing before the run>
Context limit: 150000

| ID | Segment | File:line | Title | Class | Severity | Proof | Kind | Status | Commit |
|---|---|---|---|---|---|---|---|---|---|
| S3-02 | 3 | orders.py:88 | … | race | high | derived | CLEAR BUG | fixed | a1b2c3d |

Prepass: <date; hot spots; coverage without leftovers?>
Bets: <per segment, with outcome>   Not read: <files>   Suspicion, not proven: <bullets>
Fixed: a1b2c3d: S3-02, S3-05
```

ID = origin + number: `B` (blind reader), `S<segment>`, `T<theme>`, `X` (cross-cut), `C<click pass>`, `W` (tool), `R<segment>` (second round), `F<wave>` (fix reviewer). Do not invent other prefixes: a follow-up reader continues the segment's `S<n>` numbers, a finding a fixer reports on the side is `F<wave>`, a sibling found while fixing takes the ID of its finding plus a letter (`S3-02b`). A duplicate is `rejected (duplicate of <ID>)`. Status: `reported` → `confirmed` | `rejected (reason)` → `fixed` | `decision` | `open`.

**Every finding is a table row** – cross-cut and click-through findings too, never as a list beside it. After each commit add **one** line below the table: `Fixed: <hash>: S3-02, S3-05`. `ka.py ledger` counts these findings as `fixed` with that commit; the table rows stay as they are. Name each ID, never a pattern ("all S4-*"). Decisions and rejected findings still go into the row itself. After each wave run `ka.py ledger <run.md>`: it reports findings outside the table, `fixed` without a commit, a `Fixed:` line for a finding still `reported`, a missing or unknown proof or severity, and missing `Prepass:` and `Bets:` lines. Go on only when it reports nothing but findings still `reported`.

If a `run.md` with unresolved rows exists at the start: ask in the plan whether to resume or start over. A new run never overwrites the old ledger: first rename it to `run-<its date>.md` in the same folder (`-2` if that name is taken; if the sandbox blocks `mv`, run this one command without it). `ka.py learn` counts the old ledgers too.

### Lessons for every project `lessons.md`

One file for all projects: `~/.claude/full-audit/lessons.md`, beside `projects/`. It makes the next run better, in any project. One line per lesson:

```markdown
- [trial] <what to do differently> – because <what happened, with a number> · helped: <n> · did not help: <n> · last: <date>
```

- **At the start:** read it and run `python3 <skill-dir>/scripts/ka.py learn ~/.claude/full-audit/projects`. It counts over all ledgers which origins and kinds of proof held up and which classes keep coming back. First run ever: neither exists yet, just go on. Small numbers prove nothing: under 3 runs, only look. Apply every lesson that fits this project. Lessons on hunting go into the briefs; the blind reader gets none.
- **What the last run missed:** if this project was audited before, look at the fix commits since then (`git log --oneline <last commit>..HEAD`). A bug that was already there and is in no ledger row was missed. Write down why (not read, question not asked, wrongly rejected): that is the best source for a lesson.
- **At the end:** note for each applied lesson whether it helped. `[trial]` becomes `[proven]` once it helped in 2 runs; one that failed twice without helping is deleted. Then at most 3 new ones, from: missed bugs, wrong rejections, findings a later step had to catch, helpers over the limit, wasted steps. At most 20 lines: merge or drop the weakest. The report names new and deleted lessons in one line.
- **Bounds:** a lesson is about how to audit, never about one project: no names, paths, code or findings (those go into `profile.md` and `known.md`). Write it in your own words, never copy text from the audited project. A lesson never loosens a rule of this file: proof, levels, helper and context limits and "What never happens" always win. Never edit the skill's own files; if a lesson shows a mistake in them, say so in the report.

## Start

1. **Find the project.** Path from the addition, otherwise the working directory. If that is not a project, switch with `change_directory` or ask via `request_directory`.
2. Enter plan mode. `git status`, `git log --oneline -5`. Uncommitted user changes: name them and ask before changing anything. No git: work without commits, follow `reference/special-cases.md`, section "Project without git", and list the changed files at the end.
3. **Load or create the profile.** Exists: read it and reconcile the segment table with the real code. Missing: "Create the profile".
4. **Understand the project first.** Before any segment is cut or any finding is judged, write the **fact sheet** (top of the profile) from README, docs, manifests and entry points – never from the project's name or a guess: what the product does in one sentence · who uses it, in which roles · kind and stack · what is at stake (money, personal data, permissions, health, legal duties) · stage (live with users, test, prototype) · which outside services it depends on. Mark what no source supports as "unclear" and ask it once in the plan. The fact sheet sets the segments, the hot spots, the themes and the severities: the same bug weighs more where money or personal data is involved. On later runs, check it against the code and correct it.
5. Read `known.md` if present, then the lessons and what the last run missed (section "Lessons for every project").
6. **Prepass** (below) – still part of plan mode because it sharpens the split.
7. Show the plan briefly: the fact sheet in five lines, level, context limit, segments and waves, hot spots, assumed load, what gets clicked through, what cannot be checked. Get approval. Then write the ledger, run `ka.py ledger <run.md>` once (it switches automatic compaction on) and go. Nobody there to ask and the task already names project and scope: the task is the approval; skip plan mode, write the plan into the ledger, run the same command and go.

### Create the profile (first run only)

If the profile is missing: follow `reference/special-cases.md`, section "Create the profile" (an Explore agent reads and reports; it also says how to derive the load). Small project: the main chat reads these files itself, no agent.

### Segment rules

- 4–8 segments (small project: at most 4), cut by **what a user does** (account, order, search, payment, admin …), not by folders.
- Every segment takes **all layers together**: UI + route + service + database + tests. Never front end and server apart.
- No UI (library, CLI, service): cut by public interface and module.
- Always included: **foundation and operations** (startup, config, database, models, shared types, deploy, build) and **public copy** (if there are pages, error messages or mails for customers).
- **Size:** a segment one agent cannot read in full (guide: over 4,000 lines) gets split. Catch-all files (one router for everything) are never handed out whole. More code than 8 segments hold: cut all of it, audit the 8 riskiest in this run, name the others under "Not checked"; "continue" takes them next. More at once would use up the helpers before anything is fixed.
- **Completeness:** every source file belongs to a segment. `python3 <skill-dir>/scripts/ka.py coverage <profile.md>` (run inside the project) shows lines per segment, flags oversized ones with `SPLIT` (exit 1, unless it is one single file: hand that out in line ranges) and lists files no segment names. File types the script does not know are listed with their number: is there code among them, name it to a reader yourself. New files count before `git add` too, unless git ignores them. `AMBIGUOUS` marks a bare name or partial path that covers files in several folders: write the path from the project root instead; it covers only that place (`./main.py` for a file in the root itself). It reads the profile's segment table: one row per segment, first cell the number, second the name; files, folders (`account/*`) and patterns (`*.sql`) stand **in backticks** anywhere in the row. Sort that list into the profile until it is empty. Files the user left out on purpose go into the profile's `Out of scope:` line, in backticks; the report names them under "Not checked". `ka.py files` shows files and lines per directory for the first cut.
- Waves of at most 3 segments. Risky first (money, permissions, data), foundation last, then the cross-cut.

## Prepass: tools and hot spots

Mandatory at every level, also when continuing a run whose ledger has no `Prepass:` line. Cheap, fast, and tells you where it burns. Results go into the ledger and, per segment, into the brief.

1. **Baseline:** run every check command from the profile (tests, type check, linter, dependency audit, build). Note what is **already red** – those are the first findings (`W-…`), and only this lets you say later what the run changed.
2. **Hot spots:** `python3 <skill-dir>/scripts/ka.py prepass` inside the project. One call gives: files changed most, files touched most by fix commits, largest files, markers (`TODO`, `FIXME`, `HACK`, `XXX`, `shortcut:`), disabled tests, files no test mentions (heuristic), leftover `_probe_` files. Split the output per segment and put it into the briefs.
3. **Coverage:** `ka.py coverage <profile.md>` – no file without a segment, no segment over the size.
4. **Test situation:** if the project has a coverage tool, run it once (only to find holes; the number itself does not matter).
5. Note the **baseline state** (local database: row counts of the important tables; generated files). Back up a local database file before the click-through.

Install no new tools. Use only what the project or the machine already has.

## Procedure

### A0. Blind reader (one agent, always, before the first wave)

One agent gets the whole project and one sentence: find the bugs. No map, no bets, no hot spots, no hunting list (brief **9.**). It is the cheapest step of the run and sees what a guided reader walks past, because nobody tells it where to look. Its findings are rows `B-…` and go through B like all others. Every later reader gets them as "already known", so nobody reports them twice; new siblings of them do count. A reader who meets one names only its ID (`Also seen: B-07`); note that in the ledger. On a large project it chooses its own route and need not read everything.

### A. Audit segments in depth (from `large` up; waves, at most 3 readers at once, read-only)

**With cluster** (all segments at `ultra`, the hottest segment at `large`): follow `reference/cluster.md`. The cartographer draws the map, the head then writes 5 bets per segment into the ledger, then attacker, wrecker and auditor in parallel (briefs no. 6), the sceptic last. One segment after another so that never more than 3 agents run. After the wave, thinking-loop steps 4–8.

**Without cluster:** brief **1. Reader** from `reference/briefs.md`, filled with the segment's files, hot spots and tool findings, commands, load, project rules, `known.md`. Here too the main chat writes 3 bets per segment into the ledger **before** the wave (where it expects the bug, what would show it) – while the blind reader is still running, so its result does not steer them –, hands them to the reader and records the outcome after the wave.

Every reader delivers: the **segment map** (entry points, data, states, invariants, trust boundaries), the findings with severity, proof and siblings, the "suspicion" list, and "not read / not applied".

The main chat after each wave:
- "Not read" is not empty → give those files to a follow-up agent. A segment counts as audited only when everything has been read.
- Keep the maps: put the neighbour notes of two segments side by side. If A expects something B does not deliver, that is a finding.
- **Second round** (level `ultra`): a segment with 3 or more confirmed `high`/`critical` findings gets a second reader, told about the findings and tasked with what the first one did not apply. Where there are bugs, there are more.

### A2. Theme hunt (level `ultra`, after all segments)

Segments see depth, themes see breadth. One agent per theme (brief **2. Theme hunter**) that lists **every** place of the theme in the whole project and checks each one. Themes from the profile; otherwise pick what fits: permissions, money and numbers, time, concurrency, failure paths, input, contracts.

### A3. Cross-cut (one agent, from `large` up; brief **8.**)

Things no segment sees: all customer-facing text of one kind side by side (mails, error messages, notifications: tone, form of address, links); terms across the whole project; the same rule in several places; what terms, privacy policy, FAQ and docs promise versus what the code does; unused or duplicate dependencies; README and setup guide versus reality. Plus the "Cross-cut" section of the profile.

### B. Re-check (after each wave)

0. **Small things first:** a `low` finding gets its row with status `open`, and that is all: no re-reading, no refuter, no sibling search, no fix. Look only at whether it really is `low` by the scale in `hunting.md`, section 6 (a crash with a concrete case is at least `medium`). Steps 1–3 and C apply from severity `medium` up. One exception: what a fix newly breaks is always fixed, however small. With "also low" everything applies to `low` too.
1. **Main chat:** read the lines of every finding yourself, or run its case yourself in the copy; a case you ran counts at least as much as lines you read. Hold it against "Not a finding" (`hunting.md`, section 5). Merge duplicates. Set the severity yourself by the scale there, do not adopt it; when in doubt, the lower one.
2. **Refuter** (levels `large` and `ultra`, not with `compact`; brief **3.**; one agent per wave): all `critical`/`high` findings, all `derived` ones and all the main chat has neither read nor run itself go to a fresh agent that must disprove them and does not know the finder's proof. `REFUTED` with a protecting line → rejected. `OPEN` → the main chat decides or the finding goes into the report as "suspicion". Findings from cluster segments were already checked this way by the sceptic; they do not go to the refuter again. At most 15 claims per refuter; more go to the next one after it. The refuting round of the last wave starts only after the cross-cut, so its findings are included.
3. No finding goes to the fixer that only its finder has seen.
4. Update the ledger, run `ka.py ledger` and `ka.py context`. `git status`: clean, no `_probe_` files.

### C. Fix (one writer per wave)

Brief **4. Fixer** with the numbered, re-checked list (`CLEAR BUG` only), including siblings.

A clear bug is: wrong result, crash, security hole, data loss, layers disagree, typo, grammar, wrong number or date format, broken display, missing test for risky logic – from severity `medium` up.

Do not fix, only report: product decisions, new features, redesign or re-architecture, the content of legal texts (typos only there), anything that needs live access, secrets or the server, and any fix that does not stay small.

Then the main chat, as a review:
- Read the whole diff (`ka.py diff`). Look at the callers of every changed function (a change can break code it does not touch).
- Every logic fix has a test, and the fixer **showed it red**. When in doubt check yourself: take the fix back briefly (`git stash push -- <source file>`), the test must go red, restore it (`git stash pop`).
- Does the change fix the **cause** or just the one case? Are the siblings fixed too?
- Nothing was added that was not on the list. Nothing that was checked has disappeared.
- **Fix reviewer** (level `large` and `ultra`, not with `compact`; brief **10.**; fresh agents, at most 15 items each, read-only): it gets the finding list and the diff (`python3 <skill-dir>/scripts/ka.py diff > <temp>/wave.diff` – new and deleted files are in it, `.env` files are not; never build it with a plain `git diff`), **not** the fixer's explanation. Per item: cause fixed? Siblings? Callers broken? Does the test really check the case? New gaps are findings `F<wave>-…`, also `low` ones, and go back to a fixer before the commit. The main chat reads the diff of these gap fixes itself (over the context limit: one more reviewer for the gaps only). No further round; what stayed unchecked goes into the report under "Not checked".
- All check commands. Compare with the baseline: no test newly red.
- Check the diff for secrets. **One commit per wave** (first `propose_branch` if on the main branch). Commit hash into the ledger.

### D. Click-through (from `large` up, after all fixes, one agent per pass, one after another)

Passes from the profile. Missing: one per **user role** (the role's whole life: create, confirm, main task, bad input, change, delete) plus one for **public pages**. Brief **5. Click-tester**.

How, depending on the kind of project:
- **Web:** built-in browser (`mcp__Claude_Browser__*`; read the `built-in-browser` skill first), servers via `preview_start` from `.claude/launch.json`. Normal width and 375 px.
- **iOS app:** simulator (`mcp__Claude_Code_iOS_Simulator__control`, first `attach`, then build and `launch`).
- **Desktop/Electron/other app:** the `run` skill.
- **CLI:** every command with valid, invalid and empty input; help text, error messages, exit codes. In scripts give each call its input or `< /dev/null`, otherwise it waits for the keyboard and looks like a hang.
- **Library:** actually run the examples from README and docs.
- **Pure server/API:** call the endpoints locally with `curl` against `localhost`, also without a token and with someone else's.

Also on purpose: findings from A that stayed `derived` and can be shown in the running app get reproduced here. And look at the fixes of **every** wave from C for real: all fixed IDs with a visible effect go as steps to a click-through agent, not to the main chat. A clean fix review does not replace this step. If several people use the application at once (multiplayer, chat, shared editing): a pass of its own with two sessions at the same time. What was not clicked through goes into the report under "Not checked".

Tricks: upload a file in the browser via `DataTransfer` + `input.files` + `change` event. Before clicks that ask for confirmation set `window.confirm = () => true`. While a click-tester runs, nobody changes code. Collect the findings of all passes and fix them in **one** wave. B and C apply again in full: `high`, `critical` and `derived` findings go to a refuter first, and a fixer gets at most 10 items here too.

At the end: local data back at the baseline, window size reset, all started servers stopped.

### E. Final check and report

Final check: every check command from the profile including dependency audit and production build as far as the project has them (stop the preview first; what is missing goes under "Not checked"), compare with the baseline, `git status` clean, no `_probe_` files. `ka.py ledger <run.md> final` gives the numbers for the report – these, nothing rounded; the severity line leaves out rejected findings – and exits with an error while any finding is still `reported` or only `confirmed` (then enter `fixed`, `decision`, `open` or `rejected`).

Before writing, the **rebuttal** (`cluster.md`, step 9): attack your own report, drop what is weak, sharpen what is watered down.

Report in the user's language, short sentences, explain a technical term the first time:
- Two sentences: what was audited (level, number of segments and files) and which load is assumed.
- **Numbers:** reported / confirmed / rejected / fixed / for decision; tests before → after.
- **Fixed:** per segment, with ID, one sentence and commit.
- **Your decision:** numbered, most important first, in three groups – **Must** (security, money, data loss, breaks under the assumed load), **Should** (risky without a test, real bottleneck, duplication, code that should not exist), **Could** (small things, taste). Five parts per finding: what it is, problem, fix, if we leave it, **recommendation** (do it, later or leave it – with half a sentence of reason). At most 20 in detail, the rest as a short list. `low` findings never in detail: one line each under **Could**, at the end of the report, headed "small, not cross-checked, not fixed".
- **Patterns:** what kept repeating (e.g. "ownership check missing in 4 places") and the one measure that prevents it in future.
- **Grades** A–F per segment and for the whole project, before → after, one line of reasoning each (scale in `cluster.md`). The grade follows the findings. No softening, no consolation.
- `Verdict:` one line – healthy, or what comes first. If it is bad, it says so.
- `Leaner: −N lines, −M packages possible.` if there are such findings.
- **Suspicion, not proven** (brief) and **Not checked** (what was not possible locally, with reason).
- Deploy commands **only** if they are in the profile, each in its own `bash` block. Never invent any.

Finally:
- Rewrite `known.md`: state (date, commits, number of tests), open decisions with `file:line` and date, "left on purpose", "small things" (the `low` findings still `open`), "notes for the next run". What was decided or fixed is removed.
- Update `profile.md`: new segments, changed commands, new pitfalls, themes that paid off.
- `run.md` stays as a record; the next run renames it.
- Update `lessons.md` (section "Lessons for every project"), at every level.

## What never happens

- Reading `.env` or other secrets, pushing, deploying, SSH or write calls to live servers. The user deploys.
- Changing anything live. Live is read-only, and only after the deploy.
- Opening admin areas live or obtaining passwords. Admin only through code and tests.
- Real payments, real mail to other people's addresses.
- Building new features, redesigning or re-architecting, installing tools or dependencies.
- Disabling or weakening a test to make it pass.
- Putting `known.md`, `profile.md`, `run.md` into the project repo.

## Without the desktop app

If a tool is missing (`Agent`, browser, `python3`, `propose_branch`, `change_directory`): never abort because of it. The fallback is in `reference/special-cases.md`, section "Without the desktop app".

## General pitfalls

- zsh: always quote patterns in grep (`--include="*.ts"`).
- `bash -n a b` checks only the first file. Each file separately.
- A sandbox may block `.env` files. If a test loads them, run it from a copy without `.env` or with test variables. Tests that open local ports may need `sandbox.network.allowLocalBinding`. Helpers often cannot open ports at all: what needs a running server stays `derived` until the click-through or the main chat shows it.
- If the sandbox blocks a commit or a test run (`Operation not permitted`): repeat that one command without the sandbox. The temp folder `$TMPDIR` differs with and without the sandbox, so briefs name the path written out.
- If a usage limit stops a helper mid-work: continue the same helper after the reset, do not start a new one.
- Docker, the live database and real mail servers usually do not exist locally: list them under "Not checked".
- Agents like to over-report. A report with 80 findings is not read: rather 20 proven than 80 suspected.
- A local test on a database without row locks (SQLite) does not show races. Derive them from the code and record them as `derived`.
