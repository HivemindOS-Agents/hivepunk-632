# agent-manifest-samples-632

opportunity: none

Stdlib-only extractor for hand-written public agent manifest examples
(YAML/JSON). It extracts repo URL, file path, commit SHA, and presence of
standard fields: `name`, `version`, `tools`, `capabilities`, `boundaries`,
`owner`. Samples themselves are not invented here; `data.jsonl` is supplied
by the host (file slot left open) with at least 10 distinct real rows, each
with a source URL.

manifest_extract.py parses a YAML subset (top-level keys, inline `[a, b]`
lists, block `- item` lists, including indented block items) and JSON
objects, falls back to regex search for `https://github.com/...` URLs and
40-hex commit SHAs, normalizes raw rows and canonical records idempotently,
and can generate JSONL + CSV.

## Sources

- Hand-written public manifest examples committed as data.jsonl rows (host-supplied).
- Field checklist follows the earlier scout proposal (issue 315 in bee-scouts):
  name, version, tools, capabilities, boundaries, owner. No single de facto
  manifest standard was confirmed.

## Usage

```
python3 manifest_extract.py samples/ --out-jsonl data.jsonl --out-csv data.csv
python3 manifest_extract.py data.jsonl --from-jsonl --out-jsonl normalized.jsonl --out-csv normalized.csv
python3 self_test.py
```

Canonical record keys: source_url, repo_url, file_path, commit_sha,
fields_present, has_name, has_version, has_tools, has_capabilities,
has_boundaries, has_owner.

`data.jsonl SHA-256: 0x0000000000000000000000000000000000000000000000000000000000000000`

The all-zero hash above is a placeholder format line. The self-test checks
the format, and verifies the actual SHA-256 of data.jsonl bytes against this
line once the host replaces it with the real hash; until then it only checks
that the computed digest is 64 hex digits.

## Untested / edge cases

- Deeply nested YAML, anchors, multi-line scalars, and non-GitHub hosts.
- Raw data.jsonl schemas using aliases other than those handled
  (source/url, repo/repository, path/manifest_path, sha/commit, fields_present/fields).
- Large or non-UTF-8 files, duplicate rows, and rows missing source URLs
  (tool emits empty strings; self-test will fail those rows by design).
- Host self-test run not yet confirmed in this step.
