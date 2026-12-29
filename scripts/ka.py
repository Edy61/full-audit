#!/usr/bin/env python3
"""Helper for the komplettanalyse / full-audit skill. Python 3 stdlib only, read-only.

Does the mechanical counting so no agent spends tokens on it. Run inside the project repo:

  ka.py prepass            hot spots, fix history, big files, markers, disabled tests, untested files
  ka.py files              source files and lines per directory (to cut segments)
  ka.py coverage PROFILE   source files no segment names + lines per segment (profil.md / profile.md);
                           files in its line `Out of scope:` / `Nicht im Umfang:` are left out on purpose
  ka.py ledger LEDGER [final]   counts per status and severity (lauf.md / run.md). Exit 1 on: unresolved finding,
                           unknown status, no status table, malformed row, finding outside the table,
                           duplicate or empty ID,
                           fixed without commit, missing or unknown proof or severity, missing prepass/bets line.
                           With `final` (or `schluss`) a finding still only `confirmed` fails too;
                           the last line is RUN CLOSED when nothing is left. Also prints the context limit
                           chosen in the line `Context limit:` / `Kontext-Grenze:` (default 150000).
  ka.py diff               everything changed since the last commit, new files too, for the fix reviewer; environment
                           files are left out and the git index stays as it is
  ka.py learn FOLDER       what past runs teach: reads the ledgers of all projects in FOLDER (projects / projekte), prints
                           counts only (no project names, no titles): origins, proof, classes
  ka.py context [LIMIT [ROOM]]  context tokens of this chat and of its helper agents; exit 1 at LIMIT (default 150000)
                           or, if higher, at the context right after the last compaction plus ROOM (default 20000);
                           exit 2 when no usage is found. Bad arguments, files or no git repo: exit 2.
  ka.py selftest

German aliases: vorlauf, dateien, abdeckung, laufbuch, lernen, kontext.
"""
import collections
import contextlib
import fnmatch
import glob
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SRC = set(
    ".py .js .jsx .ts .tsx .mjs .cjs .vue .svelte .go .rs .java .kt .kts .swift .rb .php .cs .c .h .cc .cpp .hpp "
    ".m .mm .dart .scala .ex .exs .sh .bash .sql .html .css .scss "
    ".mts .cts .astro .sass .less .erb .ejs .hbs .twig .razor .cshtml .cxx .hh .hxx .ino .s .asm .zig .nim .cr .v .sv .vhd "
    ".lua .pl .pm .r .jl .hs .ml .mli .fs .fsx .vb .pas .f90 .clj .cljs .cljc .erl .hrl .el .lisp .scm .rkt .tcl .groovy "
    ".sol .gd .glsl .metal .proto .graphql .tf .zsh .fish .ps1 .bat".split()
)
SKIP = re.compile(
    r"(^|/)(node_modules|vendor|dist|build|out|\.next|target|__pycache__|\.venv|venv|coverage|Pods)(/|$)"
    r"|\.min\.|\.lock$|-lock\.|\.snap$|\.map$|\.generated\."
)
TEST = re.compile(
    r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|(^|/)tests?\.\w+$|(_test|\.test|\.spec|_spec)\.|(^|/)test_"
    r"|(?-i:Tests)(/|\.\w+$)",  # AppTests/, LoginTests.swift; the capital T keeps contests/ code
    re.I,
)
MARKERS = r"TODO|FIXME|HACK|XXX|shortcut:"
# POSIX classes, not \b: git grep -E on macOS does not know \b and would find nothing
_B = r"(^|[^[:alnum:]_])"
DISABLED = (
    r"pytest\.mark\.(skip|xfail)|@unittest\.skip|pytest\.skip\(|" + _B + r"(it|describe|test)\.(only|skip|skipIf|fixme)(\.each)?[(`]|" + _B + r"(x(it|describe|test)|fdescribe)\(|" + _B + r"t\.Skip(f|Now)?\(|self\.skipTest\(|#\[ignore[] =]"
    r"|@Disabled|@Ignore([^[:alnum:]_]|$)"
)
CONTEXT_LIMITS = (150000, 200000, 300000, 500000)  # tokens, the user picks; the first is the default and always the helpers' limit
SEGMENT_LIMIT = 4000  # lines one reader can take in whole; larger segments get split
UNRESOLVED = {"gemeldet", "reported"}
PENDING = {"bestätigt", "confirmed"}
FIXED = {"behoben", "fixed"}
KNOWN = UNRESOLVED | PENDING | FIXED | {"entscheidung", "decision", "offen", "open", "verworfen", "rejected"}
# S/T/D/C carry a number (S3-02), B/Q/W/X do not (W-01); so Q3-2026 and T-800 are prose, not IDs; a letter marks a sibling (S3-02b)
FINDING_ID = re.compile(r"\b(?:[STDCRF]\d+|[BQWX])-\d{1,3}[A-Za-z]?(?![0-9A-Za-z])")
# first word a cell may start with; anything else hides an unproven finding or a typo from the counts
CELL_WORDS = (
    ("PROOF", ("Proof", "Beleg"), {"proven", "derived", "belegt", "hergeleitet"}),
    ("SEVERITY", ("Severity", "Schwere"), {"critical", "high", "medium", "low", "kritisch", "hoch", "mittel", "niedrig"}),
)
# one line per commit instead of one edit per row: "Behoben: a1b2c3d: S2-02, S2-03"
FIXED_LINE = re.compile(r"^[-* \t]*(Behoben|Fixed)\**:[*` \t]*([0-9a-f]{7,40})\b(.*)$", re.M)
SMALL = 5000  # lines; below this every helper costs more than the code it reads
OUT_OF_SCOPE = re.compile(r"^[-* ]*(?:Out of scope|Nicht im Umfang)\**:(.*)$", re.M)  # profile line: left out on purpose
ENV = re.compile(r"(.*)\.env(?:rc|s|[^a-z].*)?", re.I | re.S)  # one file or folder name; may hold secrets: never listed, opened or searched
REQUIRED_LINES = (("Vorlauf:", "Prepass:"), ("Wetten:", "Bets:"))
LABEL = r"(?:Vorlauf|Prepass|Wetten|Bets|Nicht gelesen|Not read|Verdacht|Suspicion|Behoben|Fixed)(?:,[^:\n]*)?[*_`]*:"
# what must follow a required label: text on its line or a list item below it, but not the next label
CONTENT = r"[*_` \t]*(?:\n\s*(?:[-*+]|\d+[.)])[ \t]+)?[*_`]*(?!" + LABEL + r")[^*_`\s]"


def git(*args, check=False):
    # quotepath: otherwise git writes größe.py as "gr\303..." and the name matches nothing
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace", check=check).stdout


def env_part(path):
    """The path up to its first environment file or folder, or None: the one rule for what is never opened."""
    parts = path.split("/")
    for i, name in enumerate(parts):
        m = ENV.fullmatch(name)
        if m and not (m[1] and os.path.splitext(name)[1].lower() in SRC):  # my.env.ts is code
            return "/".join(parts[:i + 1])
    return None


def all_files(*exclude):
    """In the index, or new and not ignored; environment files included, so only for names."""
    # -z: without it git quotes non-ASCII names and they never match; check: outside a repo 0 files is a lie
    # dict: in a merge conflict git lists a file once per side
    return [f for f in dict.fromkeys(git("ls-files", "-z", "--cached", "--others", "--exclude-standard", *exclude, check=True).split("\0")) if f]


def listed(*exclude):
    return [f for f in all_files(*exclude) if not env_part(f)]


def project_files():
    return listed("--exclude=*_probe_*")  # drops only new files: a throwaway test is no source, a committed one is


def sources():
    return [f for f in project_files() if is_source(f) and not SKIP.search(f)]


def is_source(path):
    ext = os.path.splitext(path)[1]
    if env_part(path):
        return False
    if ext or not path:
        return ext.lower() in SRC
    try:  # no extension: a script with a shebang (bin/tool) is code, LICENSE and Makefile are not
        with open(path, "rb") as fh:
            return fh.read(2) == b"#!"
    except OSError:
        return False


def print_skipped():
    names = project_files()
    other = collections.Counter(os.path.splitext(f)[1].lower() or "(none)" for f in names if not SKIP.search(f) and not is_source(f))
    if other:
        print("\n## file types not counted as source - hand real code among them to a reader by name")
        print("  " + ", ".join(f"{ext} {n}" for ext, n in other.most_common()))
    # the path rule also hits folders with real code (build/, target/ ...); say so, or it is never read
    hit = [f for f in names if is_source(f) and SKIP.search(f)]
    if hit:
        print(f"\n## skipped by path rule, in no count and no segment: {len(hit)} files (tracked or new) - hand real code to a reader by name")
        print("  " + ", ".join(hit[:10]) + (" ..." if len(hit) > 10 else ""))


