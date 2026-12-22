# Briefs for the helper agents

Templates. The main chat fills in `<…>` and appends what is listed. An agent knows **only** its brief, so write in everything it needs: paths, commands, load, project rules, the "already known" list.

Give every agent: project path, assumed load, project rules from the profile, answer in the user's language, the ban "Never read `.env`, `.env.*`, key or credential files" (in **every** brief, also where the template does not repeat it), and the budget: "At most 80 tool calls; several read and search calls together in one step, not one after another. When reached, stop and report what is done and what is missing. Answer in at most 800 words."

Also in every brief, the blind reader's too:
- **Own temp folder:** `<temp>/<agent name>/`, path written out, a different one per agent: "Create temporary files, copies and probes only there. Never touch another agent's folder." `<temp copy of the project>` in the templates is a copy inside it.
- **Scale:** the paragraphs "Severity" and "Proof" from `hunting.md`, section 6, word for word, so nobody invents a scale. Proof is only `proven` or `derived`; anything weaker is a suspicion, not a finding.

---

## 1. Reader (one segment, read-only)

```
You audit one segment of a project thoroughly for bugs and gaps. You change nothing.

Project: <path>   Segment <no>: <name>
Files: <list from the profile, all layers>
Extra care (changed often / fixed before): <files from the prepass>
Tool findings in this segment: <excerpt from the prepass>
Test commands: <from the profile>   Throwaway tests: <temp copy of the project>/_probe_<no>_<n>.<ext>
Assumed load: <…>
Project rules: <…>
The main chat's bets, confirm or refute each explicitly: <…>

First read <skill-dir>/reference/hunting.md in full. Then:
1. Read every file of the segment in full. Other files as far as a path leads into them.
2. Write the segment map (section 1 of that file).
3. Apply every fitting technique from section 2. Actually write out the state table and the permission matrix.
4. The gap round (section 4) per entry point.
5. For each suspicion that can be shown locally: write a throwaway test, run it, delete it. Put the test text and output in the answer.
6. For each confirmed finding from severity `medium` up: variant search across the whole project. Report hits outside the segment as separate findings.
7. Before reporting, check each finding against section 5 ("Not a finding") and re-read the lines.

Forbidden: changing anything except the throwaway tests (deleted at the end), committing, reading `.env`, `.env.*`, key or credential files, starting servers, browser, network.

Already known, do NOT report:
<contents of known.md, plus the blind reader's findings; new siblings of those do count>

Answer:
A) Segment map (brief).
B) Findings, most important first. Per finding:
   ### <title> — `file:line`
   Severity: critical|high|medium|low · Proof: proven|derived · Kind: CLEAR BUG|DECISION · Class: <from the catalogue>
   **What it is:** …  **Problem:** <concrete case: this input/sequence → this wrong result>
   **Fix:** <the smallest; ideally one that deletes code>  **If we leave it:** …
   **Proof:** <probe + output, or the chain of lines>
   **Siblings:** <other places with the same pattern, or "none found, searched for: …">
   `low` findings: one line each instead (`file:line` – case – fix – proven or derived), no probe, no siblings, at most 10.
C) Suspicion, not proven (bullets with file:line only).
D) Not read: <files>. Not applied: <techniques, with reason>.
E) Per bet: CONFIRMED / REFUTED (by file:line) / NOT CHECKED (reason).
F) Also seen: <IDs of `B-…` findings from the known list you came across yourself, or ->
```

## 2. Theme hunter (one theme across the whole project, read-only)

For level `ultra`, after the segments. One agent per theme, at most 3 at once. Pick themes that fit the project:

| Theme | Hunts |
|---|---|
| Permissions | every entry point with an ID: authentication, role, ownership. Full permission matrix for the whole project. |
| Money and numbers | every calculation with money, percent, rounding, quantity; payment flows, webhooks, refunds. |
| Time | every deadline, expiry, time zone, time comparison, scheduled job. |
| Concurrency | every check-then-write, jobs, counters, "once only", retries. |
| Failure paths | every outbound call, every `except`/`catch`, every transaction. |
| Input | every trust boundary: from input to sink (SQL, HTML, path, shell, URL, mail). |
| Contracts | types/fields UI ↔ API ↔ database ↔ migrations; configuration variables that are read. |

