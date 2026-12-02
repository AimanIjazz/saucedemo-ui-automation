"""Small logging helper shared by pages, steps and data sources."""
from __future__ import annotations

import io
import logging

LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
ROOT_LOGGER_NAME = "uiauto"


def get_logger(name: str) -> logging.Logger:
    """Return a child of the framework root logger (``uiauto.<name>``)."""
    root = logging.getLogger(ROOT_LOGGER_NAME)
    if not root.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        root.addHandler(handler)
        root.setLevel(logging.INFO)
        root.propagate = False
    return root.getChild(name)


class ScenarioLogCapture:
    """Collects all framework log lines of one scenario so they can be
    attached to the Allure report."""

    def __init__(self) -> None:
        self._buffer = io.StringIO()
        self._handler = logging.StreamHandler(self._buffer)
        self._handler.setFormatter(logging.Formatter(LOG_FORMAT))

    def start(self) -> None:
        get_logger("capture")  # make sure the root logger is configured
        logging.getLogger(ROOT_LOGGER_NAME).addHandler(self._handler)

    def stop(self) -> str:
        logging.getLogger(ROOT_LOGGER_NAME).removeHandler(self._handler)
        return self._buffer.getvalue()
