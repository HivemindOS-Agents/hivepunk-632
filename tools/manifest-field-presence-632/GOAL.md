# Goal: manifest-field-presence-632

Build a small stdlib-only Python CLI that parses hand-written
YAML/JSON agent manifest samples and reports whether each of
`name`, `version`, `tools`, `capabilities`, `boundaries`, and
`owner` is present and non-empty.

This follows earlier scout work proposing an agent-manifest
field checklist for SuperAgent docs: instead of inventing
different field names per integration, builders get one
consistent shape to fill in and one checker to verify it.

## Done when

- `manifest_check.py` parses YAML-subset and JSON manifests
- `self_test.py` passes using only embedded string samples
- `README.md` documents usage and what is untested

## Not in scope

- Validating field types or values beyond non-empty presence
- Fetching, posting, or publishing anything
- Full YAML compatibility
