#!/usr/bin/env python3
"""Import/CLI alias: re-exports opp_632_364's snapshot validator."""
import sys
from opp_632_364 import *  # noqa: F401,F403
from opp_632_364 import main, validate_snapshot

if __name__ == "__main__":
    sys.exit(main())
