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
    hands = hand_detection.find_hands_radial(
        gray,
        center,
        radius,
        config.STAGE_CONFIG["hand_dark_mult"],
        config.STAGE_CONFIG["hand_dark_offset"],
    )
    return time_reading.read_time_from_hands(hands, config.STAGE_CONFIG["min_hour_run"])
