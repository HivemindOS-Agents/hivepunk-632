# hardcoded-secret-scan

opportunity: none

Stdlib-only offline scanner for hard-coded secrets in text/files/directories.

## Usage

~~~text
python3 secret_scan.py [file-or-dir ...] [--format text|json]
python3 self_test.py
~~~

Exit 0 clean, 1 findings, 2 usage error. Library: scan_text, scan_file, scan_dir.
Detects assignment-style secrets, private-key headers, and AWS, GitHub, Stripe and Slack token formats. Findings are redacted.

## Untested

UNTESTED: no run output is claimed here; host runner must run self_test.py in this folder. UNTESTED: entropy detection, encoded/split secrets, live-credential validity.