def loc(path):
    try:
        with open(path, "rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def top(counter, n):
    for name, count in counter.most_common(n):
        print(f"{count:6}  {name}")


def changed_files(current, *log_args):
    # --relative: same path base as ls-files when run from a subdirectory; current: deleted files are no hot spots
    names = git("log", "--relative", "--name-only", "--format=", *log_args).splitlines()
    return collections.Counter(n for n in names if n in current)


def grep(pattern):
    probes = set(listed()) - set(project_files())
    hidden = [":(exclude,literal)" + p for p in sorted({env_part(f) for f in all_files()} - {None})]
    return [l for l in git("grep", "-nIE", "--untracked", pattern, "--", ".", *hidden).splitlines() if l.split(":", 1)[0] not in probes]


def diff():
    os.chdir(git("rev-parse", "--show-toplevel", check=True).rstrip("\n"))
    index = git("rev-parse", "--git-path", "index").rstrip("\n")
    names = all_files() + git("ls-tree", "-rz", "--name-only", "HEAD", check=True).split("\0")  # HEAD: a deleted one shows its content too
    hidden = [":(exclude,literal)" + p for p in sorted({env_part(f) for f in names} - {None})]
    with tempfile.TemporaryDirectory() as d:
        copy = os.path.join(d, "index")
        if os.path.exists(index):
            shutil.copyfile(index, copy)
        env = {**os.environ, "GIT_INDEX_FILE": copy}  # `add -N` makes new files visible; in the real index it would block `git stash`
        subprocess.run(["git", "add", "-N", "--", ".", *hidden], env=env, check=True, capture_output=True, text=True)
        # straight to stdout: bytes and line ends stay as they are
        subprocess.run(["git", "diff", "--no-color", "--no-ext-diff", "HEAD", "--", ".", *hidden], env=env, check=True)


def prepass():
    files = sources()
    sizes = {f: loc(f) for f in files}
    total = sum(sizes.values())
    code = sum(n for f, n in sizes.items() if not TEST.search(f))  # tests are read along, they do not make a project big
    print(f"# prepass: {len(files)} source files, {total} lines ({code} without tests)")
    if code < SMALL:
        print(f"size: small (under {SMALL} lines) - at most 4 segments, one reader each, no cluster, one fix wave, one click-through")

    recent = changed_files(set(files), "--since=6 months ago")
    print("\n## changed most (6 months) — read these twice" if recent else "\n## changed most (whole history, nothing in the last 6 months)")
    top(recent or changed_files(set(files)), 20)

    fixes = ["-i", "--grep=fix", "--grep=bug", "--grep=hotfix", "--grep=behoben", "--grep=korrigier"]
    print("\n## touched most by fix commits — bugs cluster here")
    top(changed_files(set(files), *fixes), 15)

    print("\n## largest files")
    top(collections.Counter(sizes), 15)

    print("\n## markers (TODO/FIXME/HACK/XXX/shortcut:) per file")
    paths = (line.split(":", 1)[0] for line in grep(MARKERS))  # skip by path, not by what the line says
    top(collections.Counter(p for p in paths if not SKIP.search(p)), 15)

    print("\n## disabled tests")
    for line in [l for l in grep(DISABLED) if not SKIP.search(l.split(":", 1)[0])][:30]:
        print("  " + line[:160])

    # heuristic: a file counts as tested when its name appears anywhere in a test file
    tests = [f for f in files if TEST.search(f)]
    blob = " ".join(tests)
    for t in tests:
        try:
            blob += open(t, errors="replace").read()
        except OSError:
            pass
    untested = collections.Counter(
        {f: n for f, n in sizes.items() if n >= 80 and not TEST.search(f) and os.path.splitext(os.path.basename(f))[0] not in blob}
    )
    print(f"\n## no test mentions these (heuristic, >=80 lines) — {len(tests)} test files")
    top(untested, 25)

    print_skipped()
    probes = [line for line in git("status", "--short", "-uall").splitlines() if "_probe_" in line]
    print("\n## leftover probe files: " + (", ".join(probes) if probes else "none"))


def files_by_dir():
    stats = collections.defaultdict(lambda: [0, 0])
    for f in sources():
        key = "/".join(f.split("/")[:3]) if f.count("/") >= 3 else os.path.dirname(f) or "."
        stats[key][0] += 1
        stats[key][1] += loc(f)
    print(" files   lines  directory")
    for key, (count, lines) in sorted(stats.items(), key=lambda kv: -kv[1][1]):
        print(f"{count:6} {lines:7}  {key}")


def tokens(text):
    """Backticked names in a profile's table rows, e.g. `auth.py`, `konto/*`, `Header`."""
    found = []
    for tok in re.findall(r"`([^`\n]+)`", text):
        tok = re.sub(r"^\./(?=.*/)", "", tok.strip())  # `./main.py` keeps it: the only way to name a file in the root
        tok = tok.rstrip("*") if re.search(r"/\*+$", tok) else tok  # `konto/*` = the directory
        # a space is fine inside a path (`My Docs/a.py`), not in a command (`npm test`)
        if (len(tok) >= 3 or re.match(r"\w/$", tok)) and not re.search(r"[<>|]", tok) and (" " not in tok or "/" in tok or re.search(r"\.\w+$", tok)):
            found.append(tok)
    return found


def matches(path, tok):
    """Whole path segments only: `auth.py` is not `oauth.py`, `konto/` is not `oldkonto/`."""
    if "*" in tok or "?" in tok:
        tok = tok.replace("[", "[[]")  # `app/[id]/*.tsx` names a folder, not a set of letters
        # shortcut: fnmatch's * also crosses /, so `src/*.py` covers src/a/b.py; use a glob engine if that bites
        return fnmatch.fnmatchcase(path, tok) or fnmatch.fnmatchcase(path, tok.replace("**/", ""))
    p = "/" + path
    if tok.endswith("/"):
        return "/" + tok in p
    return p.endswith("/" + tok) or "/" + tok + "/" in p or os.path.splitext(os.path.basename(path))[0] == tok


def named(files, tok):
    """The files a name from the profile covers."""
    path = re.sub(r"^\./", "", tok)
    if re.search(r"[*?]", path):  # `./*.py`: only the root itself
        return [f for f in files if matches(f, path) and (tok == path or "/" not in f)]
    if "/" in tok:
        exact = [f for f in files if f == path or f.startswith(path.rstrip("/") + "/")]
        if exact or tok != path or os.path.exists(path):  # a path that exists from the root means that place, not legacy/<path> too
            return exact
    hit = [f for f in files if matches(f, path)]
    folder = f"/{path.rstrip('/')}/"
    # where the name was found: the parent of the folder it names, else the folder of the file
    if len({("/" + f).split(folder, 1)[0] if folder in "/" + f else os.path.dirname("/" + f).rstrip("/") for f in hit}) > 1:
        print(f"     AMBIGUOUS `{tok}`: {len(hit)} files in different folders count as covered - name the path from the project root")
    return hit


def coverage(profile):
    text = open(profile, encoding="utf-8").read()
    # other numbered tables (click-through passes) are no segments; without such a heading every table counts
    scoped = bool(re.search(r"^##? .*segment", text, re.I | re.M))
    rows, inside = [], not scoped
    for line in text.splitlines():
        if scoped and re.match(r"##? ", line):
            inside = "segment" in line.lower()
        elif inside and line.lstrip().startswith("|"):
            rows.append(line)
    files = sources()
    sizes = {f: loc(f) for f in files}
    covered = set()
    segments = empty = split = 0
    print("## lines per segment")
    for row in rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if not cells or not cells[0].isdigit():
            continue
        names = tokens(row)
        hit = {f for tok in names for f in named(files, tok)}
        covered |= hit
        lines = sum(sizes[f] for f in hit)
        read = [f for f in hit if not TEST.search(f)]
        too_big = sum(sizes[f] for f in read) > SEGMENT_LIMIT
        segments += 1
        empty += not hit
        split += too_big and len(read) > 1  # one huge file cannot be split in the table, only in the briefs
        flag = "  <-- SPLIT" + (" (one file: hand it out in line ranges)" if len(read) == 1 else "") if too_big else "" if hit else "  <-- EMPTY (no file matches a backticked name)"
        print(f"{cells[0]:>3}  {lines:7} lines {len(hit):4} files  {cells[1] if len(cells) > 1 else ''}{flag}")
    left_out = set()
    for tok in tokens("\n".join(OUT_OF_SCOPE.findall(text))):
        hit = set(named(files, tok))
        left_out |= hit
        if not hit:
            print(f"     NO MATCH `{tok}`: named as out of scope, but no source file has that name")
    left_out -= covered
    if left_out:
        print(f"\n## out of scope on purpose: {len(left_out)} files, {sum(sizes[f] for f in left_out)} lines")
    covered |= left_out
    loose_tests = [f for f in files if f not in covered and TEST.search(f)]
    rest = sorted((f for f in files if f not in covered and not TEST.search(f)), key=lambda f: -sizes[f])
    print(f"\n## tests no segment names: {len(loose_tests)} (hand each to the segment it tests)")
    print(f"## in no segment: {len(rest)} of {len(files)} files, {sum(sizes[f] for f in rest)} lines")
    for f in rest:
        print(f"{sizes[f]:6}  {f}")
    print_skipped()
    if not segments:
        print("NO SEGMENT ROWS: the profile needs a table with one row per segment, first cell the number")
    return 1 if rest or empty or split or not segments else 0


def parse_ledger(text):
    """Rows of the markdown table that has a 'Status' column, as dicts; plus rows whose cell count is off."""
    header, out, bad, last = None, [], [], None
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) for c in cells):  # the |---|---| line
            if last is not None:  # the row before it was the header of another table, one without Status
                last.pop()
                header = None
            last = None
        elif "Status" in [c.strip("*`_ ") for c in cells]:  # | **Status** | is the same header
            header, last = [c.strip("*`_ ") for c in cells], None
        elif header and len(cells) == len(header):
            out.append(dict(zip(header, cells)))
            last = out
        elif header:
            bad.append(line.strip())  # a stray `|` in a cell must not make a finding vanish
            last = bad
    return out, bad


