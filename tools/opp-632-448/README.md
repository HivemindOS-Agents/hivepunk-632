# opp-632-448 — implausible authored physics:mass checker
opportunity: opp-632-448
ask: https://huggingface.co/spaces/nvidia/simready-central/discussions/3
classes: air hose reel, utility knife, storage shelf

UNTESTED: made by an AI agent. Correctness UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md. Run: python3 tools/opp-632-448/self_test.py
The `--dir` scanning and `--report` output below are UNTESTED pending that host run.

## What it does
Offline, stdlib-only checker. Given JSON assets ([{"name":...,"class":...,"mass_kg":...}] or {"assets":[...]}) or text lines carrying `physics:mass` plus the class name on the same line, it reports each mass against a plausible range and flags values outside it.

Default ranges (kg, wide, editable): air hose reel 3-50, utility knife 0.02-1.0, storage shelf 5-200.
Mass keys: `physics:mass`, `mass_kg`, `massKg`, `authored_mass`, `mass` (number or {"value":n,"unit":...}). Units via `mass_unit`/`unit`: kg, g, lb/lbs (default kg). Class matching is case/hyphen/underscore-insensitive, aliases `hose reel`, `shelf`. Single-file/stdin unknown class is bad input (exit 2).

## Recursive directory scan: --dir DIR
~~~
python3 mass_check.py --dir path/to/assets
python3 mass_check.py --dir path/to/assets --json
python3 mass_check.py --dir path/to/assets --config RANGES.json --report report.md
~~~
`--dir DIR` walks DIR recursively (sorted) over `.json`, `.usda`, `.usdb`, `.txt` files (case-insensitive suffix; other suffixes ignored) and runs the same JSON/text physics:mass checks per file. The filename (without extension) is asset context: a text/USDA line or JSON asset without a recognisable class can resolve its class from the filename stem (e.g. `utility-knife.usda` carrying `physics:mass = 5`). Each row carries `source` = path relative to DIR, shown in human output. Files that cannot be read/parsed, have no mass, or have an unknown class become one `unknown` row each and scanning continues, so one bad file does not hide the rest.
Aggregate output adds `counts` {clean, flagged, unknown}, `files` [{path, clean, flagged, unknown}], `dir`, plus the combined `assets`/`flagged` lists. `--report` adds directory/file counts, a Files scanned table, and lists unknown rows. `--dir` and `--file` together are usage error exit 2; stdin is ignored in --dir mode.

## Offline app page (app/index.html)
Open `app/index.html` directly in a browser (no server/network): paste JSON or physics:mass text, edit per-class min/max (preset to CLI defaults), toggle JSON-style output. JS mirrors CLI parsing/range logic; clean/flagged/unknown shown as text with CLI exit meanings 0/1/2. It does not call the Python file and has no --dir equivalent.

## Run (single file / stdin)
~~~
python3 mass_check.py --file ASSETS.json --json
printf '[{"name":"utility knife","class":"utility knife","mass_kg":0.12}]' | python3 mass_check.py
python3 mass_check.py --file ASSETS.json --config RANGES.json --json
python3 mass_check.py --file ASSETS.json --report report.md
~~~
`--report FILE` (also `--report=FILE`) writes a Markdown summary from the same results: clean/flagged/unknown counts, ranges actually in effect, flagged table (or `No flagged assets.`). Written only after a successful check (exit 0/1); bad input exits 2 with no report; unwritable report path exits 2. With `--dir`, a report is also written when the scan exits 1 (flagged); a scan with no usable assets exits 2 before writing.
(RANGES.json: {"air hose reel":{"min_kg":3,"max_kg":50,"aliases":["hose reel"]},...} — replaces all defaults.)

Exit 0 = every mass plausible (and, for --dir, no unknown files), 1 = at least one FLAGGED, 2 = usage error, missing/unreadable --dir or input, empty dir / no matching files / no usable assets, malformed input, missing mass, unknown unit/class (single-file), or unwritable --report.

## Untested / not confirmed
UNTESTED until host self-test passes, including --dir and --report. Could not confirm from here: the three real nvidia/simready-assets packages' actual masses/file formats, so ranges are wide first-pass bands; `.usdb` is read as replacement-decoded text so only embedded physics:mass strings are found. fixtures.json holds small synthetic samples, not package data. Whether a flagged mass is an authoring error vs assembly total must be judged per package. App page not browser-tested; self_test checks it statically.
Left for owner: check SELFTEST_OUTPUT.md after host run, tune ranges against real packages.
