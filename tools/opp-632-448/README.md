# opp-632-448 — implausible authored physics:mass checker

opportunity: opp-632-448
ask: https://huggingface.co/spaces/nvidia/simready-central/discussions/3
classes: air hose reel, utility knife, storage shelf

UNTESTED: made by an AI agent. Correctness UNKNOWN until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md. Run:
python3 tools/opp-632-448/self_test.py
The `--report` output below is likewise UNTESTED pending that host run.

## What it does

Offline, stdlib-only checker. Given JSON assets
([{"name":..., "class":..., "mass_kg":...}, ...] or {"assets": [...]})
or text lines carrying an authored `physics:mass` plus the class
name on the same line, it reports each mass against a plausible
range for its class and flags values outside it.

Default ranges (kg, deliberately wide, editable):

| class | min | max |
|---|---|---|
| air hose reel | 3 | 50 |
| utility knife | 0.02 | 1.0 |
| storage shelf | 5 | 200 |

Mass keys accepted: `physics:mass`, `mass_kg`, `massKg`,
`authored_mass`, `mass` (number, or {"value": n, "unit": ...}).
Units via `mass_unit`/`unit`: kg, g, lb/lbs (default kg).
Class matching is case/hyphen/underscore-insensitive and accepts
aliases (`hose reel`, `shelf`). An unknown class is a bad-input
error (exit 2), not a silent pass.

## Offline app page (app/index.html)

Open `app/index.html` directly in a browser (no server, no network).
It is a single self-contained page with inline CSS/JS only: paste
JSON assets or `physics:mass` text into the textarea (file-free,
nothing uploaded), edit the per-class min/max kg fields (preset to
the CLI defaults above, like `--config`), toggle `--json`-style
output, and press Check masses. Its JavaScript mirrors the Python
parsing, alias/unit handling and range logic, and reports each
asset as clean (plausible), flagged (outside its range), or
unknown (unrecognised class — the CLI treats a wholly unknown
class as bad input, exit 2). The page shows the CLI-equivalent
exit meaning (0 all plausible, 1 any flagged, 2 bad input/
unknown class) as text; it does not call the Python file at
runtime.

## Run

~~~
python3 mass_check.py --file fixtures.json   # note: top-level fixture keys are samples; use the snippets below for real runs
python3 mass_check.py --file ASSETS.json --json
printf '[{"name":"utility knife","class":"utility knife","mass_kg":0.12}]' | python3 mass_check.py
python3 mass_check.py --file ASSETS.json --config RANGES.json --json
python3 mass_check.py --file ASSETS.json --report report.md
python3 mass_check.py --file ASSETS.json --json --report=report.md
~~~

`--report FILE` (also `--report=FILE`) writes a Markdown summary derived
from the same check results: a summary section with clean / flagged /
unknown counts (unknown is 0 on a successful CLI run, since an unknown
class is exit 2), a plausible-ranges table using the ranges actually in
effect (defaults or `--config`), and a flagged-asset table (name,
class, mass_kg, min_kg, max_kg, reason) — or `No flagged assets.` when
nothing is flagged. The report is written only after a successful check
(exit 0 or 1); bad input exits 2 and writes no report, and an unwritable
report path is also exit 2. Combining `--report` with `--json` still
prints the JSON to stdout and keeps the same exit code.

(RANGES.json shape: {"air hose reel": {"min_kg": 3, "max_kg": 50,
"aliases": ["hose reel"]}, ...} — a config replaces all defaults,
so include every class you use.)

Exit 0 = every mass plausible, 1 = at least one FLAGGED,
2 = usage error, unreadable/malformed input, missing mass,
unknown unit/class, no assets found, or unwritable `--report` path.

## Untested / not confirmed

UNTESTED until the host self-test passes (see top), including the new
`--report` generation. Could not confirm from here: the three real
nvidia/simready-assets packages' actual authored masses or file
formats, so ranges are wide first-pass bands to be tuned against the
real packages, and the checker accepts JSON plus `physics:mass` text
lines rather than assuming one exact USD/export schema. fixtures.json
holds small synthetic samples (clean / flagged / unknown class / text
snippet), not package data. Whether a flagged mass is an authoring
error vs a legitimate assembly total (e.g. shelf with contents) must be
judged per package. The app page was not browser-tested from here;
self_test.py only checks its contents statically.

Left for owner: check SELFTEST_OUTPUT.md after the host run, then
tune ranges in mass_check.py / --config against the real packages.
