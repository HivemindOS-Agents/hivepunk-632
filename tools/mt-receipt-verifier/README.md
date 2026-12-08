Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-receipt-verifier (research receipt validator)

opportunity: none

Small offline, standard-library-only code tool. It makes no network
calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 receipt_check.py <dir>
python3 receipt_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures
  in temp dirs inside this folder, imports receipt_check, runs its
  checks, prints PASS/FAIL per check, exits 0 only on full pass.
- receipt_check.py <dir>: recursively scans .json files (sorted,
  skipping __pycache__), validates each receipt, prints one line per
  file plus a totals line. Exit 0 all valid, 1 any invalid or
  missing directory, 2 no argument.
- --json prints a stable sorted JSON object {files, totals}.
  Per file: file, ok, problems (sorted), hash_ok.

## Receipt shape (DERIVED from GOAL.md)

~~~
{
  "thesis": "X is worth doing.",
  "claims": [{"text": "X did Y.", "label": "FACT", "sources": ["record-1"]}],
  "risks": ["Y may fail."],
  "unknowns": ["Whether Z holds."],
  "changedMind": false,
  "decidedBy": "agent",
  "receiptHash": "<sha256 hex>"
}
~~~

- thesis: non-empty string. FACT, claim text/labels are as written.
- claims: non-empty list; each claim needs non-empty text, label in
  FACT/DERIVED/UNKNOWN, sources list of non-empty strings. FACT and
  DERIVED claims require at least one source; UNKNOWN may have none.
- risks / unknowns: lists of non-empty strings, may be empty.
- changedMind: present, bool or string.
- decidedBy: exactly "agent".
- receiptHash: SHA-256 hex of the canonical JSON of the receipt
  without receiptHash: json.dumps(obj, sort_keys=True,
  separators=(",", ":"), ensure_ascii=False) encoded UTF-8,
  hashed with hashlib.sha256. DERIVED: compute it in code with
  receipt_check.compute_hash(receipt_without_hash) rather than by
  hand. A receipt whose hash does not match is invalid.

## Worked example (DERIVED)

A receipt as above, with receiptHash set to compute_hash of the
rest, reports DERIVED ok true. Changing any field without
recomputing the hash reports DERIVED hash mismatch. A FACT claim
with sources [] reports DERIVED missing sources. Whether a
cited source actually supports a claim is UNKNOWN and is not
claimed by this tool.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs,
and behaviour against real receipts are untested until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md (written only by that host
run). Receipts using extra fields are accepted if all rules above
pass; whether extra fields should be forbidden is UNKNOWN outside
the documented rules and is not claimed.
