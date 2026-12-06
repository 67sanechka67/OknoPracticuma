import json
from pathlib import Path
import unittest

from room_window.planner import ScheduleError, free_windows, plan, read_schedule


DATA = Path(__file__).resolve().parents[1] / "data/workshop.json"


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_reference_timetable_gives_all_six_windows_and_latest_starts(self):
        result = plan(read_schedule(self.data))
        self.assertEqual((result["rooms_eligible"], result["rooms_total"]), (3, 5))
        self.assertEqual(
            [(w["room"], w["start"], w["end"], w["latest_start"]) for w in result["windows"]],
            [("Спектр", "09:30", "10:45", "09:30"), ("Атлас", "09:30", "11:00", "09:45"),
             ("Орбита", "11:00", "12:45", "11:30"), ("Спектр", "12:30", "14:00", "12:45"),
             ("Атлас", "14:30", "17:00", "15:45"), ("Орбита", "14:30", "16:00", "14:45")],
        )
        self.assertEqual(result["recommendation"], {"room": "Спектр", "start": "09:30", "end": "10:45"})

    def test_nested_touching_and_out_of_bounds_bookings(self):
        busy = [(34, 37), (5, 20), (17, 18), (20, 23), (36, 80)]
        self.assertEqual(list(free_windows(10, 50, busy, 11)), [(23, 34)])

    def test_one_minute_short_is_unusable(self):
        self.assertEqual(list(free_windows(0, 60, [], 61)), [])

    def test_closed_room_during_entire_search(self):
        self.data["request"]["between"] = ["00:00", "08:00"]
        result = plan(read_schedule(self.data))
        self.assertEqual(result["rooms_eligible"], 3)
        self.assertEqual(result["windows"], [])
        self.assertIsNone(result["recommendation"])

    def test_midnight_and_late_start_of_last_class(self):
        self.data["request"].update(between=["00:00", "24:00"], duration=1)
        self.data["rooms"] = [dict(self.data["rooms"][0], open=["23:58", "24:00"], bookings=[])]
        result = plan(read_schedule(self.data))
        self.assertEqual(result["windows"][0]["latest_start"], "23:59")
        self.assertEqual(result["recommendation"]["end"], "23:59")

    def test_tied_earliest_start_prefers_lower_capacity_then_name(self):
        room = dict(self.data["rooms"][0], bookings=[])
        self.data["rooms"] = [dict(room, name="В", seats=30), dict(room, name="Б"), dict(room, name="А")]
        self.assertEqual(plan(read_schedule(self.data))["recommendation"]["room"], "А")

    def test_each_quality_filter_can_exclude_a_room(self):
        for room in self.data["rooms"][-2:]:
            with self.subTest(room=room["name"]):
                self.data["rooms"] = [room]
                self.assertEqual(plan(read_schedule(self.data))["rooms_eligible"], 0)

    def test_bad_input_reports_field_and_reason(self):
        req = self.data["request"]
        for field, value, message in [
            ("group", True, "целое"), ("duration", 0, "нуля"), ("duration", 1441, "1440"),
            ("between", ["12:00", "12:00"], "позже"), ("between", ["09:00", "24:01"], "ЧЧ:ММ"),
            ("equipment", "проектор", "список"),
        ]:
            with self.subTest(field=field, value=value):
                self.data["request"] = dict(req, **{field: value})
                with self.assertRaisesRegex(ScheduleError, rf"request\.{field}.*{message}"):
                    read_schedule(self.data)

    def test_unknown_room_field(self):
        self.data["rooms"][0]["seat"] = 20
        with self.assertRaisesRegex(ScheduleError, r"rooms\[0\].*seat"):
            read_schedule(self.data)

    def test_duplicate_room_name(self):
        self.data["rooms"][1]["name"] = self.data["rooms"][0]["name"]
        with self.assertRaisesRegex(ScheduleError, r"rooms\[1\].name.*повторяется"):
            read_schedule(self.data)

    def test_invalid_calendar_date(self):
        self.data["date"] = "2026-02-29"
        with self.assertRaisesRegex(ScheduleError, "date"):
            read_schedule(self.data)
