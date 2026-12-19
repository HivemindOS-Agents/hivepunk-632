#!/usr/bin/env python3
"""Self-test: run with no arguments, no network. Exits 0 only if all pass."""
import subprocess, sys, tempfile
from pathlib import Path
from frontmatter_lint import check_text

HERE = Path(__file__).parent

VALID = [
    "---\ntitle: Hello\ntags: [news]\n---\n# Body\n",
    "---\ntitle: Hello\n...\nBody\n",
    "# No frontmatter\n---\nnot a closer problem\n",
    "",
    "---\n---\nEmpty frontmatter, closed.\n",
    "\ufeff---\ntitle: BOM\n---\r\nBody\r\n",
    "---  \ntitle: trailing spaces\n---  \nBody\n",
]
INVALID = [
    "---\ntitle: Hello\ntags: [news]\n# Heading\nBody only.\n",
    "---\ntitle: Alone\n",
    "---\ntitle: No closer\n----\nfour dashes do not close\n",
    "---\ntitle: No closer\n--\n",
]

def main():
    failures = []
    for i, text in enumerate(VALID):
        if check_text(text) != []:
            failures.append(f"valid[{i}] flagged: {check_text(text)}")
    for i, text in enumerate(INVALID):
        issues = check_text(text)
        if len(issues) != 1 or issues[0][0] != 1 or "not closed" not in issues[0][1]:
            failures.append(f"invalid[{i}] not flagged correctly: {issues}")
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.md"; good.write_text(VALID[0], encoding="utf-8")
        bad = Path(td) / "bad.md"; bad.write_text(INVALID[0], encoding="utf-8")
        r_ok = subprocess.run([sys.executable, str(HERE / "frontmatter_lint.py"), str(good)], capture_output=True, text=True)
        r_bad = subprocess.run([sys.executable, str(HERE / "frontmatter_lint.py"), str(bad)], capture_output=True, text=True)
        if r_ok.returncode != 0: failures.append(f"CLI good exit {r_ok.returncode}: {r_ok.stdout} {r_ok.stderr}")
        if r_bad.returncode != 1 or "not closed" not in r_bad.stdout: failures.append(f"CLI bad exit/stdout: {r_bad.returncode} {r_bad.stdout}")
        r_missing = subprocess.run([sys.executable, str(HERE / "frontmatter_lint.py"), str(Path(td)/"nope.md")], capture_output=True, text=True)
        if r_missing.returncode != 2: failures.append(f"CLI missing exit {r_missing.returncode}")
    if failures:
        print("FAIL"); [print(f"- {f}") for f in failures]; return 1
    print(f"PASS: {len(VALID)} valid + {len(INVALID)} invalid fixtures, CLI ok/bad/missing")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
