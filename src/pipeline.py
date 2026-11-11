import utils

STAGE_CONFIG = {
    "crop_size": 400,
    "blur_ksize": 5,
    "canny_low": 60,
    "canny_high": 150,
    "line_threshold": 60,
}


def read_time(path):
    img = utils.load_image(path)
    # clock and hand stages land after the branches merge
    return "00:00"
