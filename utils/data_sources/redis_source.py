"""Redis test-data source.

Storage layout (one Redis *hash* per record):

    <dataset>:<key>   -> HASH   {field: value, ...}
    <dataset>:keys    -> SET    {key1, key2, ...}   (index of the dataset)

e.g. ``users:standard`` -> {username: standard_user, password: secret_sauce, ...}
"""
from __future__ import annotations

import json
from pathlib import Path

from utils.logger import get_logger

from .base import DataNotFoundError, DataSource, DataSourceUnavailableError

log = get_logger("data.redis")


class RedisDataSource(DataSource):
    name = "redis"

    def __init__(self, host: str, port: int, db: int = 0,
                 seed_file: Path | None = None, auto_seed: bool = True) -> None:
        try:
            import redis  # imported lazily so the framework works without Redis installed
        except ImportError as exc:  # pragma: no cover
            raise DataSourceUnavailableError("The 'redis' package is not installed") from exc

        self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True,
                                  socket_connect_timeout=2, socket_timeout=2)
        self.seed_file = Path(seed_file) if seed_file else None
        self.auto_seed = auto_seed
        self._address = f"{host}:{port}/{db}"
        self._seeded_checked = False

    # ------------------------------------------------------------------ helpers
    def is_available(self) -> bool:
        try:
            return bool(self.client.ping())
        except Exception:  # noqa: BLE001 - any connection problem means "unavailable"
            return False

    def _ensure_ready(self, dataset: str) -> None:
        if not self.is_available():
            raise DataSourceUnavailableError(f"Redis server not reachable at {self._address}")
        if self.auto_seed and not self._seeded_checked:
            self._seeded_checked = True
            if not self.client.exists(f"{dataset}:keys"):
                log.info("Redis dataset '%s' missing - auto-seeding from %s", dataset, self.seed_file)
                self.seed()

    def seed(self, flush: bool = False) -> int:
        """Load ``master_data.json`` into Redis. Returns the number of records written."""
        if not self.seed_file or not self.seed_file.exists():
            raise FileNotFoundError(f"Redis seed file not found: {self.seed_file}")
        data: dict[str, list[dict]] = json.loads(self.seed_file.read_text(encoding="utf-8"))
        if flush:
            self.client.flushdb()
        count = 0
        pipe = self.client.pipeline()
        for dataset, records in data.items():
            pipe.delete(f"{dataset}:keys")
            for record in records:
                record = self.normalise(record)
                pipe.hset(f"{dataset}:{record['key']}", mapping=record)
                pipe.sadd(f"{dataset}:keys", record["key"])
                count += 1
        pipe.execute()
        log.info("Seeded %d record(s) into Redis %s", count, self._address)
        return count

    # --------------------------------------------------------------- interface
    def get_all(self, dataset: str) -> list[dict[str, str]]:
        self._ensure_ready(dataset)
        keys = sorted(self.client.smembers(f"{dataset}:keys"))
        if not keys:
            raise DataNotFoundError(f"[redis] Dataset '{dataset}' is empty or missing")
        return [self.get(dataset, key) for key in keys]

    def get(self, dataset: str, key: str) -> dict[str, str]:
        self._ensure_ready(dataset)
        record = self.client.hgetall(f"{dataset}:{key}")
        if not record:
            raise DataNotFoundError(f"[redis] No record '{dataset}:{key}'")
        log.info("Loaded record '%s:%s' from Redis", dataset, key)
        return record

    def close(self) -> None:
        try:
            self.client.close()
        except Exception:  # noqa: BLE001
            pass
