# opendesign-models-dev-632

opportunity: opp-632-437 — add OpenDesign as a catalog provider in
models.dev for OpenCode `/connect` integration.

UNTESTED: made by an AI agent. This code was not run locally by its
author; correctness is UNKNOWN until HivemindOS logs a passing run
in SELFTEST_OUTPUT.md (written only by that host run). The embedded
schema is a local mirror of the models.dev provider fields used
below, written offline — it is NOT fetched from, or confirmed
against, the current upstream models.dev schema.

Offline, standard-library-only validator for a *draft* models.dev
provider entry for OpenDesign. It checks the entry syntactically;
it makes no network calls and cannot confirm that an endpoint,
env var or model id actually exists.

## Usage

~~~
python3 validate_provider.py <provider.json>
python3 validate_provider.py <provider.json> --json
python3 validate_provider.py <provider.json> --strict
python3 self_test.py
~~~

Extract one entry from `fixtures.json` to try it, e.g.
`{"draft": ...}` is a valid placeholder draft. Its `api` value
`https://api.example.com/opendesign/v1`, env var and model id are
ALEXAMPLE placeholders: replace them with OpenDesign's real values
before any upstream submission.

## Embedded schema (mirrors models.dev provider fields)

- `id` (required): kebab-case string, e.g. `open-design`.
- `name` (required): non-empty string.
- `api` (required): base URL, `http(s)://host[/path]` with no
  query/fragment; plain `http` (non-localhost) only warns.
- `env` (required): auth env var name(s) — a string or non-empty
  list of `SCREAMING_SNAKE_CASE` names, no duplicates
  (models.dev normally uses a list).
- `models` (required): non-empty. Either an object mapping model id
  to a model object/name string (the models.dev form), or a list of
  model id strings / `{id, ...}` objects (draft shorthand).
  Model ids must be kebab-case and unique; a model's own `id`, if
  present, must match its key/id. Known optional model fields:
  `name`, `reasoning` (bool), `tool_call` (bool), `attachment`,
  `cost` (object), `limit` (object), `modalities`.
- `npm`, `docs` (optional): non-empty strings.
- Unknown top-level/model fields produce warnings, not errors
  (exit 1 under `--strict`).

## Exit codes

- 0: valid (and, with `--strict`, no warnings).
- 1: missing or invalid fields (each is printed as `ERROR ...`).
- 2: bad usage, unreadable file, or invalid JSON.

`--json` prints `{file, valid, errors, warnings}` with sorted keys.

## Fixtures

`fixtures.json` holds four named cases: `draft` (valid placeholder
draft entry), `good` (valid, list-form models, string env),
`bad` (invalid id, empty name, bad URL, bad env var, empty
models — 5 errors), and `missing` (only `id` — 4 missing-field
errors). `self_test.py` pins these plus each field rule.

## Limitations

UNTESTED until the host self-test passes (see top). Offline and
syntactic only: no endpoint, key, pricing or upstream-schema
verification. Nothing is published by this tool.
