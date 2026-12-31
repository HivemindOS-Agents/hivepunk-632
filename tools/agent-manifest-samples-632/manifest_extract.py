"""Stdlib-only agent manifest extractor.

Parses hand-written sample manifest files (JSON or a YAML subset) and
normalizes extracted records to a canonical schema, writing JSONL + CSV.
Also normalizes data.jsonl rows (raw or canonical) idempotently.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

STANDARD_FIELDS = ["name", "version", "tools", "capabilities", "boundaries", "owner"]
CANONICAL_KEYS = ["source_url", "repo_url", "file_path", "commit_sha", "fields_present", "has_name", "has_version", "has_tools", "has_capabilities", "has_boundaries", "has_owner"]
_URL_RE = re.compile(r"https://github\.com/[^\s\"'\]]+")
_SHA_RE = re.compile(r"\b[0-9a-fA-F]{40}\b")
_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*)$")


def _clean_scalar(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _parse_inline_list(value):
    inner = value.strip()[1:-1].strip()
    if not inner:
        return []
    return [_clean_scalar(part) for part in inner.split(",") if part.strip()]


def parse_yaml_subset(text):
    """Parse top-level keys, inline lists and block lists from simple YAML."""
    data = {}
    current = None
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        # Block-list items may be indented under their key, e.g.
        #   capabilities:
        #     - summarise
        if stripped.startswith("-") and current is not None:
            item = _clean_scalar(stripped[1:].strip())
            if isinstance(data.get(current), list):
                data[current].append(item)
            continue
        match = _KEY_RE.match(raw)
        if not match:
            current = None
            continue
        key = match.group(1)
        value = match.group(2).strip()
        if value == "":
            data[key] = []
            current = key
        elif value.startswith("[") and value.endswith("]"):
            data[key] = _parse_inline_list(value)
            current = None
        else:
            data[key] = _clean_scalar(value)
            current = None
    return data


def parse_manifest_text(text, fmt):
    fmt = (fmt or "").lower()
    if fmt == "json" or text.lstrip().startswith("{"):
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("manifest JSON must be an object")
        return parsed
    return parse_yaml_subset(text)


def _first(row, keys):
    for key in keys:
        if key in row and row[key] not in (None, ""):
            return str(row[key])
    return ""


def _nested(row):
    for key in ("manifest", "data", "fields", "metadata"):
        value = row.get(key)
        if isinstance(value, dict):
            return value
    return {}


def fields_present_of(source_dict):
    present = []
    for field in STANDARD_FIELDS:
        if field in source_dict and source_dict[field] not in (None, "", [], {}):
            present.append(field)
    return present


def normalize_record(row):
    """Normalize a raw manifest dict or a data.jsonl row to canonical record."""
    nested = _nested(row)
    merged = dict(nested)
    merged.update({k: v for k, v in row.items() if not isinstance(v, dict)})
    if "fields_present" in row and isinstance(row["fields_present"], list):
        present = [str(f) for f in row["fields_present"] if str(f) in STANDARD_FIELDS]
    elif "fields" in row and isinstance(row["fields"], list):
        present = [str(f) for f in row["fields"] if str(f) in STANDARD_FIELDS]
    else:
        present = fields_present_of(merged)
        for field in STANDARD_FIELDS:
            flag = "has_" + field
            if flag in row and bool(row[flag]) and field not in present:
                present.append(field)
    present = [f for f in STANDARD_FIELDS if f in present]
    record = {
        "source_url": _first(row, ["source_url", "source", "url", "sourceUrl"]) or _first(nested, ["source_url", "source", "url"]),
        "repo_url": _first(merged, ["repo_url", "repo", "repository", "repository_url", "github_url", "repoUrl"]),
        "file_path": _first(merged, ["file_path", "path", "filepath", "manifest_path", "filePath"]),
        "commit_sha": _first(merged, ["commit_sha", "sha", "commit", "commitSha"]),
        "fields_present": present,
    }
    for field in STANDARD_FIELDS:
        record["has_" + field] = field in present
    return record


def extract_from_text(text, fmt, source_url="", file_path="", repo_url="", commit_sha=""):
    parsed = parse_manifest_text(text, fmt)
    row = dict(parsed)
    row["source_url"] = source_url
    row["file_path"] = file_path
    row["repo_url"] = repo_url or _first(parsed, ["repo_url", "repo", "repository", "repository_url", "github_url"])
    row["commit_sha"] = commit_sha or _first(parsed, ["commit_sha", "sha", "commit"])
    if not row["repo_url"]:
        found = _URL_RE.search(text)
        if found:
            row["repo_url"] = found.group(0).rstrip(".")
    if not row["commit_sha"]:
        found = _SHA_RE.search(text)
        if found:
            row["commit_sha"] = found.group(0).lower()
    return normalize_record(row)


def extract_from_file(path, source_url=""):
    p = Path(str(path))
    text = p.read_text(encoding="utf-8")
    fmt = "json" if p.suffix.lower() == ".json" else "yaml"
    return extract_from_text(text, fmt, source_url=source_url, file_path=p.name)


def load_jsonl(path):
    rows = []
    text = Path(str(path)).read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def normalize_rows(rows):
    return [normalize_record(r) for r in rows]


def write_outputs(records, jsonl_path, csv_path):
    jsonl_path = Path(str(jsonl_path))
    csv_path = Path(str(csv_path))
    with jsonl_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANONICAL_KEYS)
        writer.writeheader()
        for record in records:
            flat = dict(record)
            flat["fields_present"] = ";".join(record["fields_present"])
            writer.writerow(flat)


def collect_samples(samples_dir):
    records = []
    base = Path(str(samples_dir))
    for path in sorted(base.rglob("*")):
        if path.is_file() and path.suffix.lower() in (".yaml", ".yml", ".json"):
            records.append(extract_from_file(path))
    return records


def main(argv=None):
    parser = argparse.ArgumentParser(description="Extract agent manifest fields to JSONL/CSV")
    parser.add_argument("samples", nargs="?", help="samples directory, or data.jsonl with --from-jsonl")
    parser.add_argument("--from-jsonl", action="store_true")
    parser.add_argument("--out-jsonl", default="data.jsonl")
    parser.add_argument("--out-csv", default="data.csv")
    args = parser.parse_args(argv)
    if not args.samples:
        parser.error("samples directory or data.jsonl required")
    try:
        if args.from_jsonl:
            records = normalize_rows(load_jsonl(args.samples))
        else:
            records = collect_samples(args.samples)
            if not records:
                raise ValueError("no .yaml/.yml/.json samples found")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    write_outputs(records, args.out_jsonl, args.out_csv)
    print(str(len(records)) + " records written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
