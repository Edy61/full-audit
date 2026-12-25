#!/bin/bash
# Everything that must hold before a push; CI runs the same file. Run in the repo root: scripts/check.sh
# CLAUDE=/path/to/claude if it is not on the PATH.
set -euo pipefail

fail() { echo "check: $1" >&2; exit 1; }

# every Python on this machine, not only the newest: README promises 3.9
for py in python3 python3.9 /usr/bin/python3; do
  command -v "$py" > /dev/null || continue
  "$py" -c 'import sys; print("python", sys.version.split()[0])'
  # a git hook sets GIT_DIR; the self-test must stay in its own temp repos, so give it one that does not exist
  GIT_DIR=/nonexistent "$py" scripts/ka.py selftest
done

# English and German twins are edited line by line
while read -r en de; do
  [ "$(wc -l < "$en")" -eq "$(wc -l < "$de")" ] || fail "$en and $de differ in length"
done <<'TWINS'
SKILL.md de/SKILL.md
reference/briefs.md de/referenz/auftraege.md
reference/cluster.md de/referenz/cluster.md
reference/hunting.md de/referenz/jagdtechniken.md
reference/profile-template.md de/referenz/profil-vorlage.md
reference/special-cases.md de/referenz/sonderfaelle.md
TWINS

version=$(python3 -c 'import json; print(json.load(open(".claude-plugin/plugin.json"))["version"])')
[[ "$(grep -m1 '^## ' CHANGELOG.md)" == "## $version "* ]] || fail "plugin.json says $version, the top of CHANGELOG.md does not"

# the same rule as in ka.py, so there is only one; -B: no __pycache__ in the repo
python3 -B -c 'import sys; sys.path.insert(0, "scripts"); import ka; sys.exit(any(map(ka.env_part, ka.git("ls-files", "-z", check=True).split("\0"))))' || fail "an environment file is tracked"

claude=${CLAUDE:-claude}
command -v "$claude" > /dev/null || fail "claude not found, so the plugin is not checked; set CLAUDE=/path/to/claude"
if [ -f hooks/compact.ts ]; then "$claude" plugin test .; fi
report=$("$claude" plugin validate . 2>&1) || { echo "$report"; fail "plugin validate"; }
if grep -E 'error TS[0-9]+' <<< "$report"; then fail "type errors in the hooks module"; fi
echo "check ok"
