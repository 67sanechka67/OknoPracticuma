"""CLI: python -m room_window INPUT --out DIRECTORY."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from .planner import ScheduleError, plan, read_schedule
from .report import html_report


def main():
    parser = argparse.ArgumentParser(description="Найти свободные аудитории для практикума.")
    parser.add_argument("input", type=Path, help="расписание на день в формате JSON")
    parser.add_argument("--out", type=Path, default=Path("build"), help="папка для двух файлов отчёта")
    args = parser.parse_args()
    try:
        raw = args.input.read_bytes()
        schedule = read_schedule(json.loads(raw.decode("utf-8")))
        result = plan(schedule)
        result["input_sha256"] = hashlib.sha256(raw).hexdigest()
        doc = html_report(result)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "windows.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (args.out / "report.html").write_text(doc, encoding="utf-8")
    except (OSError, UnicodeError, json.JSONDecodeError, ScheduleError) as error:
        print(f"Ошибка при обработке {args.input}: {error}", file=sys.stderr)
        return 2
    print(f'{result["date"]} · найдено окон: {len(result["windows"])}')
    print(f'Результат: {args.out / "report.html"} и {args.out / "windows.json"}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
