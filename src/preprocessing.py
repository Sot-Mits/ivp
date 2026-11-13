import cv2


def to_gray(img):
    # BGR to single channel
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def smooth(img, ksize=5):
    # gaussian blur to kill sensor noise
    return cv2.GaussianBlur(img, (ksize, ksize), 0)


def stretch_contrast(img):
    # minmax stretch to full uint8 range
    return cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
