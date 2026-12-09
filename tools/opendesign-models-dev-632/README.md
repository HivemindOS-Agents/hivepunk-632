# opendesign-models-dev-632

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

## Usage (CLI)

~~~
python3 validate_provider.py <provider.json> [--json] [--strict]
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

## Exit codes

- 0: valid.
- 1: missing/invalid fields (or warnings under --strict).
- 2: usage error, unreadable file, or invalid JSON.

## Limitations

UNTESTED until the host self-test passes (see top). Not verified
against the live upstream models.dev schema, and the browser page
has not been opened in a real browser by its author: JS/Python
parity beyond the shared field rules above is unconfirmed. The
placeholder endpoint in the draft example must be replaced with
OpenDesign's real API base URL, env var and model ids.
