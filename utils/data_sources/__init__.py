"""Test-data layer.

``DataManager`` is a small factory/registry: steps ask for a source by name
(``excel``, ``sqlite``/``database``/``db``, ``redis``) and receive an object that
implements :class:`DataSource`. New sources (CSV, JSON, API, MySQL ...) are
added by writing one class and registering it in ``_BUILDERS``.
"""
from __future__ import annotations

from typing import Callable

from utils.config import Settings

from .base import (DataNotFoundError, DataSource, DataSourceError,
                   DataSourceUnavailableError)
from .excel_source import ExcelDataSource
from .redis_source import RedisDataSource
from .sqlite_source import SQLiteDataSource

__all__ = [
    "DataManager", "DataSource", "DataSourceError", "DataNotFoundError",
    "DataSourceUnavailableError", "ExcelDataSource", "SQLiteDataSource", "RedisDataSource",
]

_ALIASES = {"database": "sqlite", "db": "sqlite", "xlsx": "excel"}

_BUILDERS: dict[str, Callable[[Settings], DataSource]] = {
    "excel": lambda s: ExcelDataSource(s.excel_path),
    "sqlite": lambda s: SQLiteDataSource(s.sqlite_path, s.sqlite_seed),
    "redis": lambda s: RedisDataSource(s.redis_host, s.redis_port, s.redis_db,
                                       seed_file=s.master_data, auto_seed=s.redis_auto_seed),
}


class DataManager:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._sources: dict[str, DataSource] = {}

    @staticmethod
    def available_names() -> list[str]:
        return sorted(set(_BUILDERS) | set(_ALIASES))

    def source(self, name: str) -> DataSource:
        key = _ALIASES.get(name.strip().lower(), name.strip().lower())
        if key not in _BUILDERS:
            raise DataSourceError(f"Unknown data source '{name}'. Available: {self.available_names()}")
        if key not in self._sources:
            self._sources[key] = _BUILDERS[key](self.settings)
        return self._sources[key]

    def get(self, source: str, dataset: str, key: str) -> dict[str, str]:
        return self.source(source).get(dataset, key)

    def get_all(self, source: str, dataset: str) -> list[dict[str, str]]:
        return self.source(source).get_all(dataset)

    def close_all(self) -> None:
        for src in self._sources.values():
            src.close()
        self._sources.clear()
