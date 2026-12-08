"""Turn weights-survey answers into default category weights (Stage 3.2).

Reads the CSV that Google Forms exports. Each respondent ranks the four categories
1 (most important) to 4; rank r earns 5 - r points, and a category's weight is its
average points divided by the total, so the weights add up to 1.

Run from backend/:  python -m scoring.survey path/to/responses.csv
"""
import csv
import re
import sys
from collections import defaultdict

CATEGORIES = ["Power", "Efficiency", "Value", "Safety"]
MIN_RESPONSES = 30
SCREEN_OUT = "Neither"
SEGMENT_QUESTION = "Which kind of car"
SCREEN_QUESTION = "Do you own a car"


def _column(header, start):
    for name in header:
        if name.startswith(start):
            return name
    return None


def read_rankings(path):
    """Return (rankings, skipped): rankings are ({category: rank}, segment) per valid response."""
    rankings, skipped = [], 0
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        # Grid columns look like "Rank these ... [Power]".
        grid = {cat: next((h for h in header if h.rstrip().endswith(f"[{cat}]")), None) for cat in CATEGORIES}
        missing = [cat for cat, col in grid.items() if col is None]
        if missing:
            raise ValueError(f"No ranking column for: {', '.join(missing)}")
        screen_col, segment_col = _column(header, SCREEN_QUESTION), _column(header, SEGMENT_QUESTION)

        for row in reader:
            if screen_col and row[screen_col].strip() == SCREEN_OUT:
                skipped += 1
                continue
            ranks = {}
            for cat, col in grid.items():
                match = re.match(r"\s*([1-4])", row[col] or "")
                ranks[cat] = int(match.group(1)) if match else None
            # Each rank used exactly once, or the answer can't be read as an order.
            if sorted(r for r in ranks.values() if r) != [1, 2, 3, 4]:
                skipped += 1
                continue
            rankings.append((ranks, (row.get(segment_col) or "").strip() if segment_col else ""))
    return rankings, skipped


def weights(rankings):
    if not rankings:
        return {}
    points = defaultdict(float)
    for ranks, _ in rankings:
        for cat, rank in ranks.items():
            points[cat] += 5 - rank
    total = sum(points.values())
    return {cat: round(points[cat] / total, 3) for cat in CATEGORIES}


def format_report(rankings, skipped):
    lines = [f"{len(rankings)} usable responses, {skipped} skipped (screened out or incomplete)."]
    if len(rankings) < MIN_RESPONSES:
        lines.append(f"Below the {MIN_RESPONSES}-response target: treat these weights as provisional.")
    lines += ["", "Default weights (all respondents):"]
    lines += [f"  {cat:<10} {w:.3f}" for cat, w in weights(rankings).items()]

    by_segment = defaultdict(list)
    for item in rankings:
        by_segment[item[1] or "Not given"].append(item)
    lines += ["", "By the kind of car they're interested in (for reference; n under 10 is noisy):"]
    for segment, items in sorted(by_segment.items()):
        w = weights(items)
        lines.append(f"  {segment:<14} n={len(items):<3} " + "  ".join(f"{c} {w[c]:.2f}" for c in CATEGORIES))
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m scoring.survey path/to/responses.csv")
    print(format_report(*read_rankings(sys.argv[1])))
