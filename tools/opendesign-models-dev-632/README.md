# opendesign-models-dev-632

opportunity: opp-632-437

UNTESTED: made by an AI agent. This code was not run locally by its
author; correctness is UNKNOWN until HivemindOS logs a passing run
in SELFTEST_OUTPUT.md (written only by that host run). Run:
python3 tools/opendesign-models-dev-632/self_test.py

Offline, standard-library-only validator for a draft models.dev
provider entry for OpenDesign (for the OpenCode /connect catalog
ask, https://github.com/nexu-io/open-design/issues/9502). It checks
a candidate entry against an embedded schema mirroring the
models.dev fields it uses. URL checks are purely syntactic; nothing
is fetched. The embedded schema is a local mirror, not a fetched
copy of the current upstream models.dev schema, which could not be
confirmed offline.

## Browser app (offline, no network)

Open app/index.html in a browser (double-click, or serve the folder
locally yourself). Paste a provider JSON into the textarea, click
Validate (or just type: it re-checks on input), optionally tick
strict so warnings also fail, or click "Load draft example" to fill
the embedded draft. Results list WARN/ERROR lines and a final
OK/INVALID line. The page is a single self-contained HTML file:
no external scripts, styles, fonts or requests of any kind, so it
works with no network. Its JavaScript mirrors validate_provider.py
(id kebab-case, name, api URL, env, models, optional npm/docs,
unknown-field warnings); the Python CLI remains the source of truth.
The browser page does not have the --export/--report/--export-file
modes below; use the CLI for a clean snippet or file.

## Usage (CLI)

~~~
python3 validate_provider.py <provider.json> [--json] [--strict]
python3 validate_provider.py <provider.json> --export [--strict]
python3 validate_provider.py <provider.json> --report [--strict]
python3 validate_provider.py <provider.json> --export-file PATH [--strict]
python3 self_test.py
~~~

- Required: id (kebab-case, e.g. open-design), name (non-empty),
  api (http/https base URL), env (auth env var name or non-empty
  list, SCREAMING_SNAKE_CASE), models (non-empty object of
  model-id -> model, or list of ids/objects).
- Optional: npm, docs (non-empty strings). Unknown top-level/model
  fields warn but do not fail unless --strict.
- fixtures.json holds draft, good, bad and missing-field cases.
  The draft/good api/env/model values are explicit placeholders
  (api.example.com) to replace with OpenDesign's real ones before
  any upstream submission.

### Report/export mode

- --export on a valid draft prints only a clean provider-entry JSON
  snippet to stdout: fields id, name, api, env, models (plus npm/docs
  when present) in that order; env normalized to a list, models
  normalized to an id-keyed object sorted by model id (a string model
  becomes {"id": <id>}); unknown top-level/model fields stripped.
  Exit 0.
- --export on an invalid draft (or warnings under --strict) prints
  no JSON snippet, only a short report: an "INVALID: N
  missing/invalid field(s), M warning(s)" header followed by one
  "missing/invalid: ..." line per error and one "warning: ..." line
  per warning. Exit 1.
- --report always prints that short style: "OK <file>" plus id/models
  lines when valid, the INVALID report above when not.
- --json cannot be combined with --export, --report or
  --export-file, and --export-file cannot be combined with --export
  or --report (usage, exit 2).

### Export to file

- --export-file PATH on a valid draft writes that same clean
  normalized provider JSON (indent 2, trailing newline) to PATH,
  creating it or overwriting an existing file, then prints
  "OK <input> -> <PATH> (0 error(s), N warning(s))". Exit 0.
  Warnings alone still write unless --strict is given.
- --export-file on an invalid draft (or warnings under --strict)
  writes nothing: no new file is created and a pre-existing PATH is
  left untouched. It prints the short INVALID report to stdout.
  Exit 1.
- Exit 2 (no write) on conflicts/IO: --export-file combined with
  --json/--export/--report, missing or duplicated PATH value, PATH
  naming the same file as the input, or a target that cannot be
  written (e.g. missing parent directory, or PATH is a directory).

## Exit codes

- 0: valid (plain/--json check passed, --export snippet emitted,
  --report OK, or --export-file written).
- 1: missing/invalid fields (or warnings under --strict), including
  --export/--report on an invalid draft, and --export-file (no file
  written).
- 2: usage error (including --json with --export/--report/
  --export-file, --export-file with --export/--report, missing or
  duplicated --export-file PATH, or PATH equal to the input),
  unreadable file, invalid JSON, or an unwritable --export-file
  target.

## Limitations

UNTESTED until the host self-test passes (see top). Not verified
against the live upstream models.dev schema, and the browser page
has not been opened in a real browser by its author: JS/Python
parity beyond the shared field rules above is unconfirmed. The
placeholder endpoint in the draft example must be replaced with
OpenDesign's real API base URL, env var and model ids.
