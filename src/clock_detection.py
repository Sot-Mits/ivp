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


def _sample_edge_ring(mag, cx, cy, r, n=360):
    # bilinear edge samples along a ring
    ang = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    xs = cx + r * np.cos(ang)
    ys = cy + r * np.sin(ang)
    x0 = np.floor(xs).astype(np.int32)
    y0 = np.floor(ys).astype(np.int32)
    fx = xs - x0
    fy = ys - y0
    x1 = x0 + 1
    y1 = y0 + 1
    h, w = mag.shape[:2]
    x0 = np.clip(x0, 0, w - 1)
    x1 = np.clip(x1, 0, w - 1)
    y0 = np.clip(y0, 0, h - 1)
    y1 = np.clip(y1, 0, h - 1)
    v00 = mag[y0, x0]
    v01 = mag[y0, x1]
    v10 = mag[y1, x0]
    v11 = mag[y1, x1]
    return (
        v00 * (1.0 - fx) * (1.0 - fy)
        + v01 * fx * (1.0 - fy)
        + v10 * (1.0 - fx) * fy
        + v11 * fx * fy
    )


def _smooth_ring(ring, k=7):
    # moving average with wraparound
    pad = np.concatenate([ring[-k:], ring, ring[:k]])
    kernel = np.ones(2 * k + 1) / (2 * k + 1)
    return np.convolve(pad, kernel, mode="valid")


def _ring_periodicity(ring):
    # four fold symmetry of the tick profile
    smooth = _smooth_ring(ring)
    power = float(np.dot(smooth, smooth))
    corr = float(np.dot(smooth, np.roll(smooth, len(smooth) // 4)))
    return corr / (power + 1.0)


def _rim_edge_score(mag, cx, cy, r):
    # median edge strength along the rim edge
    best = 0.0
    for rr in (r - 4.0, r, r + 4.0):
        ring = _sample_edge_ring(mag, cx, cy, rr)
        best = max(best, float(np.median(ring)))
    return best


def refine_center_ticks(gray, center, radius, iters=4):
    # nudge the center until the rim sits on the edge everywhere
    cx, cy = float(center[0]), float(center[1])
    if radius <= 0:
        return (cx, cy)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    tick_r = 0.85 * radius

    def score(x, y):
        rim = _rim_edge_score(mag, x, y, radius)
        per = _ring_periodicity(_sample_edge_ring(mag, x, y, tick_r))
        return rim * (1.0 + 0.5 * per)

    best = score(cx, cy)
    step = max(1.0, radius * 0.05)
    for _ in range(iters):
        moved = False
        for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step)):
            cand = score(cx + dx, cy + dy)
            if cand > best:
                best = cand
                cx += dx
                cy += dy
                moved = True
                break
        if not moved:
            break
        step *= 0.5
    return (cx, cy)


def refine_circle(gray, center, radius):
    # hill climb the circle onto the strongest rim edge
    if radius <= 0:
        return center, radius
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    cx, cy, r = float(center[0]), float(center[1]), float(radius)
    step = max(1.0, radius * 0.08)
    for _ in range(3):
        moved = False
        for dx, dy, df in (
            (step, 0.0, 1.0),
            (-step, 0.0, 1.0),
            (0.0, step, 1.0),
            (0.0, -step, 1.0),
            (0.0, 0.0, 1.03),
            (0.0, 0.0, 0.97),
        ):
            cand = _rim_edge_score(mag, cx + dx, cy + dy, r * df)
            if cand > _rim_edge_score(mag, cx, cy, r):
                cx += dx
                cy += dy
                r *= df
                moved = True
        if not moved:
            break
        step *= 0.4
    return (cx, cy), r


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
    x, y = refine_center_ticks(gray, (x, y), r)
    (x, y), r = refine_circle(gray, (x, y), r)
    return (x, y), r
