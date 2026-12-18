# hardcoded-secret-scan

Stdlib-only offline scanner for hard-coded secrets in text/files/directories.

## Usage

~~~text
python3 scan.py [file-or-dir ...] [--format text|json]
python3 self_test.py
~~~

Exit 0 clean, 1 findings, 2 usage error. Library: scan_text, scan_file, scan_dir (also check_text/check_file aliases). Detects assignment-style secrets, private-key headers, and AWS, GitHub, Stripe and Slack token formats. Findings are redacted; values from environment lookups and obvious placeholders are ignored.

## Untested

UNTESTED: no run output is claimed here; the host runner must run python3 self_test.py alone in this folder and SELFTEST_OUTPUT.md records the real result. UNTESTED: entropy detection, encoded/split secrets, live-credential validity, and formats beyond those listed.
