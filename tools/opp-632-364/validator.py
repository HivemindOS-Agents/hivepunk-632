#!/usr/bin/env python3
"""Import alias: re-exports opp_632_364's snapshot validator."""
from opp_632_364 import *  # noqa: F401,F403
from opp_632_364 import (  # noqa: F401
    ScanResult, check, check_file, check_snapshot, check_text, cron_problem,
    explain_problem, find_problems, is_valid_cron, lint_snapshot, main,
    problems_for, scan_dir, scan_snapshot, scan_text, validate,
    validate_aeon_yml, validate_files, validate_skill_file,
    validate_snapshot, validate_text,
)
