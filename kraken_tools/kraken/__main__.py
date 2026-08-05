"""Allow ``python -m kraken`` to launch the application."""

import sys

from kraken.main import main

if __name__ == "__main__":
    sys.exit(main())
