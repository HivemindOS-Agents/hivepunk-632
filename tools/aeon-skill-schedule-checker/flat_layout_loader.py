#!/usr/bin/env python3
"""Flat-or-nested skill file loader (stdlib only, no network).

Resolves a skill name in an aeonfun/aeon-style checkout or a
synthetic fixture that uses any of three layouts:

    skills/<name>/SKILL.md    nested
    <name>/SKILL.md           one-folder
    skill-<name>.md           flat (committable, short path)

Skill names are letters, digits, dots and dashes only. This
module is imported by aeon_skill_schedule_checker.py as
find_skill (with a local fallback in the checker if the import
fails), and self_test.py imports it directly.

It publishes, posts and uploads nothing, and it reads only
local files. Standalone CLI runs are UNTESTED until the owner
runs them; host self-test data in the inputs covers this
module via self_test.py for the current version (see GOAL.md).

Usage:

    python3 flat_layout_loader.py <checkout-or-fixture-root>

That prints the skill names discovered under the root, the layout
matched for each, and the file used. Exit 0 on a directory, 1 if
the root is not a directory, 2 on usage error.
"""
import re
import sys
from pathlib import Path

SKILL_FILE = "SKILL.md"
FLAT_PREFIX = "skill-"
FLAT_SUFFIX = ".md"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-]*$")


def valid_name(name):
    """True if name is letters/digits/dots/dashes and non-empty."""
    return bool(isinstance(name, str) and NAME_RE.match(name))


def candidates(root, name):
    """Paths to try for name, nested first, flat last."""
    root = Path(root)
    if not valid_name(name):
        return []
    return [
        root / "skills" / name / SKILL_FILE,
        root / name / SKILL_FILE,
        root / (FLAT_PREFIX + name + FLAT_SUFFIX),
    ]


def find_skill(root, name):
    """First existing candidate path for name, or None."""
    for path in candidates(root, name):
        if path.is_file():
            return path
    return None


def layout_of(path, root):
    """'nested', 'one-folder', 'flat' or 'unknown' for path."""
    try:
        parts = Path(path).resolve().relative_to(Path(root).resolve()).parts
    except ValueError:
        return "unknown"
    if len(parts) == 3 and parts[0] == "skills" and parts[2] == SKILL_FILE:
        return "nested"
    if len(parts) == 2 and parts[1] == SKILL_FILE:
        return "one-folder"
    if (len(parts) == 1 and parts[0].startswith(FLAT_PREFIX)
            and parts[0].endswith(FLAT_SUFFIX)):
        return "flat"
    return "unknown"


def read_skill(root, name):
    """(path, layout, text) for name; (None, None, None) if absent."""
    path = find_skill(root, name)
    if path is None:
        return None, None, None
    text = path.read_text(encoding="utf-8", errors="replace")
    return path, layout_of(path, root), text


def discover(root):
    """Sorted unique skill names found under root, any layout."""
    root = Path(root)
    found = []
    for path in sorted(root.glob(FLAT_PREFIX + "*" + FLAT_SUFFIX)):
        if path.is_file():
            found.append(path.name[len(FLAT_PREFIX):-len(FLAT_SUFFIX)])
    if (root / "skills").is_dir():
        for path in sorted((root / "skills").glob("*/" + SKILL_FILE)):
            found.append(path.parent.name)
    for path in sorted(root.glob("*")):
        if path.is_dir() and (path / SKILL_FILE).is_file():
            found.append(path.name)
    names, seen = [], set()
    for name in found:
        if name not in seen and valid_name(name):
            seen.add(name)
            names.append(name)
    return names


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python3 flat_layout_loader.py <checkout-or-fixture>")
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("not a directory: %s" % root)
        return 1
    names = discover(root)
    print("flat_layout_loader: %d skill(s) discovered in %s"
          % (len(names), root))
    for name in names:
        path, layout, _ = read_skill(root, name)
        print("  %s [%s] -> %s" % (name, layout, path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
