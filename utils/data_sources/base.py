"""Common contract for every test-data source.

All sources expose the data the same way:
  * a *dataset* is a named collection of records (Excel sheet, DB table,
    Redis key prefix),
  * every record is a ``dict[str, str]`` and has a unique ``key`` column.

Because steps only talk to this interface, a scenario can switch from Excel
to a database or Redis by changing a single word in the feature file.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class DataSourceError(Exception):
    """Base error for data source problems."""


class DataNotFoundError(DataSourceError):
    """Raised when a dataset or record does not exist."""


class DataSourceUnavailableError(DataSourceError):
    """Raised when a source (e.g. a Redis server) cannot be reached."""


class DataSource(ABC):
    name: str = "base"

    @abstractmethod
    def get_all(self, dataset: str) -> list[dict[str, str]]:
        """Return every record of ``dataset``."""

    def get(self, dataset: str, key: str) -> dict[str, str]:
        """Return a single record by its ``key`` column."""
        for record in self.get_all(dataset):
            if str(record.get("key")) == str(key):
                return record
        raise DataNotFoundError(f"[{self.name}] No record with key '{key}' in dataset '{dataset}'")

    def is_available(self) -> bool:
        return True

    def close(self) -> None:  # pragma: no cover - optional override
        """Release connections/handles."""

    @staticmethod
    def normalise(record: dict) -> dict[str, str]:
        """Convert every value to ``str`` (None -> "") so all sources return identical shapes."""
        return {str(k): "" if v is None else str(v) for k, v in record.items()}
