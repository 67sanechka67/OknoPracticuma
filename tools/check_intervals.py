"""Cross-check the production planner with a minute-by-minute booking calendar."""

from itertools import groupby
import random

from room_window.planner import free_windows


def minute_oracle(start, end, bookings, duration):
    available = [t for t in range(start, end) if not any(a <= t < b for a, b in bookings)]
    expected = []
    for _, run in groupby(enumerate(available), key=lambda point: point[1] - point[0]):
        minutes = [t for _, t in run]
        if len(minutes) >= duration:
            expected.append((minutes[0], minutes[-1] + 1))
    return expected


def check(start, end, bookings, duration):
    expected = minute_oracle(start, end, bookings, duration)
    actual = list(free_windows(start, end, bookings, duration))
    if actual != expected:
        raise AssertionError(f"search={(start, end)}, bookings={bookings}, duration={duration}\n"
                             f"minute calendar: {expected}\nplanner: {actual}")


def main():
    count = 0
    for mask in range(256):
        bookings = [(t, t + 1) for t in range(8) if mask & (1 << t)]
        for duration in range(1, 10):
            check(0, 8, bookings, duration)
            count += 1
    print(f"Все {count} сочетания занятости и длительности совпали с поминутным календарём.")

    seed = 41
    rng = random.Random(seed)
    for _ in range(1500):
        search = sorted(rng.sample(range(21, 101), 2))
        bookings = [tuple(sorted(rng.sample(range(121), 2))) for _ in range(rng.randrange(12))]
        check(*search, bookings, rng.randint(1, 40))
    print(f"Ещё 1500 расписаний с пересекающимися бронями совпали с эталоном (seed={seed}).")


if __name__ == "__main__":
    main()
