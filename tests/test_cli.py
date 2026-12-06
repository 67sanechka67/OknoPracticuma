import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class TableRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row = None
        self.cell = None
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self.cell is not None:
            self.row.append("".join(self.cell))
            self.cell = None
        elif tag == "tr":
            self.rows.append(self.row)
            self.row = None


class CliTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "day.json"
        self.output = Path(folder.name) / "result"
        self.data = json.loads((ROOT / "data/workshop.json").read_text(encoding="utf-8"))

    def run_cli(self):
        return subprocess.run(
            [sys.executable, "-m", "room_window", str(self.source), "--out", str(self.output)],
            cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
        )

    def save_input(self):
        self.source.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")

    def test_cli_writes_both_formats_with_identical_rows_and_input_hash(self):
        self.data["rooms"][1]["name"] = "Спектр <A&B>"
        self.save_input()
        run = self.run_cli()
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads((self.output / "windows.json").read_text(encoding="utf-8"))
        self.assertEqual(result["input_sha256"], hashlib.sha256(self.source.read_bytes()).hexdigest())
        html = (self.output / "report.html").read_text(encoding="utf-8")
        self.assertIn("Спектр &lt;A&amp;B&gt;", html)
        self.assertNotIn("Спектр <A&B>", html)
        table = TableRows()
        table.feed(html)
        self.assertEqual(len(result["windows"]), 6)
        self.assertEqual(table.rows[1:], [
            [w["room"], str(w["seats"]), f'{w["start"]}–{w["end"]}', str(w["minutes"]), w["latest_start"]]
            for w in result["windows"]
        ])

    def test_no_room_is_a_successful_empty_report(self):
        self.data["request"]["group"] = 999
        self.save_input()
        run = self.run_cli()
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads((self.output / "windows.json").read_text(encoding="utf-8"))
        self.assertIsNone(result["recommendation"])
        self.assertEqual(result["windows"], [])
        self.assertIn("Нет аудиторий", (self.output / "report.html").read_text(encoding="utf-8"))

    def test_invalid_booking_fails_with_location_and_no_report(self):
        self.data["rooms"][2]["bookings"][0] = ["12:00", "11:00"]
        self.save_input()
        run = self.run_cli()
        self.assertEqual(run.returncode, 2)
        self.assertIn("rooms[2].bookings[0]", run.stderr)
        self.assertFalse(self.output.exists())

    def test_broken_json_has_line_and_column(self):
        self.source.write_text("{", encoding="utf-8")
        run = self.run_cli()
        self.assertEqual(run.returncode, 2)
        self.assertIn("line 1 column 2", run.stderr)
