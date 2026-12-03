"""Consistent severity logging and transient CLI progress output.

Permanent messages use newline-terminated logging. Transient progress is padded
and terminated with a carriage return, so it works in terminals and GeoFramework
without ANSI terminal control sequences.
"""

from __future__ import annotations

import logging
import sys
from typing import TextIO


class SeverityFormatter(logging.Formatter):
    """Format each nonempty line with a consistent severity prefix."""

    PREFIXES = {
        logging.DEBUG: "DEBUG",
        logging.INFO: "",
        logging.WARNING: "⚠️ WARNING",
        logging.ERROR: "❌ ERROR",
        logging.CRITICAL: "❌ CRITICAL",
    }

    def format(self, record: logging.LogRecord) -> str:
        # Format only the message body with prefixes
        record_copy = logging.makeLogRecord(record.__dict__)
        record_copy.exc_info = None
        record_copy.exc_text = None
        record_copy.stack_info = None

        message = super().format(record_copy)
        prefix = self.PREFIXES.get(record.levelno, record.levelname)

        if prefix:
            continuation = prefix.split(" ", 1)[0]
            first = True
            formatted = []
            for line in message.split("\n"):
                if not line.strip():
                    formatted.append(line)
                    continue
                formatted.append(f"{prefix if first else continuation} {line}")
                first = False
            message = "\n".join(formatted)

        # Append standard un-mangled traceback if present
        if record.exc_info and not record.exc_text:
            record.exc_text = self.formatException(record.exc_info)
        if record.exc_text:
            message = message.rstrip("\n") + "\n" + record.exc_text
        if record.stack_info:
            message = message.rstrip("\n") + "\n" + self.formatStack(record.stack_info)

        return message


class _ProgressStreamHandler(logging.StreamHandler):
    """Synchronize permanent log records with transient progress output."""

    def __init__(self, stream: TextIO):
        super().__init__(stream)
        self.progress_width = 0

    def clear_progress(self) -> None:
        """Erase the current transient line without ANSI escape codes.

        Call only while holding the handler lock.
        """
        if self.progress_width:
            self.stream.write(" " * self.progress_width + "\r")
            self.flush()
            self.progress_width = 0

    def emit(self, record: logging.LogRecord) -> None:
        """Clear transient output before emitting a permanent log record."""
        try:
            self.clear_progress()
            super().emit(record)
        except Exception:
            self.handleError(record)


class ProgressWriter:
    """Write padded carriage-return progress through the configured log stream.

    Create an instance after calling :func:`configure_logging`. The writer uses
    the same stream and lock as permanent logs, preventing interleaved writes
    from background monitoring threads.

    Args:
        handler: Optional progress-aware handler, primarily for testing.

    Raises:
        RuntimeError: If logging has not been configured with this module.
    """

    def __init__(self, handler: _ProgressStreamHandler | None = None):
        if handler is None:
            handler = next(
                (h for h in logging.getLogger().handlers
                 if isinstance(h, _ProgressStreamHandler)), None
            )
        if handler is None:
            raise RuntimeError("Call configure_logging() before creating ProgressWriter")
        self._handler = handler

    def write(self, message: str) -> None:
        """Replace the transient line, padding to erase previous characters.

        Args:
            message: Single-line, human-readable progress text.

        Raises:
            ValueError: If the message contains a line terminator.
        """
        if any(char in message for char in ("\r", "\n")):
            raise ValueError("Progress messages must contain a single line")
        handler = self._handler
        handler.acquire()
        try:
            handler.stream.write(message.ljust(handler.progress_width) + "\r")
            handler.flush()
            handler.progress_width = len(message)
        finally:
            handler.release()

    def finish(self) -> None:
        """Clear any remaining transient text before subsequent output."""
        handler = self._handler
        handler.acquire()
        try:
            handler.clear_progress()
        finally:
            handler.release()


def configure_logging(*, verbose: bool = False, stream: TextIO | None = None) -> None:
    """Configure root severity logging and progress to share one output stream.

    Replaces existing root handlers so repeated configuration does not
    duplicate output. Call once from the CLI entry point, not library code.

    Args:
        verbose: Enable DEBUG logging when true; otherwise INFO and above.
        stream: Optional output stream; defaults to standard error.
    """
    handler = _ProgressStreamHandler(stream if stream is not None else sys.stderr)
    handler.setFormatter(SeverityFormatter("%(message)s"))
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        handlers=[handler],
        force=True,
    )
