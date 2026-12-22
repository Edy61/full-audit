# Hunting techniques and bug classes

Reading alone finds little. Bugs are found by **stating a claim and trying to break it**. Every reader and hunter gets this file.

## 1. First the segment map (before any hunting)

Write it down briefly, with `file:line`. The map goes into the answer.

- **Entry points:** every route, command, background job, webhook, event handler, form, public function. Per entry: who may call it, what comes in, what is validated, what is written, which side effect (mail, payment, file, external service).
- **Data:** tables, files, cache, in-memory state. Who writes, who reads, who deletes.
- **States:** every field like `status`, `state`, `phase`, every pair of flags. All values, all transitions, who triggers them.
- **Invariants:** 3–8 sentences that must always hold ("an order has at most one winner", "sum of items = total", "only the owner sees X").
- **Trust boundaries:** where data enters from outside (user, external API, file, URL, header, webhook) and where it leaves (HTML, SQL, shell, file path, mail, log).
- **Neighbours:** what the segment expects from others and what others expect from it.

## 2. The techniques

Each technique is one targeted question to the code. Apply every one that fits the segment.

1. **Break an invariant.** For each invariant on the map: is there an entry point or call order after which it no longer holds? Also: the same call twice, abort in the middle, two users at once.
2. **State table.** States × actions as a table. Each cell: allowed, forbidden, or **not checked**. Unchecked cells are candidates (delete after close, pay after cancel, confirm twice).
3. **Permission matrix.** Role (guest, user, other user, admin) × entry point × ownership. For every entry with an ID in path or body: is it checked that the object belongs to **this** user? Also lists, exports, files, child objects.
4. **Boundary values.** Per input: empty, whitespace only, 0, negative, huge, comma instead of dot, Unicode, very long, wrong type, missing, duplicated. Per list: empty, one element, exactly at the page or size limit. `<` versus `<=`?
5. **Walk the failure path.** Per outbound call (database, HTTP, file, mail, payment): what happens on error, timeout, half an answer? Is something half-written afterwards? Is the error swallowed (`except: pass`, empty `catch`, ignored return value, missing `await`)? Does the user find out?
6. **Check pairs.** Create/delete, open/close, lock/unlock, write/read, encode/decode, subscribe/unsubscribe. Every field written is also read, and vice versa. Does delete clean up every dependant?
7. **Duplicated rule.** The same limit, formula or check in two places (UI and server, two services, code and copy). Put them side by side. Every difference is a finding.
8. **Caller versus function.** For each non-trivial function: what does it really return (including `None`/`null`, empty list, exception)? Does every caller cope? Same units (cents/euros, seconds/milliseconds, UTC/local)?
9. **Think the race through.** Every "read, then write": what if a second process does the same in between? Counters, quotas, "once only" actions, jobs running in several processes. Often not reproducible locally: derive it from the code and write out both interleavings line by line.
10. **Variant search.** For every confirmed finding, immediately: search the whole project for the same pattern (grep for the call, the helper, the wording). A bug almost always has siblings.
11. **Read the history.** Files that change often and code next to earlier fixes (`git log -p` on the file) first and twice as carefully. No history where you read (a copy): take the hot spots from the brief. Markers `TODO`, `FIXME`, `HACK`, `XXX`, commented-out code, disabled tests (`skip`, `xfail`, `.only`).
12. **Flip the test.** For each risky line: would any test go red if the condition were inverted or the line deleted? If not: missing test. Tests that assert nothing (no `assert`, mock against mock) do not count.
13. **Write a probe.** For every suspicion that can be shown locally: a throwaway test that demonstrates the bug. If it fails as predicted, the finding is **proven**. Delete it afterwards and put the test text in the answer.

## 3. Bug classes (catalogue)

Order = rank: correct, safe, holds under load, tested, fast, lean.

**Logic and data**
- Wrong result, inverted condition, wrong operator, off-by-one, wrong sort order, wrong default.
- Null/empty not handled, first/last element of an empty list, division by 0.
- Numbers: money as float, rounding differs between two places, rounding before instead of after the sum, overflow, percent versus factor, gross versus net.
- Time: time zone, daylight saving, end of month, "today" on the server versus for the user, naive versus aware timestamps, deadline "up to and including".
- Text: encoding, case-sensitive comparison, accents, leading/trailing whitespace, the same address in two spellings.

