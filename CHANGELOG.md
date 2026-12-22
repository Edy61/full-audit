# Changelog

## 1.0.1 – 2026-12-22

- Directory edition: the same skills without the hooks module that compacts the chat.

## 1.0.0 – 2026-12-22

First public version.

- German skill (`komplettanalyse`) and English skill (`full-audit`).
- Levels `medium` (at most 3 helpers), `large` (25), `ultra` (60); the user picks, the helper number is a hard limit. Switch `compact`.
- Adversarial cluster: cartographer, attacker, wrecker, auditor, sceptic.
- Run ledger with one row per finding; `ka.py ledger` blocks on unresolved rows.
- Refuter at `large` and `ultra`; bets before every wave.
- Hard context limit of 150,000 tokens; `ka.py context` measures chat and helpers.
- `scripts/ka.py`: `prepass`, `files`, `coverage`, `ledger`, `context`, `selftest`.
