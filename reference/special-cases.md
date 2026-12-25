# Special cases

Read only when the case applies: switch `compact`, first run without a profile, a missing tool, a project without git.

## Compact (save tokens)

Switch `compact`, combinable with any level. Turn it on without the word too when the user says they want to save. Say in the plan what it drops.

- **No cluster, no theme hunt, no second round.** The blind reader stays, it is the cheapest step; then, from level `large` up, one reader per segment (`medium` has none). Only the main chat cross-checks.
- **Hot spots first.** The reader reads the prepass files (changed often, fixed often, untested) in full, the rest only along the paths. "Not read" is not followed up but named in the report.
- **Lean briefs.** Only the segment's lines from `known.md`. The agent reads only sections 2 and 5 of `hunting.md`.
- **Compact format** (`reference/briefs.md`, no. 7): one line per finding, at most 12, nothing below severity `medium`.
- **Smaller models:** blind reader, reader and cross-cut `model: "sonnet"`, profile exploration `model: "haiku"`. The fixer stays `opus`.
- **Click-through:** one pass, main role, main path, and only if fixes touch the UI.
- **Short report:** must and should get two lines per finding, could as a list, no sample code.
- **Short status:** one line per wave, nothing else.
- The stance, the proof rule and red-then-green stay unchanged. Savings come from breadth and words, never from proof.

## Create the profile (first run only)

An Explore agent reads and reports, changes nothing:
- **Kind and stack:** README, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, manifests (`package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`, `*.csproj`, `Package.swift`, `pubspec.yaml` …), monorepo folders.
- **Commands:** tests, type check, linter, build, dependency audit – from scripts, `Makefile`, CI files. Only commands that really exist in the project.
- **Running it:** `.claude/launch.json`, dev servers, ports, how mail/payments/external services are caught locally.
- **Entry points:** all routes, commands, jobs, webhooks, pages – as a list with file. The segments come from this.
- **Project rules** and helpers that must be used.

**Load:** derive from deploy files (processes, database live versus test, cache, queues). Unclear → ask once in the plan, with a suggestion.

## Project without git

`ka.py prepass`, `files` and `coverage` need git and exit with 2. Do not run `git init` in the user's project.
- **Name of the memory folder:** the project folder's own name.
- **Prepass:** list files and lines with `find` and `wc -l`, markers with `grep -rn --exclude=".env*" --exclude="*.env" --exclude-dir=".env*"`. There is no fix history; say so on the `Prepass:` line. Check by hand that every source file is in a segment.
- **Before the first fix:** copy the project (without secrets and dependencies) into the temp folder. `diff -ruN -x ".env*" -x "*.env" -x <dependency folder> <copy> <project>` replaces `git diff` for the fix reviewer (`-N` shows new and deleted files; give everything left out of the copy its own `-x`, or its content, secrets included, lands in the diff), and the copy replaces `git stash` for red-then-green.
- **Ledger:** status `fixed` and `-` as commit in the row itself, no `Fixed:` line. `ka.py ledger` and `ka.py context` work as usual.

## Without the desktop app

If a tool is missing, use the substitute – never abort because of it:
- no `propose_branch` / `change_directory` / `request_directory` → ask briefly in words, or `cd`.
- no built-in browser → the Chrome extension (`mcp__claude-in-chrome__*`), otherwise click through with `curl` and tests; name it under "Not checked".
- no `Agent` tool → work through the same briefs yourself one after another, level `compact`.
- no `python3`, or `ka.py context` finds no transcript → continue without measuring and update the ledger after every wave.
- no `python3` → run the commands from `scripts/ka.py` by hand (`git log`, `git grep`, `git diff`, `wc -l`), always without `.env` files.
