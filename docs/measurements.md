# Measured runs

What the skill found, what it missed and what it cost. Back to the [README](../README.md).

## First run: a Flask example application

![Summary: 106 findings, 56 fixed, tests from 4 to 52, grade D to C](../examples/run.png)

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

## Second run: a Node command-line server

With that rule. A public Node command-line server, 2,100 lines: 35 minutes and 13 helper agents instead of 1 h 45 min and 46. 81 findings (1 critical, 4 high, 23 medium, 43 low): 32 fixed in one commit, 37 left as decisions, 10 rejected, 2 open. Of 20 drawn at random, 9 were real bugs and 11 true but small, so the share of small stuff did not go down. The tests grew from 532 to 604; on re-running the whole suite one existing test file timed out, while it passes on its own. The size rule did not trigger by itself (the script counted test files) and the main chat started at 120,000 tokens, so it passed the limit after the first wave; both are fixed since, see the third run.

**The same project with a plain prompt.** One agent with a one-sentence task reported 39 findings in 4 minutes for about a tenth of the helper tokens. Roughly 25 overlap, 8 only it found. The one critical bug, a login check that one kind of request never reached, and the 32 tested fixes came only from the skill.

## Third run: TinyDB

TinyDB, a public Python library, 2,800 lines without tests: 18 helper agents, 31 minutes of helper time (3 h 43 min on the clock, with an interruption and waiting for the user). 74 findings (12 medium, 58 low, 4 rejected): 48 fixed in 2 commits, 22 left as decisions. Tests from 259 to 323, all green. Of 20 drawn at random, 9 were real bugs and 11 true but small. The size rule triggered by itself this time; the main chat still went over the limit after the readers. A plain one-agent prompt found 14 proven bugs in 3 minutes, 13 of them also in the skill's ledger; for pure code bugs it was nearly level with the skill's reading step. The difference came from the click-through, the fix review and the fixes themselves. Since then the plain prompt is the first step of every run, and `low` findings are only listed; the fourth run measures both.

## Fourth run: a Python Markdown parser

A public library: 26 helper agents, 163 findings (1 critical, 7 high, 115 medium, 38 low, 2 rejected), 113 fixed, 36 open, 12 left as decisions. Tests from 1,327 to 1,465, all green. The blind reader paid off: 41 findings, none refuted, 26 of them seen by no other reader, the one critical bug among them. Of 20 findings drawn at random, 8 were real bugs, 12 true but small, none wrong. The run was not cheaper: 4.2 million helper tokens, because too many rare deviations counted as `medium` and were fixed. The scale is stricter since then; that change is not measured yet.

## Five small projects at `medium`

parse, humanize, xmltodict, tabulate and mustache.js, 7,600 lines together, read only: five helper agents, 774,000 helper tokens, 17 minutes of helper time. 81 claims, all reproduced by running them; 1 was a duplicate. The other 80 after re-check: 3 high, 65 medium, 12 low. Nothing was fixed or clicked through, so the numbers do not compare directly with the runs above, and nobody has judged yet how many of them the projects themselves would call a bug.

## Not measured yet

`large` with its new helper limit, `ultra` as a whole, and a run with a context limit other than 150k.
