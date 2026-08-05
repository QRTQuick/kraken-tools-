"""
Central logging configuration.

Every module logs through the ``"kraken"`` logger.  Log records are written
to the console (debug level) and to a rotating file (info level) so that
every installation and user action is recorded and can be audited later.
"""

from __future__ import annotations

import logging
import logging.handlers

from kraken import __app_name__
from kraken.config import LOG_DIR, LOG_PATH, ensure_dirs


def _build_logger() -> logging.Logger:
    ensure_dirs()
    logger = logging.getLogger("kraken")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Rotating file handler (audit trail of every action).
    try:
        fh = logging.handlers.RotatingFileHandler(
            LOG_PATH, maxBytes=2 * 1024 * 1024, backupCount=5, encoding="utf-8"
        )
        fh.setLevel(logging.INFO)
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    except OSError:
        pass  # non-fatal; console still works

    # Console handler.
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    logger.info("%s logger initialised", __app_name__)
    return logger


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the ``kraken`` namespace."""
    return logging.getLogger(f"kraken.{name}")


# Build the logger eagerly once.
LOGGER = _build_logger()
