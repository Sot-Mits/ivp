import cv2
import numpy as np


def edges(gray):
    return cv2.Canny(gray, 60, 150)


def detect_lines(gray):
    edge_map = edges(gray)
    lines = cv2.HoughLinesP(
        edge_map, 1, np.pi / 180, threshold=60, minLineLength=30, maxLineGap=10
    )
    if lines is None:
        return []
    # opencv 5 returns shape (n 4)
    return [tuple(int(v) for v in row) for row in lines.reshape(-1, 4)]
