#!/usr/bin/env python3
"""Importable alias for the offline snapshot validator.

Stdlib-only and offline: no network calls. This module re-exports
validate_snapshot and related helpers from opp_632_364 so callers
can import opp_check instead of opp_632_364.
"""
import sys as _sys
from pathlib import Path as _Path

_HERE = str(_Path(__file__).resolve().parent)
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)

from opp_632_364 import (  # noqa: E402,F401
    ScanResult,
    check,
    check_snapshot,
    check_text,
    cron_problem,
    explain_problem,
    find_problems,
    is_valid_cron,
    lint_snapshot,
    main,
    problems_for,
    scan_dir,
    scan_text,
    validate,
    validate_aeon_yml,
    validate_skill_file,
    validate_snapshot,
    validate_text,
)

__all__ = [
    "validate_snapshot",
    "validate",
    "check",
    "check_snapshot",
    "lint_snapshot",
    "find_problems",
    "problems_for",
    "validate_aeon_yml",
    "validate_skill_file",
    "is_valid_cron",
    "check_text",
    "scan_text",
    "validate_text",
    "cron_problem",
    "explain_problem",
    "scan_dir",
    "ScanResult",
    "main",
]

if __name__ == "__main__":
    _sys.exit(main())
