"""Coverage report for the car catalogue (Stage 2.3).

Counts valid rows per segment and fuel type and flags segments under the target.
Run from backend/:  python -m catalog.coverage path/to/catalog.csv
"""
import sys
from collections import Counter

from catalog.importer import parse_csv
from catalog.schema import Segment

TARGET_PER_SEGMENT = 15
SEGMENTS = list(Segment.__args__)


def read_catalog_csv(path):
    """Return (valid CarVariant rows, [(line number, error message)]), using the import checks."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return parse_csv(f.read())


def coverage(cars):
    by_segment = Counter(car.segment for car in cars)
    by_segment_fuel = Counter((car.segment, car.fuel_type) for car in cars)
    short = {s: TARGET_PER_SEGMENT - by_segment[s] for s in SEGMENTS
             if by_segment[s] < TARGET_PER_SEGMENT}
    return {"by_segment": by_segment, "by_segment_fuel": by_segment_fuel, "short": short}


def format_report(cars, errors):
    report = coverage(cars)
    lines = [f"{len(cars)} valid rows, {len(errors)} rejected. Target: {TARGET_PER_SEGMENT} per segment.", ""]
    lines.append(f"{'Segment':<12} {'Rows':>4}  By fuel")
    for segment in SEGMENTS:
        fuels = ", ".join(f"{fuel} {n}" for (s, fuel), n in sorted(report["by_segment_fuel"].items()) if s == segment)
        flag = f"  <- {report['short'][segment]} short" if segment in report["short"] else ""
        lines.append(f"{segment:<12} {report['by_segment'][segment]:>4}  {fuels or '-'}{flag}")
    if errors:
        lines += ["", "Rejected rows (fix at the source, don't force them in):"]
        lines += [f"  line {line}: {msg}" for line, msg in errors]
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m catalog.coverage path/to/catalog.csv")
    cars, errors = read_catalog_csv(sys.argv[1])
    print(format_report(cars, errors))
