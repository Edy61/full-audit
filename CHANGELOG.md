# Changelog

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
