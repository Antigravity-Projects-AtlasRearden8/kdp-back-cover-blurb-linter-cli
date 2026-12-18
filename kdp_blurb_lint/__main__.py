"""Entry point for `python -m kdp_blurb_lint`."""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