def first_word(cell):
    return ((cell or "").strip("*`_ ").split() or ["?"])[0].lower().strip("*`_.,:")  # **gemeldet** = gemeldet


def ledger(path, mode=""):
    if mode not in ("", "final", "schluss"):
        raise ValueError(f"unknown mode {mode!r}; usage: ka.py ledger LEDGER [final|schluss]")
    text = open(path, encoding="utf-8").read()
    rows, bad = parse_ledger(text)
    for r in rows:
        if "ID" in r:
            r["ID"] = r["ID"].strip("*`_ ")  # **S1-02** is the same ID
    problems = []
    for word, commit, rest in FIXED_LINE.findall(text):
        for r in rows:
            if r.get("ID") in FINDING_ID.findall(rest):
                if first_word(r["Status"]) in PENDING | FIXED:
                    r["Status"], r["Commit"] = word.lower(), r.get("Commit", "").strip() or commit
                else:  # reported: nobody re-checked it yet; decision, rejected: settled in its own row, never by a list
                    problems.append(f"FIXED LINE names {r['ID']} but its row says {first_word(r['Status'])}: change the row or the line")
    status = collections.Counter(first_word(r["Status"]) for r in rows)
    valid = [r for r in rows if first_word(r["Status"]) not in ("verworfen", "rejected")]  # a rejected finding is no finding
    counts = {}
    for label, columns, words in CELL_WORDS:
        counts[label] = collections.Counter()
        for r in valid:
            cell = next((r[c] for c in columns if c in r), None)  # one of several tables may lack the column
            word = ((cell or "").lower().split() or [""])[0].strip("*`_.,:")
            counts[label][word or "?"] += 1
            if cell is not None and word not in words:
                problems.append(f"UNKNOWN {label} {cell!r}: " + " | ".join(list(r.values())[:2]))
    print(f"findings: {len(rows)}  " + "  ".join(f"{k}={v}" for k, v in status.most_common()))
    if any(c in r for r in rows for c in ("Severity", "Schwere")):
        print(f"severity ({len(valid)} without rejected): " + "  ".join(f"{k}={v}" for k, v in counts["SEVERITY"].most_common()))
    unresolved = UNRESOLVED | (PENDING if mode in ("final", "schluss") else set())
    problems += [f"MALFORMED ROW (cell count differs from header; no | inside cells): {line}" for line in bad]
    if not re.search(r"^\s*\|.*\bStatus\b", text, re.M):
        problems.append("NO STATUS TABLE: the ledger needs a table with a 'Status' column")
    for r in rows:
        if first_word(r["Status"]) in unresolved:
            problems.append("UNRESOLVED: " + " | ".join(list(r.values())[:4]))
        elif first_word(r["Status"]) not in KNOWN:
            problems.append("UNKNOWN STATUS: " + " | ".join(list(r.values())[:4]))
        elif first_word(r["Status"]) in FIXED and not r.get("Commit", "").strip():
            problems.append("FIXED WITHOUT COMMIT: " + " | ".join(list(r.values())[:2]))
    # findings kept as prose above the table are invisible to every count
    in_table = collections.Counter(r.get("ID", "") for r in rows)
    problems += ["EMPTY ID: a row has no ID" if not i else f"DUPLICATE ID: {i}" for i, n in in_table.items() if n > 1 or not i]
    prose = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("|"))
    loose = set(FINDING_ID.findall(prose)) - set(in_table)
    # so are rows that start with an ID in a table without Status, unless the ID only refers to a counted row
    starts = {l.strip().strip("|").split("|")[0].strip("*`_ ") for l in text.splitlines() if l.lstrip().startswith("|") and l.strip() not in bad}
    loose = sorted(loose | ({i for i in starts if FINDING_ID.fullmatch(i)} - set(in_table)))
    if loose:
        problems.append(f"NOT IN TABLE ({len(loose)}): " + " ".join(loose))
    for names in REQUIRED_LINES:
        if not any(re.search(n + CONTENT, text) for n in names):
            problems.append("MISSING LINE: " + " / ".join(names))
    limit = CONTEXT_LIMITS[0]
    chosen = re.search(r"(?:Context limit|Kontext-Grenze)[*_`]*:[*_`]*([^\n·|]*)", prose)
    if chosen:
        digits = re.sub(r"\D", "", chosen[1])
        if digits in map(str, CONTEXT_LIMITS):
            limit = int(digits)
        else:
            problems.append(f"UNKNOWN CONTEXT LIMIT {chosen[1].strip()!r}: use one of " + ", ".join(map(str, CONTEXT_LIMITS)))
    # hooks/compact.ts reads the limit and RUN CLOSED; last, because a pipe through tail keeps the end
    print("\n".join([*problems, f"context limit: {limit}"]))
    if mode in ("final", "schluss") and not problems:
        print("RUN CLOSED")
    return 1 if problems else 0


def learn(folder):
    """Counts over the ledgers of all projects. Names no project and quotes no title: the output may end up in any chat."""
    if not os.path.isdir(folder):
        raise ValueError(f"no such folder: {folder}")
    paths = sorted(p for name in ("run*.md", "lauf*.md") for p in glob.glob(os.path.join(glob.escape(folder), "*", name)))
    origins, proofs, classes = (collections.defaultdict(collections.Counter) for _ in range(3))
    projects, runs, skipped, unreadable = set(), 0, 0, 0
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                rows, bad = parse_ledger(f.read())
        except (OSError, ValueError):  # one broken file must not cost the counts of all others; its path names a project
            unreadable += 1
            continue
        skipped += len(bad)
        runs += bool(rows)
        for r in rows:
            project = os.path.dirname(path)
            projects.add(project)
            status = first_word(r["Status"])
            severity, proof = first_word(r.get("Severity", r.get("Schwere"))), first_word(r.get("Proof", r.get("Beleg")))
            # low and open: written down, never re-checked (step B)
            if status in UNRESOLVED or status not in KNOWN or (severity in ("low", "niedrig") and status in ("open", "offen")):
                kind = "unchecked"
            elif status in ("verworfen", "rejected"):
                kind = "duplicate" if re.search(r"doppelt|duplicate", r["Status"], re.I) else "rejected"
            else:
                kind = "held"
            origin = re.match(r"[A-Z]", r.get("ID", "").strip("*`_ "))
            tables = [(origins, {"C": "D", "X": "Q"}.get(origin[0], origin[0]) if origin else "?")]  # German letters: D click, Q cross-cut
            tables.append((proofs, proof if proof in CELL_WORDS[0][2] else "?"))  # any other text could name a project
            for table, key in tables:
                table[key][kind] += 1
                table[key]["severe"] += kind == "held" and severity in ("hoch", "high", "kritisch", "critical")
            if kind == "held":
                name = re.split(r"[/,(;:]", r.get("Class", r.get("Klasse")) or "?")[0].strip("*`_ ").lower() or "?"
                classes[name][project] += 1
    print(f"runs: {runs} in {len(projects)} projects" + (f"; {skipped} malformed rows skipped" if skipped else "")
          + (f"; {unreadable} ledgers not readable" if unreadable else ""))
    if not runs:
        return 0
    words = {"B": "blind reader", "S": "segment readers", "T": "theme hunters", "Q": "cross-cut", "D": "click-through",
             "W": "tools", "R": "second round", "F": "fix reviewer"}
    for title, table in (("origin", origins), ("proof", proofs)):
        print(f"\nby {title}: held up (of them high or critical) / rejected / duplicate / never checked")
        for key, c in sorted(table.items(), key=lambda x: -x[1]["held"]):
            print(f"  {words.get(key, key) if table is origins else key}: {c['held']} ({c['severe']}) / {c['rejected']} / {c['duplicate']} / {c['unchecked']}")
    print("\nclasses that held up in 2 or more projects (findings, projects):")
    common = [(len(c), sum(c.values()), name) for name, c in classes.items() if len(c) > 1 and name != "?"]
    for n, total, name in sorted(common, reverse=True)[:15]:
        print(f"  {name}: {total}, {n}")
    return 0


