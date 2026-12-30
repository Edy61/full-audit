# full-audit

**A [Claude Code](https://claude.com/claude-code) skill that audits your whole project, not just the last diff.** It accepts a bug only with proof: this input, this wrong result. Clear bugs get a failing test first, then the fix.

[Deutsche Anleitung](README.de.md) · [Sample report](examples/report.md) · [Measured runs](docs/measurements.md) · [All details](docs/details.md)

![Shortened replay of a measured run on a Flask example app: three bugs with input and wrong result, then the totals: 106 findings, 56 fixed, tests from 4 to 52, grade D to C](examples/demo.svg)

## Try it

Inside Claude Code, in your project:

```
/plugin marketplace add edy61/full-audit
/plugin install full-audit@full-audit
/full-audit:full-audit medium read only
```

This only reports. It changes no code and uses at most 3 helper agents. Drop `read only` to have clear bugs fixed.

Or install it from the shell with [skills.sh](https://skills.sh) (English version only, the command is then `/full-audit`):

```bash
npx skills add Edy61/full-audit
```

## What it finds

Three of the 56 bugs it fixed in one public Flask example app:

| Input | Before | After |
|---|---|---|
| `PUT /api/users/<id>` with the body `null` | HTTP 500 | HTTP 400 with a message |
| `MAIL_USE_TLS=false` | turned TLS **on** | TLS off |
| Search with a page past the last one | HTTP 500 | empty page |

## How it works

1. **Splits by feature.** Each part takes UI, server, database and tests together.
2. **Hunts for bugs.** One agent reads without hints, others follow 13 targeted techniques.
3. **Tries to disprove them.** The agent that finds a bug never confirms it. No concrete case, no finding.
4. **Fixes test-first.** Red, then green. From `large` on, a fresh agent reviews every fix and the running app is clicked through.
5. **Writes a blunt report** with grades from A to F and the decisions left to you.

It works with any language, for web apps, APIs, command-line tools and libraries.

| Level | For | Helper agents at most |
|---|---|---|
| `medium` | a quick look, small projects | 3 |
| `large` | a project people use | 25 |
| `ultra` | money, health, personal data | 60 |

## Honest numbers

- Four full runs on public projects: 106, 81, 74 and 163 findings, of which 56, 32, 48 and 113 were fixed.
- 30 findings drawn at random from the first run: 17 real bugs, 11 true but small, 2 not proven or not a bug.
- On one project a plain one-sentence prompt found about a third of the bugs for a tenth of the tokens. It missed the only critical one. For a quick look, a plain prompt is a good deal.
- A full audit is expensive. The first run used a whole 5-hour usage window. Start with `medium`.

What it missed, what it cost and what changed since: [measured runs](docs/measurements.md).

## Safety

It reads no `.env` files, never pushes, never deploys. There is no server and no telemetry. Notes about your project stay in `~/.claude/`, outside your repo. [What it reads and sends](docs/details.md#what-it-reads-and-sends)

## Requirements

Claude Code, `git` and Python 3 (tested with 3.9 and 3.14, standard library only).

Did it report something wrong? [Open an issue](https://github.com/Edy61/full-audit/issues) with the case. If it found a real bug for you, a star helps others find it.

[Changelog](CHANGELOG.md) · [MIT licence](LICENSE)
