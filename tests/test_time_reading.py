import sys

sys.path.insert(0, ".")

from src.time_reading import format_time, hands_to_time


def test_hands():
    assert hands_to_time([(90, 100), (0, 60)]) == "03:00"
    assert hands_to_time([(0, 60), (90, 100)]) == "03:00"
    assert hands_to_time([(354, 100), (209.5, 60)]) == "06:59"
    assert hands_to_time([(0, 100), (0, 60)]) == "12:00"
    assert hands_to_time([(0, 100)]) == "12:00"
    assert hands_to_time([]) == "12:00"
    assert hands_to_time([(90, 120), (0, 100), (180, 30)]) == "03:00"
    assert hands_to_time([(90, 100), (270, 60)]) == "09:15"
    assert hands_to_time([(0, 40), (30, 60)]) == "01:00"
    assert hands_to_time([(95, 100), (10, 60)]) == "12:16"
    assert hands_to_time([(0, 100), (359.5, 60)]) == "12:00"
    assert hands_to_time([(135, 100), (30, 60)]) == "01:22"
    assert hands_to_time([(200, 100), (60, 60)]) == "02:33"


def test_hour_bias():
    assert hands_to_time([(25, 60), (300, 100)]) == "12:50"
    assert hands_to_time([(355, 60), (300, 100)]) == "11:50"
    assert hands_to_time([(359, 60), (354, 100)]) == "11:59"


def test_format():
    assert format_time(1, 5) == "01:05"


test_hands()
test_hour_bias()
test_format()
print("test_time_reading ok")
