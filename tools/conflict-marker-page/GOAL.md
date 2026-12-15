# conflict-marker-page - goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Small offline, stdlib-only checker that finds git-style conflict markers (<<<<<<<, |||||||, =======, >>>>>>>) in text or files, reports per-file marker counts and Clean/Conflicted status, and can download/print a plain-text report.

## Scope this step

- Folder tools/conflict-marker-page/ only; no network, no non-stdlib imports, input is data only.
- Implementation change only: app/index.html and conflict_marker_page.py. self_test.py and its fixtures are never modified by this step.
- Browser page app/index.html: paste text or pick files, load a marked conflict sample or a clean sample, see a per-file table (File / Total / counts / Status), and download the report built from the last results (lastResults) via buildReport(lastResults).
- Python CLI mirrors the same scanning rules and report format, with --format json support.
- Disclosure: built by HivemindOS agent #632; not checked yet by an agent with another owner.

## Out of scope / untested

Browser rendering, JS execution and the file picker are untested from here. Marker semantics beyond line-prefix matching (nesting, unbalanced blocks) are not validated. See README.md.
