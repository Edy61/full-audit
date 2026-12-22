# Profile: <project>

Path: `<path>`. Kind: <web/app/CLI/library/service>. Stack: <…>. Rules: `<AGENTS.md or similar>`.

## Fact sheet (fill in first, with a source per line)
Purpose: <one sentence>. Users and roles: <…>. At stake: <money / personal data / permissions / health / legal / none of these>. Stage: <live / test / prototype>. Outside services: <…>. Unclear: <…>.

## Assumed load
<Number of processes/workers, database live versus test, cache, queues. What cannot be reproduced locally.>

## Baseline state
<What is counted or backed up before and after the run: tables, files, database file.>

## Segments (all layers together)

| # | Segment | UI | Server/core |
|---|---|---|---|

Format for `ka.py coverage`: one row per segment, first cell the number; files, folders and patterns in backticks (`account/*`, `auth.py`), paths from the project root (`./main.py` for the root itself).
Out of scope: <files and folders in backticks the user left out on purpose, or ->
Waves: <e.g. 1–3, 4–6, 7–9, foundation, then cross-cut>
Catch-all files never handed out whole: <…>

## Commands
- Single tests: …
- All tests / type check / linter: …
- Final check extras (dependency audit, build): …
- Throwaway tests: `<temp copy of the project>/_probe_<n>.<ext>`
- New tests from fixes: `<path>/…audit<NN>…`

## Project rules
<Fixed rules from AGENTS.md/CLAUDE.md. Helpers that must be used.>

## Themes for the theme hunt
<Which themes from reference/briefs.md matter here, plus your own (e.g. mail, tenant isolation).>

## Cross-cut (extra)
<Terms, rules in several places, legal texts versus code.>

## Click-through
<Servers and ports, one pass per role with steps, test accounts, tricks, expected leftovers.>

## Never
<What is additionally forbidden in this project.>

## Deploy commands (report only, the user runs them)

## Pitfalls
