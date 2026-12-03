"""Preserve the original CLI usage and execution failure statuses."""
import logging
import sys


def usage_error(message: str) -> None:
    """Report invalid combinations of parsed arguments and exit with status 2."""
    logging.getLogger(__name__).error("%s", message)
    raise SystemExit(2)


def exit_with_message(status: int, message: str) -> None:
    """Emit a diagnostic and terminate with the requested process status."""
    print(message, file=sys.stderr, end="")
    raise SystemExit(status)
