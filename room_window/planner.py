"""Validate a daily timetable and find maximal free intervals."""

from dataclasses import dataclass
from datetime import date
import re


class ScheduleError(ValueError):
    """The input cannot be interpreted as a complete daily timetable."""


def fields(obj, names, path):
    if not isinstance(obj, dict):
        raise ScheduleError(f"{path} — ожидается объект")
    missing = set(names.split()) - obj.keys()
    extra = obj.keys() - set(names.split())
    if missing:
        raise ScheduleError(f"{path} — отсутствуют поля {', '.join(sorted(missing))}")
    if extra:
        raise ScheduleError(f"{path} — неизвестные поля {', '.join(sorted(extra))}")
    return obj


def sequence(value, path):
    if not isinstance(value, list):
        raise ScheduleError(f"{path} — ожидается список")
    return value


def label(value, path):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ScheduleError(f"{path} — ожидается непустая печатная строка")
    return value.strip()


def equipment(value, path):
    return frozenset(label(item, f"{path}[{i}]") for i, item in enumerate(sequence(value, path)))


def positive(value, path):
    if type(value) is not int or value < 1:
        raise ScheduleError(f"{path} — ожидается целое число больше нуля")
    return value


def clock(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def interval(value, path):
    if not isinstance(value, list) or len(value) != 2:
        raise ScheduleError(f"{path} — ожидается пара времён [начало, конец]")
    times = []
    for part in value:
        if not isinstance(part, str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]|24:00", part):
            raise ScheduleError(f"{path} — неверное время {part!r}, ожидается ЧЧ:ММ")
        hours, minutes = part.split(":")
        times.append(int(hours) * 60 + int(minutes))
    if times[0] >= times[1]:
        raise ScheduleError(f"{path} — конец должен быть позже начала в пределах одних суток")
    return tuple(times)


@dataclass(frozen=True)
class Room:
    name: str
    seats: int
    equipment: frozenset[str]
    opening: tuple[int, int]
    bookings: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class Schedule:
    day: str
    group: int
    duration: int
    equipment: frozenset[str]
    between: tuple[int, int]
    rooms: tuple[Room, ...]


def read_schedule(data):
    fields(data, "date request rooms", "расписание")
    day = data["date"]
    try:
        if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
            raise ValueError
    except ValueError:
        raise ScheduleError("date — ожидается существующая дата ГГГГ-ММ-ДД") from None

    req = fields(data["request"], "group duration equipment between", "request")
    duration = positive(req["duration"], "request.duration")
    if duration > 1440:
        raise ScheduleError("request.duration — максимум 1440 минут")
    rooms = []
    names = set()
    for i, raw in enumerate(sequence(data["rooms"], "rooms")):
        path = f"rooms[{i}]"
        fields(raw, "name seats equipment open bookings", path)
        name = label(raw["name"], f"{path}.name")
        if name in names:
            raise ScheduleError(f"{path}.name — повторяется аудитория {name!r}")
        names.add(name)
        bookings = sequence(raw["bookings"], f"{path}.bookings")
        rooms.append(Room(
            name, positive(raw["seats"], f"{path}.seats"),
            equipment(raw["equipment"], f"{path}.equipment"), interval(raw["open"], f"{path}.open"),
            tuple(interval(b, f"{path}.bookings[{j}]") for j, b in enumerate(bookings)),
        ))
    return Schedule(day, positive(req["group"], "request.group"), duration,
                    equipment(req["equipment"], "request.equipment"),
                    interval(req["between"], "request.between"), tuple(rooms))


def free_windows(start, end, bookings, duration):
    """Yield maximal gaps that can hold the requested duration, in minute order."""
    cursor = start
    for busy_start, busy_end in sorted(bookings):
        if busy_end <= cursor:
            continue
        if busy_start >= end:
            break
        if busy_start - cursor >= duration:
            yield cursor, busy_start
        cursor = max(cursor, busy_end)
    if end - cursor >= duration:
        yield cursor, end


def plan(schedule):
    options = []
    eligible = 0
    for room in schedule.rooms:
        if room.seats < schedule.group or not schedule.equipment.issubset(room.equipment):
            continue
        eligible += 1
        start = max(room.opening[0], schedule.between[0])
        end = min(room.opening[1], schedule.between[1])
        for begin, finish in free_windows(start, end, room.bookings, schedule.duration):
            options.append((begin, room.seats, room.name, finish))
    options.sort()
    recommended = None
    if options:
        begin, _, name, _ = options[0]
        recommended = {"room": name, "start": clock(begin), "end": clock(begin + schedule.duration)}
    return {
        "date": schedule.day, "group": schedule.group, "duration": schedule.duration,
        "between": list(map(clock, schedule.between)), "equipment": sorted(schedule.equipment),
        "rooms_total": len(schedule.rooms), "rooms_eligible": eligible,
        "windows": [
            {"room": name, "seats": seats, "start": clock(begin), "end": clock(finish),
             "minutes": finish - begin, "latest_start": clock(finish - schedule.duration)}
            for begin, seats, name, finish in options
        ],
        "recommendation": recommended,
    }
