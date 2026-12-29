# Changelog

## 1.2.0 – 2026-12-29

- You choose when the chat is compacted: `150k` (default), `200k`, `300k` or `500k`, named like the level (`/full-audit large 200k`) or picked in the plan. The choice is in the run ledger as `Context limit:`; change it there during a run. Helpers stay at 150,000.
- `ka.py context` says when Claude Code's own trigger point lies below the chosen limit.

## 1.1.2 – 2026-12-25

- New `ka.py diff`: all changes since the last commit, new files too, without `.env` files. Before, a new `.env` file that git does not ignore ended up in the diff the fix reviewer reads.
- Projects without git: the search for markers and the diff leave out `.env` files, `prod.env` and folders like `.envs/`.
- `ka.py prepass`: `list.Skip(10)` in C# is no longer listed as a disabled test.
- `scripts/check.sh` uses the same rule for environment files as `ka.py`; `.env-prod` or `sub/.envrc` in git now stop it.

## 1.1.1 – 2026-12-25

- `ka.py context` finds its own chat in every project folder. Before, after a change of directory it could measure another chat without saying so.
- `ka.py prepass` also lists tests switched off with `pytestmark = pytest.mark.skip(…)`, `xtest(`, `test.skipIf(` and `test.fixme(`.
- The project memory has the same name in every git worktree. If you audited only inside a worktree so far, rename its folder to the name of the main working copy.
- Hooks module: only `ka.py ledger` starts an audit; a `ka.py prepass` alone no longer compacts the chat.
- `ka.py coverage`: a folder with a one-letter name (`R/*`) counts.
- During a merge conflict a file counts once, not three times.

## 1.1.0 – 2026-12-25

- Lessons for every project (`lessons.md` / `lehren.md`): each run checks which lessons helped, drops the ones that did not, and adds at most three. They stay on your machine and cannot loosen the skill's rules.
- `ka.py learn` counts over all past ledgers which steps found bugs that held up, without naming a project. A ledger it cannot read is counted, not fatal.
- A run in a project audited before looks at the fix commits since then to see what it missed.
- A new run archives the old ledger instead of replacing it.
- `ka.py` never lists, opens or searches `.env` files. Before, one that git does not ignore was opened. That includes names like `.env-prod`, `.envs/` and `my.env.bak`, in any case; `my.env.ts` is still code.
- `ka.py coverage`: a bare folder name that fits several folders is reported as `AMBIGUOUS`; `./*.py` means the root only.
- `ka.py ledger`: an empty `Prepass:` or `Bets:` line counts as missing, a list below it does not; `S3-02B` is its own finding, not `S3-02`; `final` ends with `RUN CLOSED`.
- `ka.py context` lists the latest helpers over the limit, not the most expensive ones of the whole chat.
- Hooks module: text about `ka.py ledger` (a search, a comment, a commit message) no longer counts as an audit, and a final ledger with open findings behind a pipe no longer ends one. A new audit gets new tries after failed compactions, and the limit goes back down after a compaction from outside.
- `ka.py selftest` started from a git hook no longer writes into the repo of that hook.
- `scripts/check.sh` runs every test: the self-test on each installed Python, the module tests, types, and equal length of the English and German files. CI runs it on Python 3.9 and the latest one.

## 1.0.1 – 2026-12-22

- Hooks module: a failed final ledger call no longer counts as a running audit. Before, it could compact a chat in which no audit was running.

## 1.0.0 – 2026-12-22

First public version.

- German skill (`komplettanalyse`) and English skill (`full-audit`).
- Levels `medium` (at most 3 helpers), `large` (25), `ultra` (60); the user picks, the helper number is a hard limit. Switch `compact`.
- Adversarial cluster: cartographer, attacker, wrecker, auditor, sceptic.
- Run ledger with one row per finding; `ka.py ledger` blocks on unresolved rows.
- Refuter at `large` and `ultra`; bets before every wave.
- Hard context limit of 150,000 tokens; `ka.py context` measures chat and helpers.
- Automatic compaction at the limit during an audit (`hooks/compact.ts`); the run continues by itself.
- `scripts/ka.py`: `prepass`, `files`, `coverage`, `ledger`, `context`, `selftest`.
