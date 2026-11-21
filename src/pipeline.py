import clock_detection
import hand_detection
import preprocessing
import rotation
import time_reading
import utils

STAGE_CONFIG = {
    "blur_ksize": 5,
    "canny_low": 60,
    "canny_high": 150,
    "line_threshold": 60,
}


def read_time(path):
    img = utils.load_image(path)
    gray = preprocessing.to_gray(img)
    gray = preprocessing.smooth(gray, STAGE_CONFIG["blur_ksize"])
    center, radius = clock_detection.locate_clock(gray)
    angle = rotation.estimate_rotation(gray, center, radius)
    upright, center = rotation.rotate_to_upright(img, center, angle)
    gray = preprocessing.to_gray(upright)
    hands = hand_detection.find_hands(gray, center)
    return time_reading.hands_to_time(hands)
