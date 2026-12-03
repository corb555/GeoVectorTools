import argparse


class CommandArgumentParser(argparse.ArgumentParser):
    """Report argument errors with an ERROR prefix and usage information."""

    def error(self, message: str) -> None:
        self.exit(
            2,
            f"ERROR: {self.prog}: {message}\n"
            f"{self.format_usage()}"
        )