"""Create / refresh the test data in every data source.

Usage:
    python scripts/seed_data.py --all          # Excel + SQLite + Redis
    python scripts/seed_data.py --excel        # rebuild test_data/test_data.xlsx from master_data.json
    python scripts/seed_data.py --sqlite       # rebuild test_data/test_data.db from seed.sql
    python scripts/seed_data.py --redis        # load master_data.json into Redis
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Font, PatternFill  # noqa: E402

from utils.config import load_settings  # noqa: E402
from utils.data_sources import RedisDataSource, SQLiteDataSource  # noqa: E402


def build_excel(master: Path, target: Path) -> None:
    data = json.loads(master.read_text(encoding="utf-8"))
    wb = Workbook()
    wb.remove(wb.active)
    for dataset, records in data.items():
        ws = wb.create_sheet(dataset)
        headers = list(records[0].keys())
        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="2F5597")
        for record in records:
            ws.append([record.get(h, "") for h in headers])
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = max(len(str(c.value or "")) for c in col) + 2
        ws.freeze_panes = "A2"
    target.parent.mkdir(parents=True, exist_ok=True)
    wb.save(target)
    print(f"[excel]  wrote {target.relative_to(ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--excel", action="store_true")
    parser.add_argument("--sqlite", action="store_true")
    parser.add_argument("--redis", action="store_true")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    if not any([args.excel, args.sqlite, args.redis, args.all]):
        parser.print_help()
        return 1

    settings = load_settings()
    if args.all or args.excel:
        build_excel(settings.master_data, settings.excel_path)
    if args.all or args.sqlite:
        settings.sqlite_path.unlink(missing_ok=True)
        SQLiteDataSource(settings.sqlite_path, settings.sqlite_seed).close()
        print(f"[sqlite] wrote {settings.sqlite_path.relative_to(ROOT)}")
    if args.all or args.redis:
        redis_src = RedisDataSource(settings.redis_host, settings.redis_port, settings.redis_db,
                                    seed_file=settings.master_data)
        if not redis_src.is_available():
            print(f"[redis]  server not reachable at {settings.redis_host}:{settings.redis_port} - skipped")
            return 0 if not args.redis else 2
        count = redis_src.seed()
        print(f"[redis]  seeded {count} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
