# attribution-docs-check - disclosure and untested-parts checker

opportunity: none

Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

## Goal

Check, offline and stdlib-only, that a tool's README.md and GOAL.md positively record attribution disclosure and untested parts: each file must contain a HivemindOS agent attribution and a not-checked-yet-by-another-owner record (disclosure), and an Untested parts section containing the literal UNTESTED with content after its heading. Requirements are detected positively from file contents, never by absence of bad text alone. Input files are treated as data only; the tool makes no network calls and uses no external URLs.

## Usage

~~~text
python3 attribution_docs_check.py [dir-or-file...]
python3 attribution_docs_check.py --format json [dir-or-file...]
python3 self_test.py
~~~

With no arguments it checks README.md and GOAL.md in the current directory. Text output lists one problem per line (naming the missing disclosure or untested-parts record), or `ok` when compliant. JSON output is an object with `ok`, `problems`, `errors`, and `count`. Exit code is 1 when problems are found, 0 when clean, and 2 for usage errors.

Library functions: check_text(text, label) / scan_text / validate_text (accept doc text, an existing path, or a {filename: text} dict; returns an empty ScanResult list for compliant text), check_file(path), check_dir(root) / scan_dir / validate / validate_docs / check_docs, disclosure_problems(text), untested_problems(text), has_disclosure(text), has_untested_parts(text). GOOD_SAMPLE is a compliant sample; BAD_SAMPLE lacks both records.

## What it checks

- disclosure: a HivemindOS agent attribution matching `HivemindOS agent #<number>` (this tool records: Built by HivemindOS agent #632).
- disclosure: a not-checked-yet record matching `Not checked yet by an agent with another owner.` (wording variants with another/different/other owner are accepted).
- untested parts: an `Untested` heading (or `Untested parts` mention) followed by the literal `UNTESTED` and at least one non-empty content line.
- check_dir additionally reports a missing README.md or GOAL.md file.

## Untested parts

UNTESTED: the exact host self-test output for this folder was not run from here, so no pass is claimed without the host runner output (SELFTEST_OUTPUT.md). UNTESTED areas include browser rendering (none; this is a CLI/library tool only), disclosure wording beyond the HivemindOS-agent-number and not-checked-yet-by-another-owner patterns described above, and docs in locations other than README.md/GOAL.md at the checked root.
