import argparse
import math
import time


class CommandArgumentParser(argparse.ArgumentParser):
    """Report argument errors with an ERROR prefix and usage information."""

    def error(self, message: str) -> None:
        self.exit(
            2,
            f"ERROR: {self.prog}: {message}\n"
            f"{self.format_usage()}"
        )


SECONDS_PER_MINUTE = 60
MINUTES_PER_HOUR = 60
RATE_SMOOTHING_SECONDS = 30.0
ETA_WARMUP_SECONDS = 5.0


def format_duration(seconds: float) -> str:
    """Format a duration as seconds, minutes and seconds, or hours, minutes and seconds.

    Args:
        seconds: Duration in seconds, rounded to the nearest whole second.

    Returns:
        Compact, human-readable duration (e.g. 1h 12m 47s).
    """
    minutes, seconds = divmod(max(0, round(seconds)), SECONDS_PER_MINUTE)
    hours, minutes = divmod(minutes, MINUTES_PER_HOUR)
    if hours:
        return f"{hours}h {minutes:02d}m {seconds:02d}s"
    if minutes:
        return f"{minutes}m {seconds:02d}s"
    return f"{seconds}s"


class ProgressReporter:
    """Report actual progress with a time-weighted EMA of interval throughput.

    Rate samples use the count and time differences between reports. The
    first sample covers the warmup period; later samples gradually replace
    older observations. ETA uses the same smoothed rate as the display.
    """

    def __init__(self, label: str, total: int | None = None, interval: float = 1.0):
        """Initialize a progress reporter.

        Args:
            label: Human-readable stage name.
            total: Total feature count, or None if unknown.
            interval: Minimum seconds between progress reports.
        """
        self.label = label
        self.total = total
        self.interval = interval
        self.started = time.monotonic()
        self.last = self.started - interval
        self.current = 0
        self.smoothed_rate: float | None = None
        self.rate_updated_at = self.started
        self.previous_current = 0
        self.detail = ""
        print(f"{label}: starting ({total:,} features)" if total is not None
              else f"{label}: starting", flush=True)

    def update(self, current: int | None = None, detail: str = "", *, force: bool = False) -> None:
        """Record progress and emit a report when due.

        Args:
            current: Cumulative processed count, or None to retain it.
            detail: Optional status detail.
            force: Bypass the reporting interval.
        """
        if current is not None:
            self.current = current
        if detail:
            self.detail = detail
        now = time.monotonic()
        if not force and now - self.last < self.interval:
            return
        elapsed = max(0.001, now - self.started)
        if self.total is not None:
            pct = 100.0 * self.current / self.total if self.total else 100.0
            sample_elapsed = now - self.rate_updated_at
            if elapsed >= ETA_WARMUP_SECONDS and sample_elapsed > 0:
                observed_rate = max(0, self.current - self.previous_current) / sample_elapsed
                if self.smoothed_rate is None:
                    self.smoothed_rate = observed_rate
                else:
                    # Smooth interval throughput, not the cumulative average.
                    weight = -math.expm1(-sample_elapsed / RATE_SMOOTHING_SECONDS)
                    self.smoothed_rate += weight * (observed_rate - self.smoothed_rate)
                self.rate_updated_at = now
                self.previous_current = self.current
            rate = (self.smoothed_rate if self.smoothed_rate is not None
                    else self.current / elapsed)
            remaining = (max(0, self.total - self.current) / self.smoothed_rate
                         if self.smoothed_rate else None)
            eta = ("0s" if self.current >= self.total else
                   format_duration(remaining) if remaining is not None else "unknown")
            status = (f"{self.current:,}/{self.total:,} ({pct:.1f}%), "
                      f"{rate:,.0f}/s, ETA: {eta}")
        else:
            status = f"elapsed {format_duration(elapsed)}"
        suffix = f", {self.detail}" if self.detail else ""
        print(f"{self.label}: {status}{suffix}\r", end="", flush=True)
        self.last = now

    def finish(self, detail: str = "") -> None:
        """Emit the final progress report and actual elapsed duration."""
        self.update(self.current, detail, force=True)
        # A newline terminates the progress update and records a final summary.
        print(f"{self.label}: complete in {format_duration(time.monotonic() - self.started)}"
              + (f" ({detail})" if detail else ""), flush=True)

