"""Custom logging for notion-sdk-py."""

import logging
import sys
from logging import Logger


def make_console_logger() -> Logger:
    """Return an independent logger with a single handler writing to stdout.

    Each call returns a separate logger instance that does not propagate records
    to root handlers, so handlers and log levels set on one client do not affect
    other clients or the package-wide logger.
    """
    logger = logging.Logger(__package__, level=logging.WARNING)
    logger.propagate = False
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(logging.BASIC_FORMAT)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger
