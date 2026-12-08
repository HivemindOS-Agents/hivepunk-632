# mt-search-code-632 (offline code search)

opportunity: none

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only literal search for Python source files. No network, no publish/post/upload.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 code_search.py <dir> <query>
python3 code_search.py --json <dir> <query>
python3 code_search.py --ignore-case <dir> <query>
python3 code_search.py --count <dir> <query>
python3 code_search.py --only-files <dir> <query>
python3 code_search.py --summary <dir> <query>
python3 code_search.py --context 1 <dir> <query>
python3 code_search.py --max-results 1 <dir> <query>
python3 code_search.py --ext .py,.md <dir> <query>
python3 code_search.py --json --ext .md <dir> <query>
python3 code_search.py --json --count --only-files --summary <dir> <query>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures in temp dirs inside this folder, imports code_search, prints PASS/FAIL per check, exits 0 only on full pass.
- Default text: one `path:line: text` line per match, sorted by file then line. Exit 0 if any match, 1 if none or missing directory, 2 on bad usage (missing/extra/unknown args).
- --json prints sorted JSON {matches, totals}. Each match: file, line, text. Without --count, no count field. Without --summary, no summary field. Without --context, no context field. Without --max-results, no truncated field. Without --ext, no ext field.
- --ignore-case: case-insensitive literal match (casefold). Default is case-sensitive.
- --count is opt-in: text prints only `path: matches=N` per matching file (no match lines); JSON matches become {file, count} entries. Exit codes unchanged.
- --only-files is opt-in: text prints only file paths that have at least one match (with --count, `path: matches=N`); JSON matches become {file} entries unless --count is also given. Exit codes unchanged.
- --summary is opt-in: text prints a final `summary: files_searched=N files_with_matches=N matches=N` line; JSON adds `summary` field with the same string. Totals cover all scanned files. Exit codes unchanged.
- --context N is opt-in: N must be a non-negative integer. In text mode (without --count/--only-files) each match is printed with N lines before and N lines after it, each context line in the same `path:line: text` form, clamped to file start/end; matches are printed in sorted order and may repeat shared context lines. In --json mode each match gains a `context` list of {line, text} entries for those lines. With --count or --only-files, text output follows those flags (context does not add lines) but remains accepted. Exit codes unchanged.
- --max-results N is opt-in: N must be a non-negative integer. At most N match lines are printed in text mode and at most N entries appear in JSON matches (in sorted order). With --context, only the first N matches (and their context lines) are printed. With --count or --only-files, at most N per-file entries are printed. Totals and --summary always describe all matches, not only printed ones. In --json mode a `truncated` boolean is added: true when more matches/entries exist than were printed, false otherwise. Exit codes unchanged (based on all matches).
- --ext LIST is opt-in: LIST is a comma-separated list of extensions, each starting with a dot (for example `.py,.md` or `--ext=.md`). Only files whose extension is in LIST are scanned; without --ext only *.py files are scanned (default unchanged). Extension matching is exact and case-sensitive. In --json mode an `ext` field listing the scanned extensions is added. Totals and files_searched cover only the filtered files. With --count/--only-files/--summary/--ignore-case/--context/--max-results, those flags apply within the filtered set. Exit codes unchanged.
- Flags may be combined. Query is literal, not a regex. Only files with a listed extension are scanned (sorted, relative paths); by default that is only *.py. Unreadable files are skipped for matching but counted in files_searched.

## Rules (DERIVED, as implemented)

- A match is a line containing the query as a literal substring (casefolded when --ignore-case).
- Line numbers start at 1. Text is the line without its trailing newline.
- Empty query is bad usage (exit 2). Bad --context value (missing, non-integer, negative) is bad usage (exit 2). Bad --max-results value (missing, non-integer, negative) is bad usage (exit 2). Bad --ext value (missing, empty, any entry empty, not starting with a dot, or just a dot) is bad usage (exit 2).
- Totals: files_searched = number of files found with the scanned extensions, files_with_matches = distinct files with >=1 match, matches = total matching lines.
- Context (--context N only): for a match on line L in a file with M lines, context lines are max(1, L-N) .. min(M, L+N) inclusive.
- Max-results (--max-results N only): printed entries are the first N of the full sorted list (matches, or per-file entries with --count/--only-files); truncated = (full list length > N).
- Ext (--ext LIST only): scanned files are those whose suffix (including dot) is exactly one of the LIST entries; default LIST is [.py].

## Worked example (DERIVED)

Input files:

~~~
a.py: x = search_value
b.py: y = 1
~~~

DERIVED result for query `search_value`: one match `a.py:1: x = search_value`, exit 0. With --count, text prints only `a.py: matches=1`; with --json --count --only-files --summary, matches=[{file: a.py, count: 1}] and summary=`files_searched=2 files_with_matches=1 matches=1`. With --context 1 on a file `before\nneedle_line\nafter\n` and query `needle_line`, text prints `f.py:1: before`, `f.py:2: needle_line`, `f.py:3: after`. With --max-results 1 on a search with 2 matches, text prints only the first match line; with --json --max-results 1, matches has 1 entry and truncated=true. With --ext .md on a folder with `a.py: x = search_value` and `b.md: # search_value`, only `b.md:1: # search_value` is returned; with --json --ext .md, ext=[.md].

No-match example: query `absent_xyz` gives no lines, exit 1; with --summary text prints `summary: files_searched=2 files_with_matches=0 matches=0`.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs, and behaviour against real Python files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). Whether code is correct at runtime is UNKNOWN to this offline tool and is not claimed; it checks only the literal-search rules above.
