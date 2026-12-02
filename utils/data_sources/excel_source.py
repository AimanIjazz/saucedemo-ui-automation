"""Excel test-data source: one worksheet == one dataset, first row == headers."""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from utils.logger import get_logger

from .base import DataNotFoundError, DataSource, DataSourceUnavailableError

log = get_logger("data.excel")


class ExcelDataSource(DataSource):
    name = "excel"

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self._cache: dict[str, list[dict[str, str]]] = {}

    def is_available(self) -> bool:
        return self.path.exists()

    def get_all(self, dataset: str) -> list[dict[str, str]]:
        if dataset in self._cache:
            return self._cache[dataset]
        if not self.path.exists():
            raise DataSourceUnavailableError(
                f"Excel file not found: {self.path}. Run 'python scripts/seed_data.py --excel'."
            )

        workbook = load_workbook(self.path, read_only=True, data_only=True)
        try:
            if dataset not in workbook.sheetnames:
                raise DataNotFoundError(f"[excel] Sheet '{dataset}' not found. Sheets: {workbook.sheetnames}")
            rows = list(workbook[dataset].iter_rows(values_only=True))
        finally:
            workbook.close()

        if not rows:
            return []
        headers = [str(h).strip() for h in rows[0] if h is not None]
        records = []
        for row in rows[1:]:
            if row is None or all(cell in (None, "") for cell in row):
                continue  # skip blank lines
            records.append(self.normalise(dict(zip(headers, row))))

        log.info("Loaded %d record(s) from sheet '%s' in %s", len(records), dataset, self.path.name)
        self._cache[dataset] = records
        return records
