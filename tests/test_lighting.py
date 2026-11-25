import sys

sys.path.insert(0, ".")

import cv2
import numpy as np

from src.clock_detection import locate_clock
from src.preprocessing import clahe, is_dark


def _make_dark_clock():
    img = np.zeros((800, 800), np.uint8)
    # dim face disc
    cv2.circle(img, (400, 400), 300, 160, -1)
    # darker rim
    cv2.circle(img, (400, 400), 300, 60, 6)
    # four ticks 12 tick longer
    cv2.line(img, (400, 100), (400, 165), 255, 15)
    cv2.line(img, (635, 400), (665, 400), 255, 4)
    cv2.line(img, (400, 635), (400, 665), 255, 4)
    cv2.line(img, (135, 400), (165, 400), 255, 4)
    # two hands through center
    cv2.line(img, (400, 400), (610, 400), 255, 6)
    cv2.line(img, (400, 400), (400, 282), 255, 6)
    return img


def test_lighting():
    img = _make_dark_clock()
    assert is_dark(img)
    enhanced = clahe(img)
    mask = np.zeros(img.shape, np.uint8)
    cv2.circle(mask, (400, 400), 250, 255, -1)
    assert np.mean(enhanced[mask > 0]) > 150.0
    (x, y), r = locate_clock(enhanced)
    assert abs(x - 400.0) < 15.0
    assert abs(y - 400.0) < 15.0
    assert abs(r - 300.0) < 20.0


test_lighting()
print("test_lighting ok")
