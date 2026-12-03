#!/usr/bin/env python3
"""Verify a local aeonfun/aeon checkout is at the pinned commit.

Stdlib only, no network, publishes nothing. Run alone:

    python3 check_real_checkout.py <checkout-path>

Checks, failing clearly (exit 1; exit 2 on usage) if any fail:
- <checkout-path> exists and is a directory;
- its git HEAD is the pinned commit
  43516abfa6ed578c3ff40f740b7279f3a0bd7823, read via
  `git -C <path> rev-parse HEAD` when git is available, else
  by resolving .git/HEAD (and packed-refs) directly;
- skills/ exists and is a directory;
- aeon.yml exists and is a file.

Exit 0 and an `ok:` line only when every check holds. This file
does not verify skill/schedule contents; use
 aeon_skill_schedule_checker.py on the same checkout for that.
UNTESTED until run against a real pinned checkout.
"""
import subprocess
import sys
from pathlib import Path

PINNED = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"


def _head_from_git(path):
    """Return (head, problem); head is None when git cannot say."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "HEAD"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, timeout=30)
    except FileNotFoundError:
        return None, None  # git unavailable: use .git fallback
    except Exception as exc:
        return None, "git rev-parse failed: %r" % (exc,)
    head = (proc.stdout or "").strip()
    if proc.returncode != 0 or not head:
        return None, None  # not a git checkout / unreadable: fallback
    return head, None


def _head_from_dotgit(path):
    """Resolve .git/HEAD without git; return (head, problem)."""
    git_dir = path / ".git"
    if not git_dir.exists():
        return None, "no .git directory: cannot verify HEAD"
    if git_dir.is_file():  # worktree/submodule pointer file
        return None, ".git is a file (worktree/submodule): cannot verify HEAD without git"
    head_file = git_dir / "HEAD"
    if not head_file.is_file():
        return None, ".git/HEAD missing: cannot verify HEAD"
    head = head_file.read_text(encoding="utf-8", errors="replace").strip()
    if not head.startswith("ref:"):
        return head or None, None if head else "empty .git/HEAD: cannot verify HEAD"
    ref = head[4:].strip()
    ref_file = git_dir / ref
    if ref_file.is_file():
        value = ref_file.read_text(encoding="utf-8", errors="replace").strip()
        return value or None, None if value else "empty ref %s: cannot verify HEAD" % ref
    packed = git_dir / "packed-refs"
    if packed.is_file():
        for line in packed.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.strip().split(None, 1)
            if len(parts) == 2 and parts[1] == ref:
                return parts[0], None
    return None, "ref %s not found in .git: cannot verify HEAD" % ref


def checkout_head(path):
    """Return (head, problem); head is the pinned-checkout HEAD."""
    head, problem = _head_from_git(path)
    if problem is not None:
        return None, problem
    if head is not None:
        return head, None
    return _head_from_dotgit(path)


def check_checkout(checkout):
    """Return a list of problems; empty means the pinned checkout."""
    problems = []
    path = Path(checkout)
    if not path.exists():
        return ["checkout path does not exist: %s" % checkout]
    if not path.is_dir():
        return ["checkout path is not a directory: %s" % checkout]
    head, problem = checkout_head(path)
    if problem is not None:
        problems.append("commit: " + problem)
    elif head is None:
        problems.append("commit: cannot verify HEAD")
    elif head != PINNED:
        problems.append("commit: HEAD %s != pinned %s" % (head, PINNED))
    skills = path / "skills"
    if not skills.exists():
        problems.append("skills/ missing: %s" % skills)
    elif not skills.is_dir():
        problems.append("skills/ is not a directory: %s" % skills)
    aeon_yml = path / "aeon.yml"
    if not aeon_yml.exists():
        problems.append("aeon.yml missing: %s" % aeon_yml)
    elif not aeon_yml.is_file():
        problems.append("aeon.yml is not a file: %s" % aeon_yml)
    return problems


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python3 check_real_checkout.py <checkout-path>")
        return 2
    problems = check_checkout(args[0])
    for problem in problems:
        print("FAIL " + problem)
    if not problems:
        print("ok: %s is at pinned commit %s with skills/ and aeon.yml" % (args[0], PINNED))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
