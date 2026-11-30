import clock_detection
import config
import hand_detection
import preprocessing
import rotation
import time_reading
import utils


def read_time(path):
    img = preprocessing.downscale(utils.load_image(path))
    gray = preprocessing.to_gray(img)
    if preprocessing.is_dark(gray):
        gray = preprocessing.clahe(gray, config.STAGE_CONFIG["clahe_clip"])
    gray = preprocessing.smooth(gray, config.STAGE_CONFIG["blur_ksize"])
    center, radius = clock_detection.locate_clock(gray)
    if config.STAGE_CONFIG["use_rotation"]:
        angle = rotation.estimate_rotation(gray, center, radius)
        img, center = rotation.rotate_to_upright(img, center, angle)
    gray = preprocessing.to_gray(img)
    hands = hand_detection.find_hands(
        gray,
        center,
        config.STAGE_CONFIG["canny_low"],
        config.STAGE_CONFIG["canny_high"],
        config.STAGE_CONFIG["line_threshold"],
    )
    return time_reading.hands_to_time(hands)
