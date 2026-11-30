import sys

sys.path.insert(0, "src")

import cv2
import numpy as np

from pipeline import read_time


def build_clock(minute_theta, hour_theta):
    img = np.zeros((800, 800, 3), np.uint8)
    cv2.circle(img, (400, 400), 300, (245, 245, 245), -1)
    cv2.circle(img, (400, 400), 300, (60, 60, 60), 3)
    ticks = [(0, 1), (90, 0), (180, 0), (270, 0)]
    for theta, long in ticks:
        a = np.deg2rad(theta)
        r1 = 255 if long else 275
        x1 = int(400 + r1 * np.sin(a))
        y1 = int(400 - r1 * np.cos(a))
        x2 = int(400 + 295 * np.sin(a))
        y2 = int(400 - 295 * np.cos(a))
        cv2.line(img, (x1, y1), (x2, y2), (40, 40, 40), 6)
    for theta, length in [(minute_theta, 210), (hour_theta, 130)]:
        a = np.deg2rad(theta)
        x2 = int(400 + length * np.sin(a))
        y2 = int(400 - length * np.cos(a))
        cv2.line(img, (400, 400), (x2, y2), (20, 20, 20), 8)
    path = "/tmp/e2e_clock.jpg"
    cv2.imwrite(path, img)
    return path


def test_quarter():
    path = build_clock(90, 7.5)
    assert read_time(path) == "12:15"


def test_wrap():
    path = build_clock(300, 355)
    assert read_time(path) == "11:50"


test_quarter()
test_wrap()
print("test_pipeline ok")
