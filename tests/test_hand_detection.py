import sys

sys.path.insert(0, ".")

import math

import cv2
import numpy as np

from src.hand_detection import find_hands


def _point(center, theta, radius):
    cx, cy = center
    rad = math.radians(theta)
    x = int(round(cx + radius * math.sin(rad)))
    y = int(round(cy - radius * math.cos(rad)))
    return x, y


def _theta_diff(a, b):
    diff = abs(a - b) % 360.0
    return min(diff, 360.0 - diff)


def test_hand_detection():
    img = np.zeros((600, 600), np.uint8)
    center = (300, 300)
    # minute hand at clock angle 90 through the center
    cv2.line(img, _point(center, 90, 170), _point(center, 270, 30), 255, 8)
    # hour hand at clock angle 30
    cv2.line(img, _point(center, 30, 100), _point(center, 210, 20), 255, 8)
    # short noise line at clock angle 180
    cv2.line(img, _point(center, 180, 10), _point(center, 0, 10), 255, 3)
    hands = find_hands(img, center)
    assert len(hands) == 2, hands
    assert _theta_diff(hands[0][0], 90.0) < 8.0, hands
    assert _theta_diff(hands[1][0], 30.0) < 8.0, hands
    assert hands[0][1] > hands[1][1], hands


test_hand_detection()
print("test_hand_detection ok")
