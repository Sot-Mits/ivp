import sys

sys.path.insert(0, ".")

import cv2
import numpy as np

from src.rotation import estimate_rotation, rotate_to_upright


def _make_clock():
    img = np.zeros((600, 600), np.uint8)
    cv2.circle(img, (300, 300), 200, 255, -1)
    # long thick tick at 12
    cv2.line(img, (300, 100), (300, 165), 0, 15)
    # short thin ticks at 3 6 9
    cv2.line(img, (478, 300), (500, 300), 0, 4)
    cv2.line(img, (300, 478), (300, 500), 0, 4)
    cv2.line(img, (100, 300), (122, 300), 0, 4)
    return img


def _rotated(img, deg):
    mat = cv2.getRotationMatrix2D((300.0, 300.0), deg, 1.0)
    return cv2.warpAffine(img, mat, (img.shape[1], img.shape[0]))


def _top_tick_angle(deg):
    # where the top tick goes after rotation
    p = np.array([300.0, 132.5])
    mat = cv2.getRotationMatrix2D((300.0, 300.0), deg, 1.0)
    p_new = np.linalg.solve(mat[:, :2], p - mat[:, 2])
    v = p_new - np.array([300.0, 300.0])
    return (np.degrees(np.arctan2(v[1], v[0])) + 90.0) % 360.0


def _angle_diff(a, b):
    d = (a - b) % 360.0
    return min(d, 360.0 - d)


def _check_upright(img, expected):
    est = estimate_rotation(img, (300.0, 300.0), 200.0)
    assert _angle_diff(est, expected) < 3.0, (est, expected)
    upright, new_center = rotate_to_upright(img, (300.0, 300.0), est)
    assert new_center == (300.0, 300.0)
    est2 = estimate_rotation(upright, (300.0, 300.0), 200.0)
    assert _angle_diff(est2, 0.0) < 3.0, est2


def test_rotation():
    img = _rotated(_make_clock(), 25)
    _check_upright(img, _top_tick_angle(25))


def test_rotation_noisy():
    rng = np.random.default_rng(7)
    img = _make_clock()
    noise = rng.normal(0.0, 10.0, img.shape)
    img = np.clip(img.astype(np.float32) + noise, 0.0, 255.0).astype(np.uint8)
    img = _rotated(img, 25)
    _check_upright(img, _top_tick_angle(25))


test_rotation()
test_rotation_noisy()
print("test_rotation ok")