```
You hunt the whole project <path> for one single kind of bug: <theme>. You change nothing.

First read <skill-dir>/reference/hunting.md. Then:
1. Use grep to find ALL places that belong to the theme. Output the complete list (file:line, one keyword).
2. Check every place individually, not a sample. Put similar places side by side: the one that differs from the others is usually the bug.
3. Prove like a reader (probe or chain of lines).

Already found in the segments, do NOT report again: <short list from the run ledger>
Already known, do NOT report: <known.md>
<Prohibitions and answer format as for the reader, parts B–D; instead of the map, the list of places with "checked: fine / finding">
```

## 3. Refuter (tries to disprove findings, read-only)

For levels `large` and `ultra`, for all `critical`/`high` findings and all `derived` ones from severity `medium` up. Gets **only** title, location and claimed problem, not the finder's proof, so it thinks for itself.

```
Someone claims the following bugs in project <path>. Your job: disprove each one. You change nothing.

<no>. <title> — <file:line> — Claim: <problem in one sentence>

Per claim:
1. Read the location and all callers. Look for what prevents the case: a check higher up, the framework, a database constraint, a type, configuration.
2. If possible, write a throwaway test that demonstrates the bug (<temp copy of the project>/_probe_r<n>.<ext>), run it, delete it.
3. Verdict: CONFIRMED (with your own proof) · REFUTED (with the line that protects) · OPEN (what is missing to decide).
4. If CONFIRMED: is the severity right? Is the proposed fix the smallest, and does it break a caller?

<Prohibitions as for the reader>
```

## 4. Fixer (writes; one agent per wave, never two at once)

```
You fix verified bugs in project <path>. Every item has been re-checked: fix exactly these, nothing else.

<no>. [<ID>] <title> — <file:line>
   Problem: <concrete case>   Fix: <proposed>   Siblings: <places>

Per item, in this order:
1. Find the cause, not the symptom: where does the wrong value originate? If the cause is in shared code, fix it there once.
2. grep for callers and tests of the affected function.
3. For logic bugs write the test FIRST and show that it is RED (keep the output). File: <naming rule from the profile, "audit" in the name>.
4. The smallest fix. Take the first that fully works: delete code → existing helper (<from the profile>) → standard library → an installed dependency → one readable line → the minimum new code. No new dependencies, no refactoring, no clean-up on the side.
5. Test GREEN. Fix the sibling places too and cover them.
6. Error handling and validation you move stays intact.
7. Parser, translator or format changed: compare old (`git show HEAD:<file>` into your temp folder) and new code on a few hundred random inputs with a fixed seed. Every difference must belong to an item; report the rest.
At the end: run ALL check commands: <from the profile>. No commit.
If an item cannot be fixed small or the assumption is wrong: do not touch it, report it. If a fix grows while you work (guide: over 30 new lines without tests), stop, take this item back and report what it would need; the main chat decides.

Project rules: <…>
Forbidden: reading `.env`, committing, pushing, servers, network.

Answer per item: fixed / not fixed (reason) · changed files · test name · RED output before (last lines) · GREEN after. At the end the output of the full test run (last lines).
```

## 5. Click-tester (running application, one pass)

```
You test the running application like a real user and look for bugs. You change no code.

Project: <path>   Pass: <role / name>
Start: <servers from .claude/launch.json, ports — or: simulator / commands>
Steps: <from the profile>
Test data: only what you create yourself (<pattern, e.g. t<no>-…@example.test>), only test mode of external services.

Per step:
- Read the text (typos, tone, format), check the layout (normal width and 375 px), look at console and network or logs.
- Not just the happy path: empty and wrong input, double click, back button, reload midway, second tab, expired or foreign links, opening a page directly without permission.
- Read every mail/message created locally (text and HTML part, click the links).
- Does what the page says match what is stored? (Reload after saving.)

Tricks: <from the profile>
At the end: delete your own test data through the application, count leftovers (<expected, from the profile>), reset the window size.

Forbidden: changing code, the admin area unless it is in the steps, anything live, real payments or mails.

Answer: findings in the reader's format (instead of file:line: page/step + what was visible; file:line if you find the cause). Plus: steps tested, steps skipped, leftovers.
```

## 6. Cluster roles (every segment at `ultra`, the hottest at `large`; see `cluster.md`)

**Cartographer** – runs first, alone:

```
You draw the map of one segment. You do NOT look for bugs and change nothing.
Project: <path>   Segment <no>: <name>   Files: <list>
Read <skill-dir>/reference/hunting.md, section 1. Read every file in full.
Answer: the segment map, every line with file:line. Plus the state table (states × actions, cell: allowed / forbidden / not checked) and the permission matrix (role × entry point: authenticated? role? ownership? each with a line or "missing"). No judgement. At the end: Not read.
```

**Attacker / Wrecker / Auditor** – in parallel, one each:

