import sys

sys.path.insert(0, ".")

from src.time_reading import average_score, score_for_error, time_diff_minutes


def test_diff():
    assert time_diff_minutes("10:18", "10:18") == 0
    assert time_diff_minutes("12:59", "01:01") == 2
    assert time_diff_minutes("01:03", "12:58") == 5
    assert time_diff_minutes("04:26", "04:45") == 19
    assert time_diff_minutes("07:42", "08:25") == 43


def test_score():
    assert score_for_error(0) == 1.0
    assert score_for_error(2) == 1.0
    assert score_for_error(5) == 0.8
    assert score_for_error(19) == 0.5
    assert score_for_error(43) == 0.0


def test_average():
    assert abs(average_score([0, 5, 19, 43]) - 0.575) < 1e-9


test_diff()
test_score()
test_average()
print("test_evaluate ok")
