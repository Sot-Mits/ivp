import math

import cv2
import numpy as np


def edges(gray, low=60, high=150):
    return cv2.Canny(gray, low, high)


def detect_lines(gray, threshold=60, canny_low=60, canny_high=150):
    edge_map = edges(gray, canny_low, canny_high)
    lines = cv2.HoughLinesP(
        edge_map, 1, np.pi / 180, threshold=threshold, minLineLength=30, maxLineGap=10
    )
    if lines is None:
        return []
    # opencv 5 returns shape (n 4)
    return [tuple(int(v) for v in row) for row in lines.reshape(-1, 4)]


def _seg_length(seg):
    x1, y1, x2, y2 = seg
    return math.hypot(x2 - x1, y2 - y1)


def _orientation(seg):
    x1, y1, x2, y2 = seg
    return math.degrees(math.atan2(y2 - y1, x2 - x1)) % 180.0


def _angle_diff(a, b):
    diff = abs(a - b) % 180.0
    return min(diff, 180.0 - diff)


def _perp_distance(seg, center):
    x1, y1, x2, y2 = seg
    cx, cy = center
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length == 0:
        return math.hypot(x1 - cx, y1 - cy)
    return abs(dx * (cy - y1) - dy * (cx - x1)) / length


def group_lines(lines, center):
    # each group is a list of segments
    groups = []
    for seg in lines:
        for group in groups:
            ref = group[0]
            if (
                _angle_diff(_orientation(seg), _orientation(ref)) < 5.0
                and abs(_perp_distance(seg, center) - _perp_distance(ref, center))
                < 15.0
            ):
                group.append(seg)
                break
        else:
            groups.append([seg])
    return groups


def near_center(lines, center, tol=25):
    return [seg for seg in lines if _perp_distance(seg, center) < tol]


def _group_length(group):
    return sum(_seg_length(seg) for seg in group)


def pick_hands(groups):
    by_length = sorted(groups, key=_group_length, reverse=True)
    return by_length[:2]


def _outward_direction(seg, center):
    x1, y1, x2, y2 = seg
    cx, cy = center
    near = (x1, y1)
    far = (x2, y2)
    if math.hypot(x2 - cx, y2 - cy) < math.hypot(x1 - cx, y1 - cy):
        near, far = far, near
    return far[0] - near[0], far[1] - near[1]


def hands_polar(groups, center):
    hands = []
    for group in groups:
        seg = max(group, key=_seg_length)
        dx, dy = _outward_direction(seg, center)
        # clockwise from 12 o clock
        theta = math.degrees(math.atan2(dx, -dy)) % 360.0
        hands.append((theta, _seg_length(seg)))
    hands.sort(key=lambda hand: hand[1], reverse=True)
    return hands


def _theta_diff(a, b):
    diff = abs(a - b) % 360.0
    return min(diff, 360.0 - diff)


def validate_hands(hands):
    if not hands:
        return hands
    longest = max(hand[1] for hand in hands)
    # drop hands under 35 percent of the longest
    kept = [hand for hand in hands if hand[1] >= 0.35 * longest]
    merged = []
    for hand in sorted(kept, key=lambda hand: hand[1], reverse=True):
        for other in merged:
            if _theta_diff(hand[0], other[0]) < 4.0:
                # earlier hand is longer keep it
                break
        else:
            merged.append(hand)
    return merged


def find_hands(gray, center, canny_low=60, canny_high=150, line_threshold=60):
    lines = near_center(
        detect_lines(gray, line_threshold, canny_low, canny_high), center
    )
    groups = group_lines(lines, center)
    return validate_hands(hands_polar(pick_hands(groups), center))


def find_hands_radial(gray, center, radius, mult=0.55, offset=40.0, n=360):
    # longest dark run per ray around the center
    h, w = gray.shape[:2]
    if radius <= 0:
        return []
    r0 = max(4, int(0.08 * radius))
    r1 = max(r0 + 8, int(0.9 * radius))
    steps = np.linspace(r0, r1, r1 - r0)
    thetas = np.deg2rad(np.arange(n))
    xs = center[0] + np.outer(np.sin(thetas), steps)
    ys = center[1] - np.outer(np.cos(thetas), steps)
    xi = np.clip(np.round(xs).astype(int), 0, w - 1)
    yi = np.clip(np.round(ys).astype(int), 0, h - 1)
    vals = gray[yi, xi].astype(np.float32)
    face_med = float(np.median(vals))
    dark = vals < max(face_med - offset, face_med * mult)
    L = dark.shape[1]
    run = np.zeros(n, np.float32)
    for i in range(n):
        best = 0
        cur = 0
        for j in range(L):
            if dark[i, j]:
                cur += 1
                best = max(best, cur)
            else:
                cur = 0
        run[i] = best / L
    hands = []
    work = run.copy()
    for _ in range(6):
        i = int(np.argmax(work))
        idx = (np.arange(-3, 4) + i) % n
        w = np.maximum(work[idx], 0.0)
        center_i = float((idx * w).sum() / (w.sum() + 1e-9)) % n
        hands.append(((center_i * 360.0 / n) % 360.0, float(run[i])))
        work[(np.arange(-8, 9) + i) % n] = 0.0
    return hands
