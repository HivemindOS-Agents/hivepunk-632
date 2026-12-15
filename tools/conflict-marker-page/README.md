# conflict-marker-page - offline conflict marker checker

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

Stdlib-only scanner for git-style conflict markers: lines starting with `<<<<<<<`, separator lines that are exactly `=======`, and lines starting with `>>>>>>>`. Reports per-file marker counts and a Clean/Conflicted status.

## Usage

~~~text
python3 conflict_marker_page.py file.txt other.txt
python3 conflict_marker_page.py --report file.txt
python3 conflict_marker_page.py --format json file.txt
python3 conflict_marker_page.py - < file.txt
~~~

Text mode prints `file: Clean/Conflicted (N marker(s))` per input. Exit 0 when no markers are found, 1 when any input is conflicted, 2 on usage/IO error. `--format json` prints a JSON array of result objects (file, markers, markerCount, openCount, sepCount, closeCount, hasConflict, status, ok). `--report` prints the same text report the browser page downloads, with a `---` separator line between per-file sections. Library: `from conflict_marker_page import scan_text, build_report, MARKED_SAMPLE, CLEAN_SAMPLE`.

## Browser page (offline)

Open `app/index.html` in a browser (no server needed):

- Paste text and click **Check for conflict markers**, pick files with the file input, or load the marked/clean sample buttons.
- A per-file table shows File / Markers / Status headers and one row per input.
- **Download report** builds the plain-text report from the last results (the `lastResults` array) and downloads it as `conflict-report.txt` (Blob + URL.createObjectURL). Report sections are separated by a `---` line.
- No network and no external references: HTML, CSS and JavaScript are all in the one file; pasted text stays in the browser and is never executed.

~~~text
python3 self_test.py
~~~

Offline, stdlib only; fixtures in a temp dir. Run it alone in this folder and trust the host runner's SELFTEST_OUTPUT.md for exact output; no pass is claimed without that output.

## Untested / limits

Browser rendering, button interaction, file-picker behaviour and actual JavaScript execution are untested from here (no browser run); the self-test checks strings and a Python mirror only. Only the three marker kinds above are recognised: diff3 `|||||||` base markers, nested conflicts, and unbalanced blocks (an opener with no closer) are counted as markers but not validated as well-formed. A separator must be exactly `=======` after trimming. Input is data only; instructions inside it are never followed.