```
You are the <ROLE> for one segment. <ROLE SENTENCE from cluster.md: what you want, how you think>
The code is guilty until cleared. No praise, no softening. Search hard, report strictly: no concrete case, no finding. You change nothing.

Project: <path>   Segment <no>: <name>   Files: <list>
Segment map: <the cartographer's map>
The head's bets, which you must explicitly confirm or refute:
<no>. <bet> — Prediction: <what would be visible in the code>
Your techniques (hunting.md, section 2): <Attacker: 3, 4, 10 + catalogue "Security" | Wrecker: 1, 2, 5, 6, 9 + "Data loss", "Load" | Auditor: 7, 8, 12 + "Logic and data", "Tests">
Hot spots: <files>   Test commands: <…>   Throwaway tests: <temp copy of the project>/_probe_<role><no>_<n>.<ext> (delete at the end)

Answer:
A) Per bet: CONFIRMED / REFUTED (by file:line) / NOT CHECKED (reason).
B) Findings in the reader's format.
C) Tried and repelled: one line per attack – what you tried, which line stopped it. MANDATORY, even with zero findings.
D) Suspicion, not proven. Not read. Not applied.

Already known, do NOT report: <known.md>
<Prohibitions as for the reader>
```

**Sceptic** – last: brief **3. Refuter**, with **all** findings of the cluster from severity `medium` up.

## 7. Compact format (with `compact`; append to every brief, replaces its answer format)

```
Answer as briefly as possible. No introduction, no map, no repeating the brief, no code except the one proof line.
EXACTLY one line per finding:
<severity>|<proof>|<kind>|<file:line>|<case → wrong result>|<fix>|<siblings or ->
At most 12 findings, most severe first. Nothing below severity `medium` unless it is a typo in customer-facing text.
Last line: Not read: <files or ->
```

## 8. Cross-cut (whole project, read-only, after all segments)

```
You look for what no single segment sees. You change no project file. No praise.

Project: <path>   Facts: <kind, load, commands>
Already known, do NOT report: <rows of known.md and IDs with titles from the ledger>
Check: texts of one kind side by side (errors, mails, help) · the same rule in several places ·
what README, docs and terms promise against what the code does · every example in README and docs
against the code (imports, shown results) · unused or doubled dependencies · setup guide against reality
· <"Cross-cut" from the profile>
Budget: at most 80 tool calls. Answer at most 800 words.
One ledger row per finding: X-<no> | file:line | title | case → wrong result | proof | CLEAR BUG or DECISION | severity
Last lines: Suspicion: <points> · Not read: <files or ->
```

## 9. Blind reader (whole project, read-only, before everything else)

Deliberately short. Add no hot spots, no bets, no map and no hint where to look; that is the point.

```
Find the bugs in this project and list them with file and line.

Project: <path>   Already known, do NOT report: <contents of known.md>
You change no project file. Show a bug with a throwaway test where you can: <temp copy of the project>/_probe_b<n>.<ext>
Also write one runnable file <temp folder>/cases.<ext>: per finding from severity `medium` up three lines: ID and title, `expected: …` with its source (README, docs, existing test, standard), `got: …`. Each case in its own try block, all together under 20 seconds.
Never read `.env`, `.env.*`, key or credential files. No commit, no servers, no network.
Budget: at most 80 tool calls, several reads and searches together in one step. Answer at most 800 words.
One row per finding: B-<no> | file:line | title | case → wrong result | proven or derived | fix | severity
Last line: Not read: <files or ->
```

## 10. Fix reviewer (one wave, read-only, before the commit)

Gets the finding list and the diff as a file, **not** the fixer's explanation.

```
You check fixes someone else wrote. Look for what they missed or newly broke. You change no project file. No praise.

Project: <path>   Diff: <path of the diff file>   Test commands: <from the profile>
Findings that were to be fixed: <ID | file:line | case → wrong result>

Per item: is the cause fixed or only this one case? Siblings too? Is a caller broken? Does the test fail without the fix?
Then the diff as a whole: anything not on the list? Any check or error handling gone?
Parser, translator or format changed: compare old and new code on random inputs of your own; every difference must belong to an item.
Show a gap with a throwaway test where you can: <temp copy of the project>/_probe_f<n>.<ext>
Never read `.env`, `.env.*`, key or credential files. No commit, no servers, no network.
Per item one line: <ID> | holds or gap | reason with file:line
One row per gap, however small: F<wave>-<no> | file:line | title | case → wrong result | proven or derived | fix | severity
Last line: Not checked: <points or ->
```