def usage_series(path, marks=None):
    """Context size (input + cache tokens) of each model turn in a transcript.
    marks, if given, collects (trigger, tokens before, index of the next turn) for each compaction."""
    out, last = [], None
    with open(path, "rb") as f:
        for line in f:
            try:  # odd lines (non-dict message, string counts) are skipped, not fatal
                row = json.loads(line)
                if marks is not None and row.get("subtype") == "compact_boundary":
                    meta = row.get("compactMetadata") or {}
                    marks.append((meta.get("trigger", "?"), meta.get("preTokens", "?"), len(out)))
                m = row.get("message") or {}
                u = m.get("usage")
                if u and m.get("role") == "assistant" and m.get("model") != "<synthetic>":
                    size = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                    if m.get("id") and m["id"] == last:  # one answer is written as several rows with the same usage
                        out[-1] = size
                    else:
                        out.append(size)
                    last = m.get("id")
            except (ValueError, AttributeError, TypeError):
                continue
    return out


def context(limit=CONTEXT_LIMITS[0], room="20000"):
    limit, room = int(limit), int(room)
    if limit <= 0 or room < 0:
        raise ValueError(f"LIMIT must be a positive number and ROOM not negative, got {limit} {room}")
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    folder = os.getcwd()
    # the own chat first, wherever it started: the newest file here may be another chat's
    chats = sorted(glob.glob(os.path.join(glob.escape(root), "*", glob.escape(sid) + ".jsonl")), key=os.path.getmtime) if sid else []
    while not chats:  # the session may sit in a parent folder (the project is a subfolder of it)
        base = os.path.join(root, re.sub(r"[^A-Za-z0-9]", "-", folder))
        chats = sorted(glob.glob(os.path.join(glob.escape(base), "*.jsonl")), key=os.path.getmtime)
        if os.path.dirname(folder) == folder:
            break
        folder = os.path.dirname(folder)
    if not chats:
        print(f"no transcript for {os.getcwd()} or a parent folder under {root} - cannot measure; update the ledger after every wave instead")
        return 2
    marks = []
    series = usage_series(chats[-1], marks=marks)
    name = os.path.basename(chats[-1])
    if not series:
        print(f"context: unknown - no assistant turn with usage in {name}")
        return 2
    now = series[-1]
    agent_limit = min(limit, CONTEXT_LIMITS[0])  # helpers start fresh: neither the floor below nor a higher limit chosen for the main chat is theirs
    if marks:
        floor, where = (series[marks[-1][2]] if marks[-1][2] < len(series) else 0), "right after the last compaction"
    else:  # no compaction yet: tools and skills alone can fill most of the limit before the first step
        floor, where = series[0], "at the chat's first turn"
    if floor and floor + room > limit:  # the chat cannot get below the floor; a limit next to it would fire all the time
        limit = floor + room
        print(f"limit {limit} = floor {floor} + {room} (context {where} plus working room)")
    print(f"context: {now} tokens (limit {limit}) in {name} (session folder {os.path.basename(os.path.dirname(chats[-1]))})")
    print(f"spent: {sum(series)} input tokens in {len(series)} turns of this chat")  # each turn pays its whole context again
    if marks:
        trigger, before, i = marks[-1]
        after = series[i] if i < len(series) else "?"
        print(f"compactions: {len(marks)}; last: {trigger} at {before} -> {after} tokens")
    else:
        print("compactions: none")
    window = os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", "")
    if not window.isdigit():
        print("auto-compact: CLAUDE_CODE_AUTO_COMPACT_WINDOW not set - Claude Code compacts only near the model's own limit")
    else:
        print(f"auto-compact: {window}" + (f" - ABOVE LIMIT {limit}: Claude Code compacts later than the limit" if int(window) > limit
                                             else f" - BELOW LIMIT {limit}: Claude Code compacts first" if int(window) < limit else ""))
    big = []
    for f in glob.glob(os.path.join(chats[-1][:-6], "subagents", "*.jsonl")):
        s = usage_series(f)
        if s and max(s) >= agent_limit:
            try:
                name = json.load(open(f[:-6] + ".meta.json")).get("description", "")
            except (OSError, ValueError, AttributeError):
                name = os.path.basename(f)
            big.append((os.path.getmtime(f), sum(s), len(s), max(s), name))
    if len(big) > 10:
        print(f"agents over the limit in this chat: {len(big)}, the latest 10:")
    for _, total, turns, peak, name in sorted(big, reverse=True)[:10]:
        print(f"AGENT OVER LIMIT: {name} | peak {peak} | {turns} turns | {total} input tokens in all -> give the next one less")
    if now >= limit:
        print("OVER LIMIT: update the ledger now; end the turn only if a note says automatic compaction is ready, else keep working lean (see SKILL.md, context limit)")
    return 1 if now >= limit else 0


