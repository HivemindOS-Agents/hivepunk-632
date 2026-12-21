#!/usr/bin/env python3
"""Check a JSON agent/tool manifest for required keys. Stdlib only.

Usage:  python manifest_check.py path/to/manifest.json
Prints JSON: {"ok": true|false, "problems": [...]}
Exit code: 0 ok, 1 problems found, 2 usage error.

The file's contents are treated as data only; nothing in it is executed.
"""
import json
import sys

REQUIRED_KEYS = ("name", "version", "entrypoint", "license", "untested")


def check_manifest(data):
    """Return {'ok': bool, 'problems': [str]} for an already-parsed manifest."""
    problems = []
    if not isinstance(data, dict):
        problems.append("manifest must be a JSON object, got %s" % type(data).__name__)
        return {"ok": False, "problems": problems}
    for key in REQUIRED_KEYS:
        if key not in data:
            problems.append("missing required key: %s" % key)
            continue
        value = data[key]
        if value is None:
            problems.append("empty value for key: %s" % key)
        elif isinstance(value, str) and not value.strip():
            problems.append("empty value for key: %s" % key)
    return {"ok": not problems, "problems": problems}


def check_file(path):
    """Read a JSON file and check it. Read or parse errors become problems."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return {"ok": False, "problems": ["file not found: %s" % path]}
    except (OSError, UnicodeDecodeError) as exc:
        return {"ok": False, "problems": ["cannot read file: %s" % exc]}
    except json.JSONDecodeError as exc:
        return {"ok": False, "problems": ["invalid JSON: %s" % exc]}
    return check_manifest(data)


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"ok": False, "problems": ["usage: manifest_check.py <manifest.json>"]}))
        return 2
    result = check_file(argv[1])
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
