# The cluster: several adversaries per segment, one head

A single reader is polite to the code. A cluster is not. Instead of one agent per segment, several agents with **opposing briefs** work on the same code, and the main chat (the head) thinks in a fixed loop before and after every wave.

Applies to every segment at level `ultra`, and at `large` only to the hottest segment (money, permissions, data). With `compact` there is no cluster.

## Stance (applies to everyone, always)

- **The code is guilty until cleared.** Not "looks fine" but "I tried X, Y, Z and it held".
- **No sugar-coating.** No praise, no "overall solid", no "might possibly". A bug is called a bug. Bad code is called bad, with the reason.
- **Hard, but proven.** Search aggressively, report strictly. Harshness without proof is noise and gets rejected like any other unproven finding.
- **No segment is clean.** An agent reporting zero findings must list which attacks it tried and what stopped each one (`file:line` of the defence). Without that list the segment counts as not audited.
- **The uncomfortable question first:** what is the worst thing that can happen here, and who stops me?

## The roles

All read-only, all get the segment map. Briefs in `briefs.md` (no. 6).

| Role | Brief | Thinks like |
|---|---|---|
| **Cartographer** | Writes the segment map (entry points, data, states, invariants, trust boundaries). Runs first, alone. Does not look for bugs. | A newcomer recording everything. |
| **Attacker** | Wants to steal, forge, see other people's data, use things for free, lock others out. Permission matrix, input to sink, mass assignment, rate limits, tokens, uploads. | A malicious user with time. |
| **Wrecker** | Wants to corrupt data without malice: double click, abort midway, two tabs, two processes, external service failing, full disk, boundary values, time zones. State table, failure paths, races, pairs. | Murphy. |
| **Auditor** | Recalculates everything: money, counters, sums, rounding, deadlines. Puts every duplicated rule side by side. Checks whether tests really test anything (flip the test). | An examiner who distrusts the result. |
| **Sceptic** | Gets the others' findings **without their proof** and tries to refute each one. Runs last. | Counsel for the code. |

Order per segment: cartographer → attacker, wrecker, auditor in parallel → head collects → sceptic. Segments without money or numbers need no auditor; pure copy segments need no cluster.

## The head: the thinking loop

The main chat is not a postman. Before and after each wave, in writing in the run ledger:

**Before the wave – hypotheses**
1. Read the map and the hot spots. Then write **5 bets**: "If this segment is broken, then most likely like this: …". Concrete, with a location.
2. For each bet the **prediction:** what would be visible in the code if it is true? What if not?
3. Put each bet into a role's brief. The role must explicitly confirm or refute it.

**After the wave – verdict**
4. Each bet: confirmed, refuted (by which line), or **not checked**. Not checked means follow up, not tick off.
5. Look for **contradictions** between roles (attacker: "no ownership check", sceptic: "check on line 40"). Read it yourself, decide, note the proof.
6. Take **surprises** seriously: a finding no bet predicted shows a wrong picture of the code. What does it say about the other segments? New bets for the next wave.
7. **The gap question:** what did nobody check? Which role skipped which technique? Which entry point on the map appears in no report? Those leftovers go into a follow-up brief.
8. **Patterns:** the same bug a second time → variant search across the whole project now, not at the end.

**Before the report – rebuttal**
9. Attack your own report: which finding would not survive in front of the code's author? Drop it or add proof. Which verdict is worded more softly than the proof supports? Sharpen it.

## Verdict without make-up

The report grades each segment and the whole project. The grade follows the findings, not the mood:

| Grade | Meaning |
|---|---|
| **A** | Attacks tried, nothing of weight found. Risky logic is tested. |
| **B** | Only `medium`/`low`. No harm on the main path. |
| **C** | At least one `high`, or risky logic without a test. |
| **D** | At least one `critical`, or several `high` with the same pattern. |
| **F** | Something critical any user can trigger (other people's data, money, data loss). Do not leave it live. |

Grade the state **before** the fixes and next to it the state **after**. One line of reasoning, no softening.
