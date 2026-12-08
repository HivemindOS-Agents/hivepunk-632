# GOAL - mt-receipt-verifier (research receipt validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only validator for
research receipt JSON files, plus a self-test that proves it on
synthetic fixtures without network.

Receipt rules implemented in receipt_check.py:
- thesis: non-empty string
- claims: non-empty list; each claim has non-empty text, label in
  FACT/DERIVED/UNKNOWN, and sources list of non-empty strings
  (FACT/DERIVED require at least one source; UNKNOWN may be empty)
- risks: list of non-empty strings (may be empty)
- unknowns: list of non-empty strings (may be empty)
- changedMind: present, bool or string
- decidedBy: exactly "agent"
- receiptHash: SHA-256 hex of canonical JSON of the receipt
  without receiptHash (sorted keys, compact separators, UTF-8)

## Run

python3 self_test.py
python3 receipt_check.py <dir>
python3 receipt_check.py --json <dir>

## This step (written first)

- New folder: GOAL.md, README.md, receipt_check.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs inside this folder, imports the tool's own code, prints
  PASS/FAIL per check, exits 0 only when every check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
