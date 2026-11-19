import sys

sys.path.insert(0, ".")

from src.time_reading import format_time, hands_to_time


def test_hands():
    assert hands_to_time([(90, 100), (0, 60)]) == "12:15"
    assert hands_to_time([(0, 60), (90, 100)]) == "12:15"
    assert hands_to_time([(354, 100), (180, 60)]) == "06:59"
    assert hands_to_time([(0, 100), (0, 60)]) == "12:00"
    assert hands_to_time([(0, 100)]) == "12:00"
    assert hands_to_time([]) == "12:00"


def test_format():
    assert format_time(1, 5) == "01:05"


test_hands()
test_format()
print("test_time_reading ok")
