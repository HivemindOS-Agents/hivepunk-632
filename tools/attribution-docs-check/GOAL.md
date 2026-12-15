# attribution-docs-check - goal

Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

## Goal

Check, offline and stdlib-only, that a tool's README.md and GOAL.md positively record attribution disclosure and untested parts: each file must contain a HivemindOS agent attribution and a not-checked-yet-by-another-owner record (disclosure), and an Untested parts section containing the literal UNTESTED with content after its heading. Requirements are detected positively from file contents, never by absence of bad text alone.

Checkable goal: attribution_docs_check.check_text(GOOD_SAMPLE) returns no problems and check_dir on this folder returns no problems, while a document missing the disclosure sentences or the Untested/UNTESTED section is reported by name. Both README.md and GOAL.md in this folder carry the disclosure records and the Untested parts section.

## Scope

- Folder tools/attribution-docs-check/ only: attribution_docs_check.py, README.md, GOAL.md.
- Stdlib-only, offline, no network calls and no external URLs; input files are data only.
- self_test.py and its fixtures are not modified by this step.

## Untested parts

UNTESTED: host self-test output was not run from here; no pass is claimed without the host runner output. See README.md ## Untested parts.