**Security**
- Missing authentication or ownership check (IDOR), role checked only in the UI, mass assignment (client sets `role`, `price`, `user_id`).
- Injection: SQL, shell, path (`../`), template, HTML/XSS, header, open redirect, SSRF on user-supplied URLs.
- Secret in code or log, token without expiry, weak randomness for tokens, non-constant-time comparison, password rules only in the client.
- File upload: type checked by name only, no size limit, stored under a user-chosen name, executables in a public folder.
- Missing rate limit on login, sign-up, mail sending, expensive queries. Account enumeration (the answer reveals whether an address exists).
- Webhooks without signature check or replay protection. CSRF, CORS too wide, cookie without `HttpOnly`/`Secure`/`SameSite`.

**Data loss and consistency**
- Several writes without a transaction, side effect (mail, payment) before the save, no way back after partial success.
- Delete without cleaning up dependants, orphaned files, hard delete where retention is required.
- Migration: new column without default, model and schema disagree, migration irreversible or locks a large table.

**Load and concurrency**
- Check-then-write, missing unique keys, job runs in every process, non-idempotent repeat (webhook, retry, double click).
- Query per row (N+1), list without limit or paging, loading everything into memory, missing index on a filter or sort column.
- State in the process (cache, counter, lock) that must be shared across processes. Tables, logs, queues that only grow.
- Missing timeout on outbound calls, blocking call in async code, connections or files not closed.

**Layers and interfaces**
- Field name, type, required/optional, unit, enum value differs between UI, API, database.
- Error code or message the client does not handle. API changes, old client breaks.
- Configuration: variable read in code but never set or documented; unsafe default (debug on, secret with a default value).

**User interface**
- Missing state: loading, empty, error, no permission, expired. Double click submits twice. Form loses input after an error.
- Stale display after a change, back button/reload breaks the flow, dead link, overflow with long text and narrow width.
- Accessibility: field without label, mouse-only, lost focus, contrast, error shown by colour alone.

**Tests**
- Risky logic without a test, test without an assertion, test depends on order, clock or network, disabled tests, mock hides the real bug.

**Speed** – real bottlenecks only, with a measurement or a clear calculation (number of queries, size of data).

**Lean**
- Dead code, unused options/flags/dependencies, two helpers for one job, home-made instead of standard library, near-copies, function with several unrelated jobs.

**Copy**
- Typos, grammar, mixed form of address, number/date/currency format, leftovers in another language, inconsistent terms, jargon without explanation, text promises what the code does not do.

## 4. Gaps: what is missing?

Bugs are in the code. Gaps are **not** there, so they get their own round. Ask per entry point on the map:

- Is a check missing (input, permission, ownership, state, size, rate limit)?
- Is a way back missing (cancel, unsubscribe, delete, revoke, fix an error)?
- Is feedback missing (confirmation, error text, mail, notification to the other party)?
- Is a UI state missing (loading, empty, error)?
- Is cleanup missing (expired tokens, orphaned files, old rows)?
- Is a trace missing (log or audit entry for money, permissions, deletion)?
- Is a test missing for the riskiest path?
- Is the case "twice", "at the same time", "aborted midway" missing?

A gap is a finding only if a concrete case shows what goes wrong because of it. Otherwise it is a wish.

## 5. Not a finding

- No concrete case ("this input → this wrong result").
- It is on the "already known" list.
- A `shortcut:` comment with a stated limit that the assumed load does not exceed.
- Taste, style, "one could", "best practice" without harm.
- "Unused" without searching the whole tree (tests, fixtures, config, templates, dynamic calls, strings).
- A framework or higher layer demonstrably already catches the case (name the line).
- Behaviour that occurs only in test or development mode, unless it can become active in production.

## 6. Classification

**Severity:** `critical` (security, money, data loss) · `high` (wrong result or crash on the main path, breaks under the assumed load) · `medium` (wrong result a normal user meets with usual input off the main path, any other crash, data changed unnoticed, missing test for risky logic, layers disagree) · `low` (copy, display, leanness, a rare deviation without damage, hardening with no demonstrated damage). A crash with a concrete case is never `low`. For a wrong result ask: who enters this, and what do they lose? Only unusual input and nothing lost: `low`. When in doubt, the lower level: `high` only if a normal user triggers the case on the main path.

**Proof:** `proven` (probe fails or bug seen in the running app) · `derived` (unbroken chain of lines, not reproducible locally, e.g. a race) · `suspicion` (the rest; not reported as a finding, only listed at the end).

**Kind:** `CLEAR BUG` (gets fixed) or `DECISION` (product, legal, redesign: report only).
