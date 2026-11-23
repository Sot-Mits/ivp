import cv2
import numpy as np


def to_gray(img):
    # BGR to single channel
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def smooth(img, ksize=5):
    # gaussian blur to kill sensor noise
    return cv2.GaussianBlur(img, (ksize, ksize), 0)


def stretch_contrast(img):
    # minmax stretch to full uint8 range
    return cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)


def clahe(img, clip=2.0, grid=8):
    # local contrast boost for dim frames
    cla = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid))
    return cla.apply(img)


def adaptive_threshold(img):
    # gaussian local threshold for uneven light
    return cv2.adaptiveThreshold(
        img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 5
    )


def is_dark(gray):
    # mean below 80 means poor light
    return bool(np.mean(gray) < 80.0)
