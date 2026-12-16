#!/usr/bin/env python3
"""Re-export of regex_grep so `import grep` works. See regex_grep.py."""
from regex_grep import *  # noqa: F401,F403
from regex_grep import (compile_pattern, normalize_pattern, find_matches, grep,
                        grep_text, search, search_text, finditer, count_matches,
                        match_count, grep_file, grep_lines, Match, GrepResult, main)
if __name__ == "__main__":
    import sys
    sys.exit(main())
