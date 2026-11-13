import cv2
import numpy as np


def detect_circles(gray):
    h, w = gray.shape[:2]
    min_side = min(h, w)
    # light blur helps the accumulator vote
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=min_side // 2,
        param1=100,
        param2=60,
        minRadius=int(min_side * 0.2),
        maxRadius=int(min_side * 0.6),
    )
    if circles is None:
        return []
    return [(float(x), float(y), float(r)) for x, y, r in circles[0]]


def _rim_score(gray, x, y, r):
    # robust rim contrast with a penalty for circles cut by the frame
    h, w = gray.shape[:2]
    ang = np.linspace(0.0, 2.0 * np.pi, 96, endpoint=False)
    px = np.clip(np.round(x + r * np.cos(ang)).astype(int), 0, w - 1)
    py = np.clip(np.round(y + r * np.sin(ang)).astype(int), 0, h - 1)
    grad = cv2.Sobel(gray, cv2.CV_32F, 1, 1, ksize=3)
    vals = np.sort(grad[py, px])
    score = float(vals[len(vals) // 2 :].mean())
    if x - r < 0 or y - r < 0 or x + r >= w or y + r >= h:
        score *= 0.5
    return score


def select_circle(gray, circles):
    if not circles:
        return None
    return max(circles, key=lambda c: _rim_score(gray, c[0], c[1], c[2]))


def refine_center(gray, circle):
    x, y, r = circle
    h, w = gray.shape[:2]
    # re-detect on a zoomed window around the circle
    pad = int(round(r * 1.2))
    x0 = max(0, int(round(x - pad)))
    x1 = min(w, int(round(x + pad)))
    y0 = max(0, int(round(y - pad)))
    y1 = min(h, int(round(y + pad)))
    if x1 - x0 < 8 or y1 - y0 < 8:
        return (float(x), float(y))
    zoom = cv2.resize(
        gray[y0:y1, x0:x1], None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC
    )
    found = detect_circles(zoom)
    if found:
        zx, zy, _ = select_circle(zoom, found)
        return (x0 + zx / 2.0, y0 + zy / 2.0)
    # brightness centroid as fallback
    mask = clock_mask(gray, (x, y), r)
    masked = cv2.bitwise_and(gray, gray, mask=mask)
    mom = cv2.moments(masked)
    if mom["m00"] > 0:
        return (mom["m10"] / mom["m00"], mom["m01"] / mom["m00"])
    return (float(x), float(y))


def clock_mask(gray, center, radius):
    # binary mask of the clock face
    mask = np.zeros(gray.shape[:2], np.uint8)
    cv2.circle(
        mask,
        (int(round(center[0])), int(round(center[1]))),
        int(round(radius)),
        255,
        -1,
    )
    return mask


def crop_clock(img, center, radius, size=400):
    # square crop with a small margin clamped to the image bounds
    h, w = img.shape[:2]
    if radius <= 0:
        radius = min(h, w) * 0.25
    margin = int(round(radius * 0.1))
    half = int(round(radius + margin))
    x0 = max(0, min(w, int(round(center[0])) - half))
    x1 = max(0, min(w, int(round(center[0])) + half))
    y0 = max(0, min(h, int(round(center[1])) - half))
    y1 = max(0, min(h, int(round(center[1])) + half))
    if x1 <= x0 or y1 <= y0:
        x0, y0 = 0, 0
        x1, y1 = w, h
    crop = img[y0:y1, x0:x1]
    crop = cv2.resize(crop, (size, size), interpolation=cv2.INTER_AREA)
    new_center = (
        (center[0] - x0) * size / (x1 - x0),
        (center[1] - y0) * size / (y1 - y0),
    )
    return crop, new_center


def fallback_center(gray):
    # otsu then close then centroid of the largest contour
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return (float(gray.shape[1]) / 2.0, float(gray.shape[0]) / 2.0)
    largest = max(contours, key=cv2.contourArea)
    mom = cv2.moments(largest)
    if mom["m00"] == 0:
        return (float(gray.shape[1]) / 2.0, float(gray.shape[0]) / 2.0)
    return (mom["m10"] / mom["m00"], mom["m01"] / mom["m00"])


def locate_clock(gray):
    # full pipeline with a fallback when no circle is found
    circles = detect_circles(gray)
    if circles:
        x, y, r = select_circle(gray, circles)
    else:
        x, y = fallback_center(gray)
        r = (min(gray.shape[:2]) / 2.0) * 0.45
    x, y = refine_center(gray, (x, y, r))
    return (x, y), r
