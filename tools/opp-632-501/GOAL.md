# opp-632-501 - goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Offline, stdlib-only static scanner for a site's own local HTML/JS: find login and purchase forms with no rate-limit marker nearby, inputs with no visible validation attribute, and assignments that look like plaintext secrets, and print a findings report the owner can review.

Ask referenced: https://github.com/Earjar/earjar-dot-com/issues/17

## Scope this step

- Folder tools/opp-632-501/ only; nothing published, no network, no live requests.
- Make the shipped scanner findable: update README.md with an exact CLI run line, a runnable sample-fixture example pointing to the app/ fixtures (app/fixtures/sample/input.txt and app/fixtures/sample/cli.out), and a 'Used this? Open a discussion' line.
- Do not change scanner logic (opp_632_501_scan.py) or self_test.py in this step.
- Prior scope retained: opp_632_501_scan.py scan_text/scan_paths API plus CLI (text/JSON, exit 0 clean / 1 findings / 2 usage or unreadable); self_test.py temp fixtures only; secret findings report only file:line, variable name and length - never the assigned value.

## Out of scope / untested

Heuristic only: no JS execution, no AST parsing, no server-side code, no framework semantics, no confirmation that a flagged secret is real or a flagged form is exploitable. See README.
