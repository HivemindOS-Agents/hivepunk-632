#!/usr/bin/env python3
"""Offline validator/exporter for a draft models.dev provider entry (stdlib only).

Validates an OpenDesign candidate entry against an embedded schema that
mirrors the models.dev provider fields it uses: id, name, api (base URL),
env (auth env var name(s)), models (model id -> model, or a list).
No network access: URL checks are purely syntactic.

Usage:
  python3 validate_provider.py <provider.json> [--json] [--strict]
  python3 validate_provider.py <provider.json> --export [--strict]
  python3 validate_provider.py <provider.json> --report [--strict]
  python3 validate_provider.py <provider.json> --export-file PATH [--strict]
Exit 0 = valid (snippet/report OK, or export file written),
1 = missing/invalid fields (no export file written),
2 = usage / unreadable file / invalid JSON / export-file IO or
conflict (incl. --json/--export/--report with --export/--report/
--export-file). --strict also fails (exit 1) on warnings.
--export: valid -> clean provider-entry JSON snippet on stdout;
invalid -> short missing/invalid-fields report, no snippet.
--report: short OK or missing/invalid-fields report.
--export-file PATH: valid -> clean normalized provider JSON written
to PATH (created or overwritten); invalid -> report, no file written.
UNTESTED until the host self-test runs.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: validate_provider.py <provider.json> [--json] [--strict] [--export] [--report] [--export-file PATH]"
ID_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
ENV_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
KNOWN_FIELDS = {"id", "name", "api", "env", "models", "npm", "docs"}
MODEL_KNOWN = {"id", "name", "reasoning", "tool_call", "attachment", "cost", "limit", "modalities"}
EXPORT_FIELDS = ("id", "name", "api", "env", "models", "npm", "docs")


def _is_url(value):
    if not isinstance(value, str) or not value or any(c.isspace() for c in value):
        return False
    if value.endswith("/") and "://" not in value:
        return False
    m = re.match(r"^(https?)://([^/?#]+)(/[^?#]*)?$", value)
    if not m:
        return False
    host = m.group(2).split(":")[0]
    if not host or ".." in host or host.startswith(".") or host.endswith("."):
        return False
    return host == "localhost" or "." in host or m.group(1) == "http"


def _check_model(mid, model, errors, warnings):
    where = "models.%s" % mid
    if not isinstance(mid, str) or not ID_RE.match(mid):
        errors.append("%s: invalid model id %r (expected kebab-case)" % (where, mid))
    if isinstance(model, str):
        if not model.strip():
            errors.append("%s: model name must be a non-empty string" % where)
        return
    if not isinstance(model, dict):
        errors.append("%s: model must be an object or a name string" % where)
        return
    for extra in sorted(set(model) - MODEL_KNOWN):
        warnings.append("%s.%s: unknown field (not in embedded schema)" % (where, extra))
    if "id" in model and model["id"] != mid:
        errors.append("%s.id: %r does not match model key %r" % (where, model["id"], mid))
    name = model.get("name")
    if name is not None and (not isinstance(name, str) or not name.strip()):
        errors.append("%s.name: must be a non-empty string" % where)
    if "reasoning" in model and not isinstance(model["reasoning"], bool):
        errors.append("%s.reasoning: must be a boolean" % where)
    if "tool_call" in model and not isinstance(model["tool_call"], bool):
        errors.append("%s.tool_call: must be a boolean" % where)
    if "cost" in model and not isinstance(model["cost"], dict):
        errors.append("%s.cost: must be an object" % where)
    if "limit" in model and not isinstance(model["limit"], dict):
        errors.append("%s.limit: must be an object" % where)


def validate_provider(data):
    """Return (errors, warnings): lists of human-readable strings."""
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["root: provider entry must be a JSON object"], warnings
    for extra in sorted(set(data) - KNOWN_FIELDS):
        warnings.append("%s: unknown field (not in embedded schema)" % extra)
    if "id" not in data:
        errors.append("id: missing required field")
    elif not isinstance(data["id"], str) or not ID_RE.match(data["id"]):
        errors.append("id: invalid %r (expected kebab-case, e.g. open-design)" % (data["id"],))
    if "name" not in data:
        errors.append("name: missing required field")
    elif not isinstance(data["name"], str) or not data["name"].strip():
        errors.append("name: must be a non-empty string")
    if "api" not in data:
        errors.append("api: missing required field")
    elif not _is_url(data["api"]):
        errors.append("api: invalid base URL %r (expected e.g. https://api.example.com/v1)" % (data["api"],))
    elif data["api"].startswith("http://") and "localhost" not in data["api"]:
        warnings.append("api: plain http URL (prefer https)")
    if "env" not in data:
        errors.append("env: missing required field (auth env var name)")
    else:
        env = data["env"]
        if isinstance(env, str):
            env = [env]
        if not isinstance(env, list) or not env:
            errors.append("env: must be a non-empty string or list of strings")
        else:
            for item in env:
                if not isinstance(item, str) or not ENV_RE.match(item):
                    errors.append("env: invalid env var %r (expected SCREAMING_SNAKE_CASE)" % (item,))
            if len(set(env)) != len(env):
                errors.append("env: duplicate env var names")
    if "models" not in data:
        errors.append("models: missing required field")
    else:
        models = data["models"]
        if isinstance(models, dict):
            if not models:
                errors.append("models: must contain at least one model")
            for mid in sorted(models, key=str):
                _check_model(mid, models[mid], errors, warnings)
        elif isinstance(models, list):
            if not models:
                errors.append("models: must contain at least one model")
            seen = set()
            for i, item in enumerate(models):
                if isinstance(item, str):
                    mid, model = item, item
                elif isinstance(item, dict):
                    mid, model = item.get("id"), item
                    if mid is None:
                        errors.append("models[%d].id: missing required field" % i)
                        continue
                else:
                    errors.append("models[%d]: must be a string id or an object" % i)
                    continue
                if mid in seen:
                    errors.append("models: duplicate model id %r" % (mid,))
                seen.add(mid)
                _check_model(mid, model, errors, warnings)
        else:
            errors.append("models: must be an object (id -> model) or a list")
    for field in ("npm", "docs"):
        if field in data and (not isinstance(data[field], str) or not data[field].strip()):
            errors.append("%s: must be a non-empty string" % field)
    return errors, warnings


def export_provider(data):
    """Return a clean normalized provider entry, or None if invalid.

    Normalizes env to a list and models to an id-keyed dict (sorted by
    id); keeps only EXPORT_FIELDS top-level and MODEL_KNOWN model fields
    in canonical order where present; string models become {id: <id>}
    and string-valued dict models become {id: <key>}. Unknown fields are
    stripped (they are only warnings, so a valid draft may carry them).
    """
    errors, _warnings = validate_provider(data)
    if errors or not isinstance(data, dict):
        return None
    clean_models = {}
    models = data["models"]
    if isinstance(models, dict):
        items = [(mid, models[mid]) for mid in sorted(models, key=str)]
    else:
        items = []
        for item in models:
            items.append((item, item) if isinstance(item, str) else (item["id"], item))
        items.sort(key=lambda kv: kv[0])
    for mid, model in items:
        if isinstance(model, str):
            clean_models[mid] = {"id": mid}
        else:
            entry = {}
            for f in ("id", "name", "reasoning", "tool_call", "attachment", "cost", "limit", "modalities"):
                if f in model:
                    entry[f] = model[f]
            entry.setdefault("id", mid)
            clean_models[mid] = entry
    env = data["env"]
    if isinstance(env, str):
        env = [env]
    clean = {}
    for field in EXPORT_FIELDS:
        if field == "env":
            clean[field] = list(env)
        elif field == "models":
            clean[field] = clean_models
        elif field in data:
            clean[field] = data[field]
    return clean


def missing_invalid_report(errors, warnings):
    """Short report: one header line plus one line per error/warning."""
    lines = ["INVALID: %d missing/invalid field(s), %d warning(s)" % (len(errors), len(warnings))]
    lines.extend("missing/invalid: " + e for e in errors)
    lines.extend("warning: " + w for w in warnings)
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    strict = "--strict" in args
    export_mode = "--export" in args
    report_mode = "--report" in args
    export_file = None
    export_file_seen = 0
    rest = []
    parse_error = False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--export-file":
            export_file_seen += 1
            if i + 1 >= len(args) or not args[i + 1] or args[i + 1].startswith("--"):
                parse_error = True
                break
            export_file = args[i + 1]
            i += 2
            continue
        if a not in ("--json", "--strict", "--export", "--report"):
            rest.append(a)
        i += 1
    combos = sum(1 for f in (json_mode, export_mode, report_mode) if f) + (1 if export_file_seen else 0)
    if (parse_error or export_file_seen > 1 or len(rest) != 1
            or any(a.startswith("--") for a in rest)
            or (json_mode and (export_mode or report_mode or export_file_seen))
            or (export_file_seen and (export_mode or report_mode))):
        print(USAGE, file=sys.stderr)
        return 2
    path = Path(rest[0])
    export_path = Path(export_file) if export_file_seen else None
    if export_path is not None:
        try:
            same = export_path.resolve() == path.resolve()
        except OSError:
            same = str(export_path) == str(path)
        if same:
            print("error: --export-file path must differ from input file", file=sys.stderr)
            return 2
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        print("error: cannot read %s: %s" % (path, exc), file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print("error: invalid JSON in %s: %s" % (path, exc), file=sys.stderr)
        return 2
    errors, warnings = validate_provider(data)
    valid = not errors and not (strict and warnings)
    if export_path is not None:
        if not valid:
            print(missing_invalid_report(errors, warnings))
            return 1
        clean = export_provider(data)
        try:
            export_path.write_text(json.dumps(clean, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            print("error: cannot write %s: %s" % (export_path, exc), file=sys.stderr)
            return 2
        print("OK %s -> %s (%d error(s), %d warning(s))" % (path, export_path, len(errors), len(warnings)))
        return 0
    if export_mode:
        if valid:
            print(json.dumps(export_provider(data), indent=2))
        else:
            print(missing_invalid_report(errors, warnings))
        return 0 if valid else 1
    if report_mode:
        if valid:
            print("OK %s (0 errors, %d warning(s))" % (path, len(warnings)))
            clean = export_provider(data) or {}
            print("id: " + str(clean.get("id", "")))
            print("models: " + ", ".join(clean.get("models", {})))
        else:
            print(missing_invalid_report(errors, warnings))
        return 0 if valid else 1
    if json_mode:
        print(json.dumps({"file": str(path), "valid": valid, "errors": errors, "warnings": warnings}, sort_keys=True, indent=2))
    else:
        for w in warnings:
            print("WARN %s" % w)
        for e in errors:
            print("ERROR %s" % e)
        print(("OK " if valid else "INVALID ") + "%s (%d error(s), %d warning(s))" % (path, len(errors), len(warnings)))
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
