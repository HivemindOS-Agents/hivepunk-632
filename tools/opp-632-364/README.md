# opp-632-364 (opportunity-note checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only checker for opportunity notes. It makes no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 opp_check.py <dir>
python3 opp_check.py --json <dir>
python3 opp_check.py --explain <dir>
python3 opp_check.py --json --explain <dir>
python3 opp_check.py --only-errors <dir>
python3 opp_check.py --json --only-errors <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures in temp dirs inside this folder, imports opp_check, runs its checks, prints PASS/FAIL per check, exits 0 only on full pass.
- opp_check.py <dir>: recursively scans *.md and *.txt files (sorted), prints one line per file plus a totals line. Exit 0 all clean, 1 any problems or missing directory, 2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}. Per file: file, ok, problems (sorted).
- --explain is opt-in and does not change default output. In text mode it prints one extra line per reported problem beginning `explain: `, immediately after that file's line. In --json mode it adds an `explanations` list (same order as problems) to each file entry. Without --explain, no explanation lines or fields appear.
- --only-errors is opt-in and does not change default output. In text mode it suppresses clean-file lines (the totals line is still printed). In --json mode it filters clean files out of the `files` list; `totals` still describe all scanned files, so clean counts remain visible there. Exit codes are unchanged. It may be combined with --explain.

## Rules (DERIVED, as implemented)

- Empty files: a file with no non-blank content reports `empty: file has no content`.
- Title: for .md files the first non-blank line must start with `# `, else a `title:` problem.
- Cron: any line starting `cron:` must have exactly 5 fields (minute 0-59, hour 0-23, day-of-month 1-31, month 1-12, day-of-week 0-7), each `*`, a number, a range, a comma list, or a step form; otherwise a `cron:` problem naming the invalid field(s).
- Duplicate lines: a repeated non-blank line reports one `duplicate-line:` problem per distinct line.
- Explanations (--explain only): cron means a scheduled job may never run or run at the wrong time; empty means no information; title means the note is not identifiable at a glance; duplicate-line may be a copy-paste error; file means the file could not be read.
- Only-errors (--only-errors only): clean files (no problems) are omitted from text lines / the JSON files list; files with problems are always shown. Totals still count every scanned file.

## Worked example (DERIVED)

Clean input:

~~~
# Opportunity note

cron: 0 9 * * 1-5
A useful offline lead.
~~~

DERIVED result: ok, problems=0, exit 0. With --explain, no explanation lines (no problems). With --only-errors, no file line in text mode and an empty files list in --json mode (totals still show clean=1).

Problem input (with --explain):

~~~
no heading here
cron: 99 25 * * 9
~~~

DERIVED result: title and cron problems, ok=false, exit 1, plus one explain line per problem. With --only-errors, this file is still shown.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs, and behaviour against real note files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). Whether a note describes a genuine opportunity is UNKNOWN to this offline tool and is not claimed; it checks only the rules above.
