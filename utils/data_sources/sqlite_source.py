"""Database test-data source (SQLite): one table == one dataset.

The database file is (re)built automatically from ``test_data/seed.sql`` when
it does not exist, so no database server or binary file is needed in Git.
Swapping to MySQL/PostgreSQL only requires another class implementing
:class:`DataSource` with the same ``get_all`` method.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from utils.logger import get_logger

from .base import DataNotFoundError, DataSource

log = get_logger("data.sqlite")


class SQLiteDataSource(DataSource):
    name = "sqlite"

    def __init__(self, db_path: Path, seed_file: Path | None = None) -> None:
        self.db_path = Path(db_path)
        self.seed_file = Path(seed_file) if seed_file else None
        if not self.db_path.exists():
            self.rebuild()
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row

    def rebuild(self) -> None:
        """Create the DB file from the SQL seed script."""
        if not self.seed_file or not self.seed_file.exists():
            raise FileNotFoundError(f"SQLite seed file not found: {self.seed_file}")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(self.seed_file.read_text(encoding="utf-8"))
        log.info("Built SQLite database %s from %s", self.db_path.name, self.seed_file.name)

    def _tables(self) -> set[str]:
        rows = self._conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        return {row["name"] for row in rows}

    def get_all(self, dataset: str) -> list[dict[str, str]]:
        # Table names cannot be bound as SQL parameters, so whitelist them instead.
        if dataset not in self._tables():
            raise DataNotFoundError(f"[sqlite] Table '{dataset}' not found. Tables: {sorted(self._tables())}")
        rows = self._conn.execute(f'SELECT * FROM "{dataset}"').fetchall()
        log.info("Loaded %d record(s) from table '%s'", len(rows), dataset)
        return [self.normalise(dict(row)) for row in rows]

    def get(self, dataset: str, key: str) -> dict[str, str]:
        if dataset not in self._tables():
            raise DataNotFoundError(f"[sqlite] Table '{dataset}' not found.")
        row = self._conn.execute(f'SELECT * FROM "{dataset}" WHERE key = ?', (key,)).fetchone()
        if row is None:
            raise DataNotFoundError(f"[sqlite] No record with key '{key}' in table '{dataset}'")
        return self.normalise(dict(row))

    def close(self) -> None:
        self._conn.close()
