import cv2
import numpy as np


def _sample_ring(mag, cx, cy, r, n=360):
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


def _smooth_circular(vals, k):
    # moving average with wraparound
    pad = np.concatenate([vals[-k:], vals, vals[:k]])
    kernel = np.ones(2 * k + 1) / (2 * k + 1)
    return np.convolve(pad, kernel, mode="valid")


def _local_peaks(vals, thr):
    n = len(vals)
    return [
        i
        for i in range(n)
        if vals[i] >= vals[i - 1] and vals[i] > vals[(i + 1) % n] and vals[i] >= thr
    ]


def _peak_center(vals, i, half, base=0.0):
    # sub-sample center of the bump around i
    n = len(vals)
    idx = (np.arange(-half, half + 1) + i) % n
    w = np.maximum(vals[idx] - base, 0.0)
    s = float(w.sum())
    if s <= 0.0:
        return float(i)
    return float((idx * w).sum() / s) % n


def _tick_score(vals, i, half, base):
    # energy above the noise floor favours longer marks
    n = len(vals)
    idx = (np.arange(-half, half + 1) + i) % n
    w = vals[idx] - base
    return float(w[w > 0.0].sum())


def estimate_rotation(gray, center, radius):
    if radius <= 0:
        return 0.0
    cx = float(center[0])
    cy = float(center[1])
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    ring = _sample_ring(mag, cx, cy, 0.85 * radius)
    smooth = _smooth_circular(ring, 13)
    # refuse images with no real edge response
    if smooth.max() < 25.0:
        return 0.0
    thr = 0.5 * float(smooth.max())
    cand = _local_peaks(smooth, thr)
    if not cand:
        return 0.0
    base = float(np.median(smooth))
    best = int(max(cand, key=lambda i: _tick_score(smooth, i, 13, base)))
    center_i = _peak_center(smooth, best, 26, base)
    # sample 270 is upright
    return (270.0 - center_i * 360.0 / len(ring)) % 360.0


def rotate_to_upright(img, center, angle):
    mat = cv2.getRotationMatrix2D(
        (float(center[0]), float(center[1])), -float(angle), 1.0
    )
    upright = cv2.warpAffine(img, mat, (img.shape[1], img.shape[0]))
    return upright, (float(center[0]), float(center[1]))
