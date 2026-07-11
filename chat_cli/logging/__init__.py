"""Structured logging setup for the chat CLI."""

import logging


def setup_logging(verbose: bool = False) -> None:
    """Configure root logging for CLI runs."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
