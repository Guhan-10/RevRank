import csv

import pytest

from scoring.survey import format_report, read_rankings, weights

GRID = "Rank these by how much they matter when you choose a car"
HEADER = ["Timestamp", "Do you own a car, or plan to buy one in the next 2 years?",
          "Which kind of car are you most interested in?"] + [f"{GRID} [{c}]" for c in
                                                               ["Power", "Efficiency", "Value", "Safety"]]


def write(path, answers):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for screen, segment, ranks in answers:
            w.writerow(["2026/12/08", screen, segment] + [
                {1: "1 (most important)", 2: "2", 3: "3", 4: "4 (least important)"}.get(r, "") for r in ranks])


def test_everyone_agrees(tmp_path):
    # Safety 1st, Efficiency 2nd, Value 3rd, Power 4th -> points 4,3,2,1 out of 10.
    write(tmp_path / "r.csv", [("Own a car", "SUV", [4, 2, 3, 1])] * 3)
    rankings, skipped = read_rankings(tmp_path / "r.csv")
    assert skipped == 0
    assert weights(rankings) == {"Power": 0.1, "Efficiency": 0.3, "Value": 0.2, "Safety": 0.4}


def test_weights_average_across_people(tmp_path):
    write(tmp_path / "r.csv", [("Own a car", "SUV", [1, 2, 3, 4]), ("Plan to buy", "EV", [4, 3, 2, 1])])
    w = weights(read_rankings(tmp_path / "r.csv")[0])
    assert w == {"Power": 0.25, "Efficiency": 0.25, "Value": 0.25, "Safety": 0.25}
    assert sum(w.values()) == pytest.approx(1)


def test_screened_out_and_broken_answers_are_skipped(tmp_path):
    write(tmp_path / "r.csv", [
        ("Neither", "SUV", [1, 2, 3, 4]),          # not a car buyer
        ("Own a car", "SUV", [1, 1, 3, 4]),        # rank 1 used twice
        ("Own a car", "SUV", [1, 2, 3, None]),     # unanswered
        ("Own a car", "Hatchback", [2, 1, 3, 4]),
    ])
    rankings, skipped = read_rankings(tmp_path / "r.csv")
    assert (len(rankings), skipped) == (1, 3)


def test_report_flags_too_few_responses(tmp_path):
    write(tmp_path / "r.csv", [("Own a car", "SUV", [1, 2, 3, 4])])
    text = format_report(*read_rankings(tmp_path / "r.csv"))
    assert "Below the 30-response target" in text
    assert "SUV" in text and "n=1" in text


def test_missing_category_column_is_an_error(tmp_path):
    (tmp_path / "r.csv").write_text("Timestamp,Something else\n2026,x\n")
    with pytest.raises(ValueError, match="Power, Efficiency, Value, Safety"):
        read_rankings(tmp_path / "r.csv")
