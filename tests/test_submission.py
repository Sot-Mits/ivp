import sys

sys.path.insert(0, "src")

from utils import validate_time


def test_valid():
    assert validate_time("01:05")
    assert validate_time("12:59")


def test_invalid():
    for bad in ["0:05", "24:00", "12:60", "noon", "1:05", "00:00"]:
        try:
            validate_time(bad)
            raise AssertionError(bad)
        except ValueError:
            pass


test_valid()
test_invalid()
print("test_submission ok")