def selftest():
    for name in [n for n in os.environ if n.startswith("GIT_")]:
        del os.environ[name]  # set inside a git hook; the test repos below would become the real one
    row = "| 1 | Konto | `registrieren`, `konto/*`, `Header`, `npm test`, `x` | `auth.py` |"
    assert tokens(row) == ["registrieren", "konto/", "Header", "auth.py"], tokens(row)
    assert matches("apps/web/app/konto/page.tsx", "konto/") and not matches("apps/web/kontoauszug.ts", "konto/")
    table = "| ID | Titel | Schwere | Status |\n|---|---|---|---|\n| S1-01 | a | hoch | behoben |\n| S1-02 | b | mittel | gemeldet |\n"
    rows, _ = parse_ledger(table)
    assert [r["Status"] for r in rows] == ["behoben", "gemeldet"], rows
    assert TEST.search("backend/tests/test_auth.py") and TEST.search("src/a.test.ts") and not TEST.search("src/contest.ts")
    assert SKIP.search("web/node_modules/x/i.js") and not SKIP.search("src/builder.py")
    # the deliberate failures below print problem lines; keep them out of the log so only "selftest ok" shows
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f, contextlib.redirect_stdout(io.StringIO()):
        f.write("Vorlauf: ok\nWetten: 1\n| ID | Titel | Status | Commit |\n|---|---|---|---|\n| S1-01 | a | behoben | abc |\n| S1-02 | b | bestätigt | |\n")
        f.flush()
        assert ledger(f.name) == 0 and ledger(f.name, "schluss") == 1
        f.write("- D1-01 hoch: Liste statt Zeile\n| S1-03 | c | behoben | |\n")
        f.flush()
        assert ledger(f.name) == 1
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as f:
        f.write('{"message":{"role":"assistant","usage":{"input_tokens":5,"cache_read_input_tokens":100}}}\nkaputt\n')
        f.flush()
        assert usage_series(f.name) == [105]
    checks = {}
    script = os.path.abspath(__file__)  # before any chdir

    def check(name):
        return lambda fn: checks.setdefault(name, fn)

    @check("S1-01 malformed row")
    def _():
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
            f.write("Vorlauf: ok\nWetten: 1\n| ID | Titel | Status | Commit |\n|---|---|---|---|\n| S1-01 | a|b | gemeldet | |\n")
            f.flush()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                assert ledger(f.name, "schluss") == 1
            assert "MALFORMED" in out.getvalue(), out.getvalue()

    @check("S1-02 tokens")
    def _():
        t = tokens("| 2 | x | `src/**/*.py`, `./lib/a.py`, `My Docs/b.py`, `*.ts`, `R/*`, `./*`, `/*`, `x` |")
        assert t == ["src/**/*.py", "lib/a.py", "My Docs/b.py", "*.ts", "R/"], t
        assert matches("R/a.r", "R/") and not matches("src/bar/a.r", "R/")
        assert matches("src/a/b.py", "src/**/*.py") and matches("src/b.py", "src/**/*.py") and not matches("src/b.ts", "src/**/*.py")
        assert matches("My Docs/b.py", "My Docs/b.py") and not matches("web/a.tsx", "*.ts")

    @check("S1-03 segment boundaries")
    def _():
        assert matches("lib/auth.py", "auth.py") and not matches("lib/oauth.py", "auth.py")
        assert not matches("oldkonto/a.ts", "konto/") and matches("src/Header.tsx", "Header") and matches("auth.py", "auth.py")

    @check("S1-04/05 git")
    def _():
        with tempfile.TemporaryDirectory() as d:
            here = os.getcwd()
            os.chdir(d)
            try:
                try:
                    sources()
                    raise AssertionError("sources() outside a repo must fail")
                except subprocess.CalledProcessError:
                    pass
                git("init", "-q")
                open("ä.py", "w").close()
                git("add", ".")
                assert sources() == ["ä.py"], sources()
            finally:
                os.chdir(here)

    @check("S1-07/08 cli errors")
    def _():
        with tempfile.NamedTemporaryFile("wb", suffix=".md") as f:
            f.write(b"Vorlauf: ok\nWetten: 1\n| ID | Status |\n|---|---|\n")
            f.flush()
            ok = subprocess.run([sys.executable, __file__, "ledger", f.name, "final"], capture_output=True)
            assert ok.returncode == 0, ok
            f.write(b"\xff\xfe")
            f.flush()
            for args in (["ledger", f.name.replace(".md", ".x.md"), "final"], ["ledger", "x", "finl"], ["ledger", __file__, "finl"],
                         ["ledger"], ["ledger", "a", "b", "c"], ["nope"], ["laufbuch", f.name], ["kontext", "abc"], ["kontext", "0"]):
                r = subprocess.run([sys.executable, __file__, *args], capture_output=True, text=True)
                assert r.returncode == 2 and "Traceback" not in r.stderr and len(r.stderr.splitlines()) == 1, (args, r)

    @check("S1-10/11 transcripts")
    def _():
        with tempfile.TemporaryDirectory() as d:
            base = os.path.join(d, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.getcwd()))
            os.makedirs(os.path.join(base, "chat", "subagents"))
            bad = '{"message":"hi"}\n[1]\n{"message":{"role":"assistant","usage":{"input_tokens":"7"}}}\n'
            with open(os.path.join(base, "chat.jsonl"), "w") as f:
                f.write(bad + '{"message":{"role":"assistant","usage":{"input_tokens":5}}}\n')
            with open(os.path.join(base, "chat", "subagents", "a.jsonl"), "w") as f:
                f.write('{"message":{"role":"assistant","usage":{"input_tokens":9}}}\n')
            with open(os.path.join(base, "chat", "subagents", "a.meta.json"), "w") as f:
                f.write("[1]")
            old = os.environ.get("CLAUDE_CONFIG_DIR")
            os.environ["CLAUDE_CONFIG_DIR"] = d
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    assert context("1", "0") == 1
                assert "context: 5 tokens" in out.getvalue() and "chat.jsonl" in out.getvalue(), out.getvalue()
                for i in range(12):  # the latest agent is listed, however small
                    for ext, body in ((".jsonl", '{"message":{"role":"assistant","usage":{"input_tokens":%d}}}\n' % (99 - i)), (".meta.json", '{"description":"agent %d"}' % i)):
                        with open(os.path.join(base, "chat", "subagents", f"n{i}{ext}"), "w") as f:
                            f.write(body)
                    os.utime(os.path.join(base, "chat", "subagents", f"n{i}.jsonl"), (2e9 + i, 2e9 + i))
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    context("1", "0")
                assert "AGENT OVER LIMIT: agent 11 " in out.getvalue() and "in this chat: 13" in out.getvalue(), out.getvalue()
                with open(os.path.join(base, "chat.jsonl"), "w") as f:
                    f.write(bad)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    assert context() == 2
                assert "unknown" in out.getvalue() and "context: 0" not in out.getvalue(), out.getvalue()
            finally:
                os.environ.pop("CLAUDE_CONFIG_DIR") if old is None else os.environ.__setitem__("CLAUDE_CONFIG_DIR", old)

    @check("S1-12 finding ids")
    def _():
        assert not FINDING_ID.findall("Q3-2026, T-800, S1-1234"), FINDING_ID.findall("Q3-2026, T-800, S1-1234")
        assert FINDING_ID.findall("S1-01 D12-123 W-10 Q-03 B-01 AB-12") == ["S1-01", "D12-123", "W-10", "Q-03", "B-01"]
        assert FINDING_ID.findall("F1-1 D2-10") == ["F1-1", "D2-10"]

    @check("T1 fixed line, root test file, empty segment, size")
    def _():
        assert TEST.search("tests.py") and TEST.search("app/test.js") and not TEST.search("app/testimonials.py")
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
            f.write("Vorlauf: ok\nWetten: 1\n| ID | Titel | Status | Commit |\n|---|---|---|---|\n"
                    "| S1-01 | a | bestätigt | |\n| S1-02 | b | bestätigt | |\n| S1-03 | c | Entscheidung | |\n"
                    "Behoben: abc1234: S1-01, S1-02\n")
            f.flush()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                assert ledger(f.name, "schluss") == 0, out.getvalue()
            assert "behoben=2" in out.getvalue(), out.getvalue()
            f.write("Fixed: abc1234: S1-03, S9-99\n")  # a decision is not fixed by a list; S9-99 is in no row
            f.flush()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                assert ledger(f.name) == 1
            assert "FIXED LINE" in out.getvalue() and "S1-03" in out.getvalue() and "NOT IN TABLE (1): S9-99" in out.getvalue(), out.getvalue()
        with tempfile.TemporaryDirectory() as d:
            here = os.getcwd()
            os.chdir(d)
            try:
                git("init", "-q")
                with open("a.py", "w") as f:
                    f.write("x\n")
                git("add", ".")
                os.mkdir("sub")
                open("sub/a.py", "w").close()
                git("add", ".")
                for body, want in (("# no table\n", "NO SEGMENT ROWS"), ("| 1 | A | `a.py` |\n| 2 | B | `gone.py` |\n", "EMPTY"),
                                   ("| 1 | A | `a.py` |\n| 2 | B | `gone.py` |\n", "AMBIGUOUS `a.py`: 2 files")):
                    with open("p.md", "w") as f:
                        f.write(body)
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        assert coverage("p.md") == 1
                    assert want in out.getvalue(), out.getvalue()
                # left out on purpose: named, not counted as uncovered; a name that matches nothing is reported
                with open("sub/b.py", "w") as f:
                    f.write("x\n")
                git("add", ".")
                segment = "## Segments\n| 1 | A | `./a.py`, `sub/a.py` |\n"
                for line, want, code in (("", "in no segment: 1 of", 1), ("Out of scope: `sub/b.py`\n", "out of scope on purpose: 1 files, 1 lines", 0),
                                         ("- **Nicht im Umfang:** `sub/*`\n", "out of scope on purpose: 1 files, 1 lines", 0),
                                         ("Out of scope: `gone.py`\n", "NO MATCH `gone.py`", 1)):
                    with open("p.md", "w") as f:
                        f.write(segment + line)
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        assert coverage("p.md") == code, (line, out.getvalue())
                    assert want in out.getvalue(), out.getvalue()
                os.mkdir("test")
                for name, body in (("test/a.test.js", "x\n" * SMALL), ("tool", "#!/bin/sh\n"), ("LICENSE", "MIT\n")):
                    with open(name, "w") as f:
                        f.write(body)
                git("add", ".")
                assert "tool" in sources() and "LICENSE" not in sources(), sources()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    prepass()
                assert "size: small" in out.getvalue(), out.getvalue()
            finally:
                os.chdir(here)
        assert FINDING_ID.findall("R3-01 F2-04 F-16 RFC-822") == ["R3-01", "F2-04"], FINDING_ID.findall("R3-01 F2-04 F-16 RFC-822")

    @check("A1 fixed word, second table, ids, skipped folders, profile scope")
    def _():
        def run(body):
            with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
                f.write("Prepass: ok\nBets: 1\n" + body)
                f.flush()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    return ledger(f.name, "final"), out.getvalue()

        head = "| ID | Title | Status | Commit |\n|---|---|---|---|\n"
        code, out = run(head + "| S1-01 | a | fixed | abc1234 |\n| S1-02 | b | confirmed | |\n\nFixed: def5678: S1-02\n")
        assert code == 0 and "fixed=2" in out and "behoben" not in out, out
        other = "\n| Segment | Bet | Result |\n|---|---|---|\n| 1 | x | hit |\n\n| No | What | How | Ok |\n|---|---|---|---|\n| 1 | x | y | yes |\n"
        assert run(head + "| S1-01 | a | fixed | abc1234 |\n" + other) == (0, "findings: 1  fixed=1\ncontext limit: 150000\nRUN CLOSED\n"), run(head + other)
        code, out = run(head + "| S1-01 | a | fixed | abc1234 |\n| S1-01 | a | decision | |\n|  | c | open | |\n")
        assert code == 1 and "DUPLICATE ID: S1-01" in out and "EMPTY ID" in out, out
        with tempfile.TemporaryDirectory() as d:
            here = os.getcwd()
            os.chdir(d)
            try:
                git("init", "-q")
                os.mkdir("build")
                for name in ("a.py", "build/deploy.sh"):
                    with open(name, "w") as f:
                        f.write("it.skip(\n")  # a disabled test in a skipped folder is not listed
                git("add", ".")
                with open("p.md", "w") as f:
                    f.write("## Segments\n| 1 | A | `a.py` |\n\n## Click-through\n| 1 | Buyer | log in |\n")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    assert coverage("p.md") == 0, out.getvalue()
                    prepass()
                assert out.getvalue().count("build/deploy.sh") == 2 and "EMPTY" not in out.getvalue(), out.getvalue()
                assert "a.py:1:it.skip(" in out.getvalue(), out.getvalue()
            finally:
                os.chdir(here)

    @check("R2 ledger strictness")
    def _():
        def run(body, mode=""):
            with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
                f.write("Vorlauf: ok\nWetten: 1\n" + body)
                f.flush()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    return ledger(f.name, mode), out.getvalue()

        head = "| ID | Titel | Status | Commit |\n|---|---|---|---|\n"
        assert "NO STATUS TABLE" in run("| ID | Titel | Zustand |\n|---|---|---|\n| S1-01 | a | gemeldet |\n")[1]
        assert run(head)[0] == 0  # a fresh ledger: header, no rows yet
        for cell in ("**gemeldet**", "wontfix", "", "`reported`", "Gemeldet."):
            code, out = run(head + f"| S1-01 | a | {cell} | |\n")
            assert code == 1 and ("UNKNOWN STATUS" in out or "UNRESOLVED" in out), (cell, out)
        assert run(head + "|  | a | gemeldet | |\n")[0] == 1
        ok = "| S1-01 | a | offen | |\n| S1-02 | b | verworfen (doppelt) | |\n| S1-03 | c | Entscheidung | |\n| S1-04 | d | fixed | abc |\n"
        assert run(head + ok, "schluss") == (0, "findings: 4  offen=1  verworfen=1  entscheidung=1  fixed=1\ncontext limit: 150000\nRUN CLOSED\n"), run(head + ok, "schluss")
        sev = "| ID | Schwere | Status | Commit |\n|---|---|---|---|\n| S1-01 | hoch | offen | |\n| S1-02 | hoch | verworfen (doppelt) | |\n| S1-03 | mittel | Entscheidung | |\n| S1-04 | mittel | rejected | |\n"
        assert "severity (2 without rejected): hoch=1  mittel=1\n" in run(sev, "schluss")[1], run(sev, "schluss")
        prf = "| ID | Proof | Status | Commit |\n|---|---|---|---|\n| S1-01 | test | open | |\n| S1-02 | proven | open | |\n"
        assert run(prf)[1].count("UNKNOWN PROOF") == 1, run(prf)
        gap = "| ID | Severity | Proof | Status | Commit |\n|---|---|---|---|---|\n| S1-01 | hihg | | open | |\n| S1-02 | **High** | derived | open | |\n| S1-03 | | | rejected | |\n"
        code, out = run(gap, "final")
        assert code == 1 and out.count("UNKNOWN PROOF") == 1 and out.count("UNKNOWN SEVERITY") == 1, out
        # a sibling's letter belongs to the ID: fixing S3-02b must not mark S3-02
        sib = head + "| S3-02 | a | confirmed | |\n| S3-02b | b | confirmed | |\nFixed: abc1234: S3-02b\n"
        code, out = run(sib, "final")
        assert code == 1 and "UNRESOLVED: S3-02 |" in out and "S3-02b" not in out, out
        assert "NOT IN TABLE (1): S3-02c" in run(head + "| S3-02 | a | open | |\nalso S3-02c\n")[1]
        assert "FIXED WITHOUT COMMIT" in run("| ID | Titel | Status |\n|---|---|---|\n| S1-01 | a | behoben |\n")[1]
        assert run("| ID | Titel | **Status** |\n|---|---|---|\n| S1-01 | a | gemeldet |\n")[0] == 1

    @check("R2 prepass paths")
    def _():
        with tempfile.TemporaryDirectory() as d:
            here = os.getcwd()
            os.chdir(d)
            try:
                git("init", "-q")
                os.mkdir("app")
                with open("app/a.test.js", "w") as f:
                    f.write("xit('a')\n// TODO: use jquery.min.js\n")
                open("gone.py", "w").close()
                commit = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm"]
                git("add", ".")
                git(*commit, "fix one")
                git("rm", "-q", "gone.py")
                git(*commit, "fix two")
                os.chdir("app")  # from a subdirectory every list must use the same path base
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    prepass()
                o = out.getvalue()
                assert "gone.py" not in o and "app/a.test.js" not in o, o
                assert "a.test.js:1:xit(" in o and "1  a.test.js" in o.split("## markers")[1].split("##")[0], o
            finally:
                os.chdir(here)

    @check("R2 no transcript")
    def _():
        with tempfile.TemporaryDirectory() as d:
            old = os.environ.get("CLAUDE_CONFIG_DIR")
            os.environ["CLAUDE_CONFIG_DIR"] = d
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    assert context() == 2
            finally:
                os.environ.pop("CLAUDE_CONFIG_DIR") if old is None else os.environ.__setitem__("CLAUDE_CONFIG_DIR", old)

    @check("R4 one answer in several rows counts once")
    def _():
        row = lambda i, n: json.dumps({"message": {"role": "assistant", "id": i, "usage": {"input_tokens": n}}}) + "\n"
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as f:
            f.write(row("a", 100) + row("a", 100) + '{"message":{"role":"user"}}\n' + row("a", 100) + row("b", 120))
            f.flush()
            assert usage_series(f.name) == [100, 120], usage_series(f.name)

    @check("R3 context from a subfolder, compaction shown")
    def _():
        turn = lambda n: json.dumps({"message": {"role": "assistant", "usage": {"input_tokens": n}}}) + "\n"
        mark = json.dumps({"type": "system", "subtype": "compact_boundary", "compactMetadata": {"trigger": "manual", "preTokens": 500}}) + "\n"
        here, old = os.getcwd(), os.environ.get("CLAUDE_CONFIG_DIR")
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(os.path.realpath(d), "work", "game")
            os.makedirs(sub)
            log = os.path.join(d, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.dirname(sub)))
            os.makedirs(log)
            with open(os.path.join(log, "a.jsonl"), "w") as f:
                f.write(turn(500) + mark + turn(120) + turn(180))
            os.environ["CLAUDE_CONFIG_DIR"] = d
            os.chdir(sub)
            try:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    assert context("150", "0") == 1 and context("200", "0") == 0
                    # floor after the compaction is 120: room 40 -> limit 160 (180 is over), room 100 -> limit 220
                    assert context("150", "40") == 1 and context("150", "100") == 0
                assert "compactions: 1" in buf.getvalue() and "manual at 500 -> 120" in buf.getvalue(), buf.getvalue()
                assert "limit 220 = floor 120 + 100" in buf.getvalue(), buf.getvalue()
                # another chat in the same folder wrote last: the own session id wins over the newest file
                with open(os.path.join(log, "b.jsonl"), "w") as f:
                    f.write(turn(99))
                os.utime(os.path.join(log, "a.jsonl"), (1, 1))
                sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
                os.environ["CLAUDE_CODE_SESSION_ID"] = "a"
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        assert context("200", "0") == 0
                finally:
                    os.environ.pop("CLAUDE_CODE_SESSION_ID") if sid is None else os.environ.__setitem__("CLAUDE_CODE_SESSION_ID", sid)
                buf = io.StringIO()
                window = os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW")
                os.environ["CLAUDE_CODE_AUTO_COMPACT_WINDOW"] = "300"
                try:
                    with contextlib.redirect_stdout(buf):
                        context("150", "0"), context("300", "0")
                finally:
                    os.environ.pop("CLAUDE_CODE_AUTO_COMPACT_WINDOW") if window is None else os.environ.__setitem__("CLAUDE_CODE_AUTO_COMPACT_WINDOW", window)
                assert buf.getvalue().count("auto-compact: 300") == 2 and buf.getvalue().count("ABOVE LIMIT") == 1 and "BELOW LIMIT" not in buf.getvalue(), buf.getvalue()
                # no compaction yet: the chat's first turn is the floor
                with contextlib.redirect_stdout(buf):
                    assert context("150", "100") == 0
                assert "limit 199 = floor 99 + 100" in buf.getvalue(), buf.getvalue()
            finally:
                os.chdir(here)
                os.environ.pop("CLAUDE_CONFIG_DIR") if old is None else os.environ.__setitem__("CLAUDE_CONFIG_DIR", old)

    @check("R7 other languages, umlauts, probes, brackets, split")
    def _():
        assert matches("app/[id]/page.tsx", "app/[id]/*.tsx") and not matches("app/i/page.tsx", "app/[id]/*.tsx")
        with tempfile.TemporaryDirectory() as d:
            here = os.getcwd()
            os.chdir(d)
            try:
                git("init", "-q")
                os.mkdir("new")
                for name, body in (("größe.py", "x\n"), ("game.lua", "x\n"), ("odd.zzz", "x\n"),
                                   ("test_a.py", "@unittest.skip('x')\npytest.skip('y')\n")):
                    with open(name, "w", encoding="utf-8") as f:
                        f.write(body)
                git("add", ".")
                git("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm", "fix one")
                open("new/_probe_1.py", "w").close()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    prepass()
                o = out.getvalue()
                assert "1  größe.py" in o.split("## touched most")[1].split("##")[0], o
                assert "game.lua" in sources() and ".zzz 1" in o, o
                assert "test_a.py:1:" in o and "test_a.py:2:" in o and "new/_probe_1.py" in o, o
                for name in ("big1.py", "big2.py"):
                    with open(name, "w") as f:
                        f.write("x\n" * (SEGMENT_LIMIT + 1))
                git("add", "big1.py", "big2.py")
                rest = "`größe.py`, `game.lua`, `test_a.py`"
                # one file over the size cannot be split in the table, two can
                for body, code in ((f"| 1 | A | `big1.py` |\n| 2 | B | `big2.py` |\n| 3 | C | {rest} |\n", 0),
                                   (f"| 1 | A | `big1.py`, `big2.py` |\n| 2 | C | {rest} |\n", 1)):
                    with open("p.md", "w", encoding="utf-8") as f:
                        f.write(body)
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        assert coverage("p.md") == code, out.getvalue()
                    assert "SPLIT" in out.getvalue(), out.getvalue()
            finally:
                os.chdir(here)

    @check("R7 a finding nobody re-checked is not fixed by a list")
    def _():
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
            f.write("Prepass: ok\nBets: 1\n| ID | Status | Commit |\n|---|---|---|\n| S1-01 | reported | |\nFixed: abc1234: S1-01\n")
            f.flush()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                assert ledger(f.name, "final") == 1, out.getvalue()
            assert "FIXED LINE names S1-01" in out.getvalue(), out.getvalue()

    def report(body, mode=""):
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
            f.write("Prepass: ok\nBets: 1\n" + body)
            f.flush()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                return ledger(f.name, mode), out.getvalue()

    @contextlib.contextmanager
    def repo(files):
        """A git repo with these files as the working directory; `git add` is left to the caller."""
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            try:
                git("init", "-q")
                for name, body in files.items():
                    os.makedirs(os.path.dirname(name) or ".", exist_ok=True)
                    with open(name, "w", encoding="utf-8") as f:
                        f.write(body)
                yield
            finally:
                os.chdir(here)

    def cover(body):
        with open("p.md", "w", encoding="utf-8") as f:
            f.write("## Segments\n" + body)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            return coverage("p.md"), out.getvalue()

    @check("finding row under a table without Status")
    def _():
        head = "| ID | Title | Status | Commit |\n|---|---|---|---|\n| S1-01 | a | fixed | abc1234 |\n| **S1-02** | b | open | |\n"
        bets = "\n| Segment | Bet | Result |\n|---|---|---|\n| 1 | x | hit |\n"
        code, out = report(head + bets + "\n| S2-01 | lost data | reported | |\n", "final")
        assert code == 1 and "NOT IN TABLE (1): S2-01" in out, out
        code, out = report(head + "\n| Finding | Note |\n|---|---|\n| S1-01 | x |\n| `S1-02` | y |\n| S9-01 and more | z |\n| z | S9-02 |\n")
        assert code == 0, out
        code, out = report(head + "| S1-03 | a|b | open | |\n")
        assert "MALFORMED" in out and "NOT IN TABLE" not in out, out

    @check("severity per row, one count per word")
    def _():
        sev = "| ID | Severity | Status |\n|---|---|---|\n| S1-01 | high | open |\n| S1-02 | **High** | open |\n"
        none = "\n| ID | Title | Status |\n|---|---|---|\n| X-01 | b | open |\n"
        for body in (sev + none, none + "\n" + sev):
            code, out = report(body)
            assert code == 0 and "severity (3 without rejected): " in out and "high=2" in out and "?=1" in out, out
        code, out = report(sev + "\n| ID | Schwere | Status |\n|---|---|---|\n| S1-03 | hoch | offen |\n")
        assert code == 0 and "high=2  hoch=1" in out, out

    @check("a path means the place it names")
    def _():
        with repo({"api/auth.py": "x\n", "legacy/api/auth.py": "x\n", "conf/a.txt": "", "web/conf/b.py": "x\n", "one/lib/c.py": "x\n", "two/lib/c.py": "x\n"}):
            git("add", ".")
            rest = "| 2 | B | `web/*`, `one/*`, `two/*` |\n"
            for name in ("`api/auth.py`", "`./api/auth.py`", "`api/*`", "`api/`"):
                code, out = cover(f"| 1 | A | {name} |\n" + rest)
                assert code == 1 and "in no segment: 1 of" in out and "  legacy/api/auth.py" in out and "AMBIGUOUS" not in out, (name, out)
            assert "EMPTY" in cover("| 1 | A | `conf/*` |\n")[1]  # the folder is there, it just holds no source file
            for name in ("lib/c.py", "lib/"):
                for body in (f"| 1 | A | `{name}` |\n", f"| 1 | A | `api/*` |\nOut of scope: `{name}`\n"):
                    assert f"AMBIGUOUS `{name}`: 2 files" in cover(body)[1], (body, cover(body))
            assert "AMBIGUOUS" not in cover("| 1 | A | `conf/b.py` |\n")[1]

    @check("./ means the project root, a bare name does not")
    def _():
        with repo({"main.py": "x\n", "sub/main.py": "x\n"}):
            git("add", ".")
            code, out = cover("| 1 | A | `./main.py` |\n")
            assert code == 1 and "  sub/main.py" in out and "AMBIGUOUS" not in out, out
            code, out = cover("| 1 | A | `main.py` |\n")
            assert code == 0 and "AMBIGUOUS `main.py`: 2 files" in out, out
            os.remove("main.py")
            git("add", ".")
            assert "EMPTY" in cover("| 1 | A | `./main.py` |\n")[1]
        with repo({"main.py": "x\n", "api/x.py": "x\n", "legacy/api/y.py": "x\n"}):
            code, out = cover("| 1 | A | `./*.py` |\n")
            assert code == 1 and "in no segment: 2 of 3" in out, out
            assert "AMBIGUOUS `api`: 2 files" in cover("| 1 | A | `api` |\n")[1]
            assert "AMBIGUOUS" not in cover("| 1 | A | `legacy` |\n")[1]

    @check("environment files are never opened, searched or listed")
    def _():
        names = [".env", "app/.env.local", "prod.env", ".envrc", "b/.ENV", ".env-prod", ".env_local", "my.env.bak", ".envs/live/db", "[x]/.env"]
        with repo({"a.py": "# TODO it.skip(\n", "env.py": "x\n", "my.env.ts": "x\n", **{n: "#!TODO it.skip( hushhush\n" for n in names}}):
            for add in (False, True):  # new files, then tracked ones
                if add:
                    git("add", "-f", ".")
                assert sorted(project_files()) == ["a.py", "env.py", "my.env.ts"], project_files()
                assert len(grep("TODO")) == 1, grep("TODO")
                assert not any(is_source(n) for n in names)

    @check("diff: new, changed and deleted files, no environment file, real index untouched")
    def _():
        envs = [".env", "app/.env.local", "prod.env", "my.env.bak", ".envs/live/db", "[x]/.env"]
        with repo({"a.py": "old\n", "gone.py": "bye\n", "sub/x.py": "x\n", ".env.old": "hushhush\n", ".env.mine": "hushhush\n"}):
            git("add", ".")
            git("-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "-qm", "x", check=True)
            for name in ["a.py", "new.py", "my.env.ts", ".env.mine"] + envs:
                os.makedirs(os.path.dirname(name) or ".", exist_ok=True)
                with open(name, "w") as f:
                    f.write("hushhush new\n" if name in envs + [".env.mine"] else "fresh\n")
            os.remove("gone.py")
            git("rm", "-qf", ".env.old")  # neither in the index nor on disk, only in HEAD
            before = git("status", "--short")
            r = subprocess.run([sys.executable, script, "diff"], capture_output=True, text=True, cwd="sub")
            assert r.returncode == 0 and "hushhush" not in r.stdout, r
            assert set(re.findall(r"^diff --git a/(\S+)", r.stdout, re.M)) == {"a.py", "gone.py", "new.py", "my.env.ts"}, r.stdout
            assert git("status", "--short") == before, "the real index changed"

    @check("new files count before git add, deleted ones do not crash")
    def _():
        with repo({"a.py": "x\n", "gone.py": "x\n", ".gitignore": "ignored.py\n", "my_probe_tool.py": "x\n"}):
            git("add", ".")
            os.remove("gone.py")
            os.mkdir("build")
            for name in ("new.py", "ignored.py", "_probe_1.py", "build/x.py", "new.zzz"):
                with open(name, "w") as f:
                    f.write("# TODO\nit.skip(\n")
            assert {"a.py", "new.py", "my_probe_tool.py"} <= set(sources()) and not {"ignored.py", "_probe_1.py"} & set(sources()), sources()
            code, out = cover("| 1 | A | `a.py` |\n")
            assert code == 1 and "  new.py" in out and "build/x.py" in out and ".zzz 1" in out, out
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                prepass()
            out = buf.getvalue()
            assert "1  new.py" in out.split("## markers")[1].split("##")[0] and "new.py:2:it.skip(" in out, out
            assert "ignored.py" not in out and out.count("_probe_1.py") == 1, out

    @check("own chat in any folder wins over a foreign one here")
    def _():
        turn = lambda n: json.dumps({"message": {"role": "assistant", "usage": {"input_tokens": n}}}) + "\n"
        here, old, old_sid = os.getcwd(), os.environ.get("CLAUDE_CONFIG_DIR"), os.environ.get("CLAUDE_CODE_SESSION_ID")
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(os.path.realpath(d), "work", "game")
            os.makedirs(sub)
            other = os.path.join(d, "elsewhere")  # the session started there and changed the directory
            for folder, name, size in ((os.path.dirname(sub), "own", 777), (sub, "foreign", 5), (other, "moved", 888)):
                log = os.path.join(d, "projects", re.sub(r"[^A-Za-z0-9]", "-", folder))
                os.makedirs(log)
                with open(os.path.join(log, name + ".jsonl"), "w") as f:
                    f.write(turn(size))
            os.environ["CLAUDE_CONFIG_DIR"] = d
            os.chdir(sub)
            try:
                for sid, want in (("own", "context: 777 "), ("moved", "context: 888 "), ("unknown", "context: 5 "), ("", "context: 5 ")):
                    os.environ["CLAUDE_CODE_SESSION_ID"] = sid
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        context()
                    assert want in out.getvalue(), (sid, out.getvalue())
            finally:
                os.chdir(here)
                os.environ.pop("CLAUDE_CONFIG_DIR") if old is None else os.environ.__setitem__("CLAUDE_CONFIG_DIR", old)
                os.environ.pop("CLAUDE_CODE_SESSION_ID") if old_sid is None else os.environ.__setitem__("CLAUDE_CODE_SESSION_ID", old_sid)

    @check("test names with a capital Tests")
    def _():
        for name in ("AppTests/Login.swift", "Foo.Tests/Auth.cs", "App/LoginServiceTests.swift"):
            assert TEST.search(name), name
        for name in ("contest/a.py", "Contests/a.py", "latest.py", "Contest.swift", "src/contests.ts"):
            assert not TEST.search(name), name
        with repo({"App/LoginService.swift": "x\n" * 100, "App/Other.swift": "x\n" * 100, "AppTests/LoginServiceTests.swift": "x\n" * SMALL}):
            git("add", ".")
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                prepass()
            out = buf.getvalue()
            untested = out.split("## no test mentions")[1].split("##")[0]
            assert "(200 without tests)" in out and "App/Other.swift" in untested and "LoginService" not in untested, out

    @check("merge conflict: a file in three stages counts once")
    def _():
        with repo({"a.py": "x\n"}):
            blob = git("hash-object", "-w", "a.py").strip()
            stages = "".join(f"100644 {blob} {n}\ta.py\n" for n in (1, 2, 3))
            subprocess.run(["git", "update-index", "--index-info"], input=stages, text=True, check=True)
            assert all_files() == ["a.py"], all_files()

    @check("disabled tests in more spellings")
    def _():
        off = ["t.Skip(", "t.Skipf(", "t.SkipNow()", "self.skipTest(", "it.skip(", "it.skip.each([", "test.only.each`", "fdescribe(", "xtest(", "test.skipIf(", "test.fixme(",
               "pytestmark = pytest.mark.skip(", "pytestmark = [pytest.mark.skipif(", "@pytest.mark.xfail", "#[ignore]", '#[ignore = "slow"]']
        on = ["model.fit(", "t.Skipped(", "#[ignored]", "skipTests(", "it.each([", "pytest.mark.slow", "maxtest(", "list.Skip(10)", "result.Skip(n)"]
        with repo({"a.js": "\n".join(off + on) + "\n"}):
            git("add", ".")
            hit = {l.split(":", 2)[2] for l in grep(DISABLED)}
            assert hit == set(off), hit ^ set(off)

    @check("Fixed line as a list item, hash in backticks, bold ID")
    def _():
        head = "| ID | Title | Status | Commit |\n|---|---|---|---|\n| **S1-01** | a | confirmed | |\n| `S1-02` | b | confirmed | |\n"
        for line in ("Fixed: abc1234: S1-01, S1-02", "- Fixed: `abc1234`: S1-01, S1-02", "* **Fixed:** abc1234: S1-01, S1-02", "**Behoben**: `abc1234`: S1-01, S1-02"):
            code, out = report(head + "\n" + line + "\n", "final")
            assert code == 0 and "=2" in out, (line, out)
        assert "DUPLICATE ID: S1-01" in report(head + "| S1-01 | c | open | |\n")[1]
        code, out = report(head.replace("S1-02", "S1-01B") + "\nFixed: abc1234: S1-01B\n", "final")  # the sibling, not S1-01
        assert "UNRESOLVED: S1-01 " in out and "UNRESOLVED: S1-01B" not in out, out

    @check("context limit chosen in the ledger")
    def _():
        table = "| ID | Title | Status |\n|---|---|---|\n| S1-01 | Context limit: 500000 | open |\n"
        for line, limit, wrong in (("", 150000, 0), ("Context limit: 200000", 200000, 0), ("**Kontext-Grenze:** 300.000 Tokens", 300000, 0),
                                   ("State: wave 1 · Context limit: 500,000 · Baseline: 12", 500000, 0), ("Context limit: 9000000", 150000, 1), ("Context limit: 200k", 150000, 1)):
            code, out = report(line + "\n\n" + table, "final")
            assert code == wrong and out.count("UNKNOWN CONTEXT LIMIT") == wrong, (line, out)
            assert out.splitlines()[-1 if wrong else -2] == f"context limit: {limit}", (line, out)

    @check("required lines need content")
    def _():
        for lines, missing in (("**Prepass:**\nBets:  \n", 2), ("- Prepass:\n- Bets:\n", 2), ("Prepass: ok\nBets:   Not read: a.py\n", 1),
                               ("Prepass:\n- hot: a.py\nBets:\n\n1. S1: races\n", 0), ("**Vorlauf:** ok\n* **Wetten:**\n  - S1: Wettlauf\n", 0)):
            with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
                f.write(lines + "\n| ID | Status |\n|---|---|\n| S1-01 | open |\n")
                f.flush()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    assert ledger(f.name) == (1 if missing else 0), (lines, out.getvalue())
            assert out.getvalue().count("MISSING LINE") == missing and "RUN CLOSED" not in out.getvalue(), (lines, out.getvalue())

    @check("learn counts over projects and names none of them")
    def _():
        head = "| ID | Title | Class | Severity | Proof | Status |\n|---|---|---|---|---|---|\n"
        german = "| ID | Titel | Klasse | Schwere | Beleg | Status |\n|---|---|---|---|---|---|\n"
        with tempfile.TemporaryDirectory() as d:
            for name, body in {
                "secretshop/run.md": head + "| S1-01 | hushhush | race/lock | high | proven | fixed |\n| **C1-01** | x | text | low | proven | open |\n| W-01 | x | odd | high | tests/test_hushhush.py | wontfix |\n",
                "secretshop/run-2026-01-02.md": head + "| B-01 | x | race | low | derived | rejected (wrong) |\n| B-02 | x | race | low | derived | rejected (duplicate of B-01) |\n",
                "other/lauf.md": german + "| D1-01 | x | Race | hoch | belegt | behoben |\n| S1-02 | x | y | hoch | belegt | gemeldet |\n",
                "empty/run.md": "no table yet\n",
                "other/profil.md": head + "| S9-01 | x | race | high | proven | fixed |\n",
            }.items():
                os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write(body)
            os.mkdir(os.path.join(d, "other", "run-secretshop.md"))
            with open(os.path.join(d, "secretshop", "run-2.md"), "wb") as f:
                f.write(b"\xff\xfe")
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                assert learn(d) == 0
        out = buf.getvalue()
        for line in ("runs: 3 in 2 projects; 2 ledgers not readable", "segment readers: 1 (1) / 0 / 0 / 1", "click-through: 1 (1) / 0 / 0 / 1", "blind reader: 0 (0) / 1 / 1 / 0", "  race: 2, 2", "tools: 0 (0) / 0 / 0 / 1", "  ?: 0 (0) / 0 / 0 / 1"):
            assert line in out, (line, out)
        assert "secretshop" not in out and "hushhush" not in out and "text:" not in out and "odd:" not in out and "  y:" not in out, out

    failed = []
    for name, fn in checks.items():
        try:
            fn()
        except Exception as e:  # noqa: BLE001 - report every failing check, not just the first
            failed.append(f"{name}: {type(e).__name__} {e}"[:300])
    assert not failed, "\n".join(failed)
    print("selftest ok")


COMMANDS = {
    "prepass": prepass, "vorlauf": prepass,
    "files": files_by_dir, "dateien": files_by_dir,
    "coverage": coverage, "abdeckung": coverage,
    "ledger": ledger, "laufbuch": ledger,
    "diff": diff,
    "learn": learn, "lernen": learn,
    "context": context, "kontext": context,
    "selftest": selftest,
}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    cmd, args = sys.argv[1], sys.argv[2:]
    try:
        if cmd not in COMMANDS:
            raise ValueError(f"unknown command {cmd!r}; run ka.py without arguments for usage")
        fn = COMMANDS[cmd]
        try:
            inspect.signature(fn).bind(*args)
        except TypeError:
            name = next(k for k in COMMANDS if COMMANDS[k] is fn)  # English name, the one __doc__ lists
            usage = [re.split(r"\s{2,}", l.strip())[0] for l in __doc__.splitlines() if l.strip().startswith("ka.py " + name)]
            raise ValueError("wrong arguments; usage: " + usage[0]) from None
        code = fn(*args)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:  # one line, no traceback (UnicodeDecodeError is a ValueError)
        print(f"ka.py {cmd}: {getattr(e, 'stderr', None) or e}".strip().splitlines()[0], file=sys.stderr)
        sys.exit(2)
    sys.exit(code or 0)
