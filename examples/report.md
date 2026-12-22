# Sample report (invented, shortened)

Invented project "Ticket shop" (Next.js + FastAPI), level `ultra`. This is what a run produces.

---

Audited: 8 segments, 187 files, all layers, level `ultra` with cluster. Assumed load: 4 server processes, Postgres live, SQLite in tests.

**Numbers:** 61 reported · 34 confirmed · 27 rejected · 22 fixed · 12 for decision. Tests 412 → 431, 2 red before, 0 now.

**Grades (before → after)**

| Segment | Grade | Reason |
|---|---|---|
| 2 Orders | **F → C** | Any signed-in user could read other people's orders. Fixed. The last seat can still be sold twice (item 1). |
| 4 Payment | **D → C** | Webhook without replay protection, fixed. Refunds still have no test. |
| 6 Admin | **C → C** | Export loads every row into memory. Decision open. |
| others | **B** | Medium and small things only. |
| **Project** | **F → C** | Not fit for production before the run. Acceptable now; payment still needs work. |

## Fixed

**Segment 2 – Orders** (commit `3f9c2aa`)
- `S2-01` Other people's orders readable: `GET /api/orders/{id}` checked only the login, not the owner. Test `test_audit02.py::test_foreign_order_403` red → green. Siblings: same hole in `/invoices/{id}` and `/tickets/{id}/pdf`, fixed too.
- `S2-04` Quantity 0 created an order for €0.00 with a valid ticket.

**Segment 4 – Payment** (commit `81d04be`)
- `S4-02` The same webhook twice → two tickets for one payment. Now a unique key on the event number.

## Your decision

### Must

**1. Two buyers get the last seat** — `orders.py:142` · high · derived
- **What it is:** The check "seats left?" and the decrement are two separate steps.
- **Problem:** Two processes both read "1 left" and both sell. Not reproducible locally with SQLite, derived from the code (lines 142–151).
- **Fix:** One `UPDATE … WHERE free > 0` instead of read and write. About 6 lines. Not fixed because it changes sold-out behaviour.
- **If we leave it:** Overbooked seats and manual refunds for popular dates.
- **Recommendation:** Do it, before the next big sale.

### Should

**2. Refund without a test** — `billing.py:210` · medium …

### Could

Small, not cross-checked, not fixed: "Order now" versus "Buy now"; receipt date in US format; …

**Patterns:** The ownership check was missing in 3 places, each time on routes with an ID in the path. Measure: one shared `get_owned(model, id, user)` and one test that calls every ID route as a foreign user.

`Verdict:` Not fit for production before the run. Acceptable now; fix item 1 before the next big sale.

`Leaner: −310 lines, −2 packages possible.`

**Suspicion, not proven:** Session stays valid after a password change (`auth.py:88`).

**Not checked:** Docker build, real payments, mail delivery.
