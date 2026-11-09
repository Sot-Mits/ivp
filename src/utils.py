import os

import cv2


def load_image(path):
    image = cv2.imread(path)
    if image is None:
        raise FileNotFoundError(path)
    return image


def load_gray(path):
    image = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(path)
    return image


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)
