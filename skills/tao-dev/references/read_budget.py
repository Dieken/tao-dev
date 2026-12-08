"""Check a 10,000-row export and its read budget, not its memory use."""

import argparse


ROWS = 10_000


def export(read, batch_size):
    for start in range(0, ROWS, batch_size):
        yield from read(start, batch_size)


def check(batch_size):
    nonempty = largest = 0

    def read(start, limit):
        nonlocal nonempty, largest
        rows = range(start, min(start + limit, ROWS))
        if rows:
            nonempty += 1
            largest = max(largest, len(rows))
        return rows

    actual = list(export(read, batch_size))
    return actual == list(range(ROWS)) and largest <= 1000 and nonempty <= 10


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch_size", type=int)
    size = parser.parse_args().batch_size
    if size <= 0:
        parser.error("batch_size must be positive")
    raise SystemExit(0 if check(size) else 1)
