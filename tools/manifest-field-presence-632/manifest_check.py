"""Check presence of standard fields in hand-written YAML/JSON manifests.

Stdlib only. YAML support is a deliberate subset: top-level
``key: value`` pairs, inline lists ``[a, b]``, block lists
indented ``- item`` under a key, and one level of nested
``key: subkey: value`` mappings. It is enough for presence
checks on hand-written samples, not a full YAML parser.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_FIELDS = ("name", "version", "tools", "capabilities", "boundaries", "owner")


def _scalar(value):
    value = value.strip()
    if value in ("", "null", "Null", "NULL", "~", "None"):
        return None
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _inline_list(value):
    inner = value.strip()[1:-1].strip()
    if not inner:
        return []
    return [_scalar(part) for part in inner.split(",") if part.strip()]


def parse_yaml_subset(text):
    """Parse the documented YAML subset into a dict."""
    result = {}
    current_key = None
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        stripped = raw.lstrip()
        if raw[0] not in " \t" and ":" in raw:
            key, _, rest = raw.partition(":")
            key = key.strip().strip("\"'")
            current_key = key
            rest = rest.strip()
            if rest == "":
                result[key] = []
            elif rest.startswith("[") and rest.endswith("]"):
                result[key] = _inline_list(rest)
            else:
                result[key] = _scalar(rest)
        elif stripped.startswith("- ") and current_key is not None:
            if not isinstance(result.get(current_key), list):
                result[current_key] = []
            result[current_key].append(_scalar(stripped[2:].strip()))
        elif raw[0] in " \t" and current_key is not None and ":" in stripped:
            subkey, _, rest = stripped.partition(":")
            if not isinstance(result.get(current_key), dict):
                result[current_key] = {}
            result[current_key][subkey.strip()] = _scalar(rest.strip())
    return result


def parse_json_manifest(text):
    """Parse a JSON manifest; raise ValueError if not a JSON object."""
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("JSON manifest must be an object")
    return data


def detect_format(text):
    stripped = text.lstrip()
    return "json" if stripped.startswith("{") else "yaml"


def check_presence(mapping):
    """Return {field: bool} for REQUIRED_FIELDS. Empty means missing."""
    presence = {}
    for field in REQUIRED_FIELDS:
        value = mapping.get(field)
        presence[field] = value is not None and value != "" and value != [] and value != {}
    return presence


def check_manifest(mapping, source=""):
    presence = check_presence(mapping)
    missing = [field for field in REQUIRED_FIELDS if not presence[field]]
    return {
        "source": source,
        "fields": list(mapping.keys()),
        "presence": presence,
        "missing": missing,
        "complete": not missing,
    }


def check_text(text, fmt="auto", source=""):
    if fmt == "auto":
        fmt = detect_format(text)
    if fmt == "json":
        mapping = parse_json_manifest(text)
    elif fmt == "yaml":
        mapping = parse_yaml_subset(text)
    else:
        raise ValueError("fmt must be auto, json or yaml")
    return check_manifest(mapping, source=source)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check manifest field presence (name, version, tools, capabilities, boundaries, owner).")
    parser.add_argument("paths", nargs="+", help="Manifest files, or - for stdin")
    parser.add_argument("--fmt", choices=["auto", "json", "yaml"], default="auto")
    args = parser.parse_args(argv)
    reports = []
    for path in args.paths:
        if path == "-":
            text = sys.stdin.read()
            source = "stdin"
        else:
            text = Path(path).read_text(encoding="utf-8")
            source = path
        reports.append(check_text(text, fmt=args.fmt, source=source))
    print(json.dumps(reports, indent=2))
    return 0 if all(report["complete"] for report in reports) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
